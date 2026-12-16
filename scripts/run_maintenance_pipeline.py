"""Maintenance prédictive en une commande : données → entraînement → [optimisation] → évaluation → explicabilité →
sauvegarde. Orchestration seule : les calculs sont dans `indusense.maintenance`.

    uv run python scripts/run_maintenance_pipeline.py --horizon 24                    # réglages de départ
    uv run python scripts/run_maintenance_pipeline.py --horizon 24 --tune --n-trials 40
    uv run python scripts/run_maintenance_pipeline.py --no-mlflow                     # sans run MLflow
    uv run python scripts/run_maintenance_pipeline.py --quick --no-carbon             # vérification rapide

Produit, en écrasant l'exécution précédente (idempotent) :
- `models/maintenance_<modèle>_<h>h.*` : modèle retenu et ses métadonnées (seuil, features, horizon, réglages) ;
- `reports/maintenance/<h>h/` : baseline.csv, arbitrage.csv, stages.csv, emissions.csv, tuning_trials.csv,
  top_features.csv, family_effect.csv, alert_types.csv, alert_reasons.csv, metrics.json ;
- `reports/figures/maintenance/<h>h/` : courbes PR, confusion, Optuna, SHAP ;
- sauf `--no-mlflow` : un run MLflow avec ces fichiers, le modèle enregistré `indusense-panne-<h>h`.
"""

import argparse
import hashlib
import json
import logging
import os
import shutil
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")

from indusense import config

KINDS = ["logreg", "random_forest", "xgboost"]
BETA = 2.0  # seuil au F-beta maximal : le Recall compte β fois plus que la Precision


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Entraîne les modèles de maintenance, retient le meilleur, "
                                                 "l'évalue, l'explique et le sauvegarde.")
    parser.add_argument("--horizon", type=int, default=24, help="cible : panne entre t+1 h et t+HORIZON h "
                                                                "(défaut : %(default)s)")
    parser.add_argument("--model", choices=KINDS, default="xgboost", help="modèle retenu (défaut : %(default)s)")
    parser.add_argument("--gold", default=config.GOLD_URL, help="parquet du gold, chemin ou URL (défaut : %(default)s)")
    parser.add_argument("--tune", action="store_true", help="optimiser le modèle retenu avec Optuna")
    parser.add_argument("--n-trials", type=int, default=40, help="essais Optuna (défaut : %(default)s)")
    parser.add_argument("--timeout", type=float, help="durée maximale de l'optimisation, en secondes")
    parser.add_argument("--space", choices=["large", "narrow"], default="large",
                        help="espace de recherche XGBoost (défaut : %(default)s)")
    parser.add_argument("--pruner", choices=["none", "median", "aggressive"], default="median",
                        help="élagage des essais sans avenir (défaut : %(default)s)")
    parser.add_argument("--folds", type=int, default=3, help="plis temporels de l'optimisation (défaut : %(default)s)")
    parser.add_argument("--no-carbon", action="store_true", help="ne pas mesurer énergie et CO₂ (CodeCarbon)")
    parser.add_argument("--no-mlflow", action="store_true", help="ne pas créer de run MLflow")
    parser.add_argument("--tracking-uri", default=config.MLFLOW_TRACKING_URI, help="MLflow (défaut : %(default)s)")
    parser.add_argument("--quick", action="store_true", help="vérification rapide : 2 essais sur 2 plis")
    args = parser.parse_args(argv)
    if args.quick:
        args.n_trials, args.folds = 2, 2
    for name in ("horizon", "n_trials", "folds"):
        if getattr(args, name) < 1:
            parser.error(f"--{name.replace('_', '-')} doit valoir au moins 1")
    return args


def reset(folder):
    """Vide un dossier de sortie : une exécution ne laisse que ses propres fichiers."""
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    return folder


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    import matplotlib

    matplotlib.use("Agg")  # figures écrites dans des fichiers, aucune fenêtre
    import matplotlib.pyplot as plt
    import numpy as np
    import pandas as pd

    from indusense.maintenance import evaluate, explain, tune
    from indusense.maintenance.carbon import measure, stage_table
    from indusense.maintenance.data import check_gold, load_gold, prepare
    from indusense.maintenance.model import DEFAULTS, LABELS
    from indusense.maintenance.train import fit, model_path, save_model

    h, kind, seed, carbon = args.horizon, args.model, config.RANDOM_SEED, not args.no_carbon
    reports = config.REPORTS_DIR / "maintenance" / f"{h}h"
    figures = config.FIGURES_DIR / "maintenance" / f"{h}h"
    stages: dict[str, dict] = {}

    def step(name: str):
        return measure(name, carbon, reports if carbon else None)

    def save_figure(fig, name: str) -> None:
        fig.savefig(figures / name, dpi=110, bbox_inches="tight")
        plt.close(fig)

    def train(model_kind: str, **params):
        return fit(model_kind, data.X("train"), data.y("train"), data.X("validation"), data.y("validation"),
                   seed=seed, **params)

    # 1. Données : lues et contrôlées avant d'effacer les résultats précédents
    with tempfile.TemporaryDirectory() as tmp:  # mesure CodeCarbon écrite à part en attendant
        with measure("data", carbon, Path(tmp) if carbon else None) as stages["data"]:
            try:
                gold = load_gold(args.gold)
            except (OSError, ValueError, KeyError) as error:  # absent, réseau coupé, pas un parquet, colonne absente
                print(f"Gold illisible ({args.gold}) : {error}", file=sys.stderr)
                return 1
            if problems := check_gold(gold):
                print(f"Gold refusé ({args.gold}) :", *problems, sep="\n  - ", file=sys.stderr)
                return 1
            data = prepare(gold, h)
        reset(reports)
        reset(figures)
        for file in Path(tmp).iterdir():
            shutil.move(file, reports / file.name)

    # 2. Entraînement aux réglages de départ : le modèle retenu et ses deux baselines
    models = {}
    for name in KINDS:
        with step(f"training {name}") as stages[f"training {name}"]:
            models[name] = train(name)
    scores = evaluate.compare_models(models, data)
    scores.to_csv(reports / "baseline.csv", index_label="modèle")
    co2 = pd.Series({name: stages[f"training {name}"].get("co2_g", np.nan) for name in KINDS})
    perf = {f"training {name}": scores.loc[name, "pr_auc"] for name in KINDS}
    model, params, retained = models[kind], dict(DEFAULTS[kind]), kind

    # 3. Optimisation : le réglage optimisé n'est gardé que s'il bat celui de départ en PR-AUC de validation
    search = None
    if args.tune:
        with step("tuning") as stages["tuning"]:
            search = tune.tune(kind, data, args.n_trials, args.folds, seed, args.space, args.pruner, args.timeout)
            tuned_model = train(kind, **search.best_params)
        search.trials.to_csv(reports / "tuning_trials.csv", index=False)
        tuned = f"{kind} | optimisé"
        scores.loc[tuned] = evaluate.model_scores(tuned_model, data)
        co2[tuned] = co2[kind] + stages["tuning"].get("co2_g", np.nan)
        perf["tuning"] = scores.loc[tuned, "pr_auc"]
        if scores.loc[tuned, "pr_auc"] > scores.loc[kind, "pr_auc"]:
            model, params, retained = tuned_model, DEFAULTS[kind] | search.best_params, tuned
        save_figure(tune.history_figure(search), "optuna_history.png")
        if search.trials["state"].eq("COMPLETE").sum() > 1:
            save_figure(tune.importance_figure(search), "optuna_importance.png")
            save_figure(tune.slice_figure(search, tune.top_params(search)), "optuna_slice.png")

    # 4. Évaluation : seuil au F2 maximal sur la validation, test lu une seule fois
    metrics: dict[str, float] = {}
    with step("evaluation") as stages["evaluation"]:
        p_val, p_test = (model.predict_proba(data.X(split))[:, 1] for split in ("validation", "test"))
        threshold = evaluate.best_f_beta_threshold(data.y("validation"), p_val, BETA)["threshold"]
        for prefix, split, p in [("val", "validation", p_val), ("test", "test", p_test)]:
            metrics |= {f"{prefix}_{k}": v for k, v in evaluate.hour_metrics(data.y(split), p, threshold, BETA).items()}
            metrics |= {f"{prefix}_{k}": v for k, v in evaluate.failure_metrics(data, split, p, threshold).items()}
        metrics["threshold"] = threshold
        if search is not None:
            metrics |= {"cv_pr_auc_baseline": search.baseline_cv, "cv_pr_auc_tuned": search.best_cv,
                        "tuning_trials": len(search.trials), "tuning_pruned": search.n_pruned}
        evaluate.arbitrage_table(scores, co2, retained).to_csv(reports / "arbitrage.csv", index=False)
        save_figure(evaluate.pr_curves_figure({"validation": (data.y("validation"), p_val),
                                               "test": (data.y("test"), p_test)}, threshold), "pr_curves.png")
        save_figure(evaluate.confusion_figure(data.y("test"), p_test, threshold, f"Test, seuil {threshold:.3f}"),
                    "confusion_test.png")

    # 5. Explicabilité : SHAP sur un échantillon de validation, raisons des alertes du test
    with step("explainability") as stages["explainability"]:
        background = data.X("train") if kind == "logreg" else None
        X_sample = explain.sample_rows(data.X("validation"), config.SHAP_SAMPLE, seed)
        explanation = explain.shap_explanation(model, X_sample, background)
        contrib = explain.contributions(explanation, X_sample.index)
        top = explain.top_features(contrib, X_sample)
        top.to_csv(reports / "top_features.csv", index_label="feature")
        metrics |= {f"shap_{k}": v for k, v in explain.concentration(contrib).items()}
        effect = explain.mean_abs_by_family(explain.by_family(contrib))
        effect.rename("mean_abs_contribution").to_csv(reports / "family_effect.csv", index_label="famille")
        save_figure(explain.beeswarm_figure(explanation), "shap_beeswarm.png")
        save_figure(explain.bar_figure(explanation), "shap_bar.png")
        save_figure(explain.family_figure(effect), "shap_family_effect.png")
        for feature in top.index[:3]:
            save_figure(explain.dependence_figure(explanation, feature), f"shap_dependence_{feature}.png")

        # Alertes : type (rechute, capteur, contexte) et fiabilité de chaque type, mesurée sur la validation
        val_scores = pd.Series(p_val, index=data.X("validation").index)
        test_scores = pd.Series(p_test, index=data.X("test").index)
        val_alerts = explain.alert_explanations(model, data.X("validation"), val_scores, threshold, background)
        test_alerts = explain.alert_explanations(model, data.X("test"), test_scores, threshold, background)
        precision = {split: evaluate.alert_precision(alerts["type"], data.y(split))
                     for split, alerts in [("validation", val_alerts), ("test", test_alerts)]}
        types = pd.concat(precision, axis=1)
        types.columns = [f"{column} {split}" for split, column in types.columns]
        types.to_csv(reports / "alert_types.csv", index_label="type")
        for prefix, split in [("val", "validation"), ("test", "test")]:
            metrics |= {f"{prefix}_alert_precision_{t}": v for t, v in precision[split]["precision"].items()}
        alert_precision = precision["validation"]["precision"].round(4).to_dict()
        test_alerts.insert(2, "fiabilité", test_alerts["type"].map(alert_precision).round(3))
        data.df.loc[test_alerts.index, ["machine_id_std", "window_start"]].join(test_alerts).assign(
            panne_dans_horizon=data.y("test")[test_alerts.index]).to_csv(reports / "alert_reasons.csv", index=False)

        # Une alerte juste de chaque type, expliquée pas à pas
        sample_scores = val_scores[X_sample.index]
        sample_types = explain.by_family(contrib).apply(explain.alert_type, axis=1)
        caught = (sample_scores >= threshold) & (data.y("validation")[X_sample.index] == 1)
        for alert_kind in ("rechute", "capteur"):
            candidates = sample_scores[caught & (sample_types == alert_kind)]
            if len(candidates):
                case = candidates.idxmax()
                save_figure(explain.waterfall_figure(explanation, X_sample.index.get_loc(case),
                                                     f"Alerte « {alert_kind} » suivie d'une panne "
                                                     f"(score {candidates[case]:.3f})"),
                            f"shap_waterfall_{alert_kind}.png")

    # 6. Sauvegarde
    metadata = {"threshold": threshold, "features": data.features, "horizon": h, "kind": kind, "params": params,
                "beta": BETA, "tuned": retained != kind, "alert_precision": alert_precision}
    with step("save") as stages["save"]:
        saved = save_model(model, kind, metadata, model_path(kind, h))
    fingerprint = hashlib.sha256(saved[0].read_bytes()).hexdigest()  # même modèle → même empreinte
    stage_table(stages, perf).to_csv(reports / "stages.csv")
    (reports / "metrics.json").write_text(json.dumps(metrics, indent=2, default=float))

    # 7. Suivi MLflow
    run_id = version = new_version = None
    if not args.no_mlflow:
        from indusense.maintenance.train import log_run, use_experiment

        logging.getLogger("mlflow").setLevel(logging.WARNING)  # après l'import : MLflow règle son logger à l'import
        logging.getLogger("mlflow.utils.environment").setLevel(logging.ERROR)  # version de pip introuvable sous uv
        totals = {f"stage_{name.replace(' ', '_')}_{k}": v for name, s in stages.items() for k, v in s.items()}
        run_params = {"horizon": h, "model": kind, "gold": args.gold, "tune": args.tune, "n_trials": args.n_trials,
                      "n_folds": args.folds, "space": args.space, "pruner": args.pruner, "seed": seed,
                      "n_features": len(data.features)} | {f"model_{k}": v for k, v in params.items()}
        run_id, version, new_version = log_run(
            use_experiment(args.tracking_uri), f"{kind}-{h}h", run_params, metrics | totals,
            {"model": LABELS[kind], "settings": "optimisés" if retained != kind else "départ"},
            {"reports": reports, "figures": figures}, model, kind, metadata, data.X("validation"), p_val,
            f"indusense-panne-{h}h", data=data.df, fingerprint=fingerprint)

    summary(args, metrics, scores, types, stages, retained, threshold, saved, reports, run_id, version, new_version)
    return 0


def summary(args, metrics, scores, types, stages, retained, threshold, saved, reports, run_id, version,
            new_version) -> None:
    m = metrics
    print(f"Baseline (validation) :\n{scores.round(3).to_string()}")
    print(f"Retenu : {retained}, seuil (F{BETA:g} max en validation) {threshold:.3f}")
    for prefix, name in [("val", "validation"), ("test", "test")]:
        print(f"  {name:10} PR-AUC {m[f'{prefix}_pr_auc']:.3f}  ROC-AUC {m[f'{prefix}_roc_auc']:.3f}  "
              f"Precision {m[f'{prefix}_precision']:.3f}  Recall {m[f'{prefix}_recall']:.3f}  "
              f"F{BETA:g} {m[f'{prefix}_f_beta']:.3f}  | aire {m[f'{prefix}_area_recall_per_failure']:.3f}  "
              f"Recall par panne {m[f'{prefix}_recall_per_failure']:.1%} "
              f"({m[f'{prefix}_missed_failures']:.0f} ratées sur {m[f'{prefix}_failures']:.0f}, "
              f"{m[f'{prefix}_inspections_per_machine_week']:.1f} inspections / semaine, "
              f"calendrier {m[f'{prefix}_calendar_recall_same_budget']:.1%})")
    print(f"Types d'alerte (precision : part suivie d'une panne dans l'horizon) :\n{types.round(3).to_string()}")
    print("Étapes :")
    for name, s in stages.items():
        carbon = f"  {s['energy_kwh'] * 1000:.3f} Wh  {s['co2_g']:.4f} gCO₂eq" if "co2_g" in s else ""
        print(f"  {name:24} {s['duration_s']:7.1f} s{carbon}")
    print(f"Modèle : {saved[0]}")
    print(f"Rapports : {reports}")
    if run_id:
        status = "nouvelle version" if new_version else "modèle inchangé, version existante"
        print(f"Run MLflow : {run_id} ; registre indusense-panne-{args.horizon}h : {status} {version}")


if __name__ == "__main__":
    sys.exit(main())
