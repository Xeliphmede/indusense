"""Pipeline d'entraînement : données → entraînement → optimisation → évaluation → explicabilité → sauvegarde.

Tout se passe dans un run MLflow : réglages, métriques, figures, tableaux et modèle enregistré dans le registre.
Chaque étape est mesurée (durée, énergie, CO₂). Les règles sont celles des notebooks :

1. cible sans fuite « panne entre t+1 h et t+`horizon` h », split temporel fourni ;
2. modèle aux réglages de départ (`models.DEFAULTS`) ;
3. Optuna sur des plis temporels du train ; le réglage optimisé n'est gardé que s'il bat celui de départ en
   PR-AUC de validation ;
4. seuil au F-beta maximal sur la validation, puis test lu une seule fois : métriques par heure, et critère
   métier, le Recall par panne avec au moins 12 h d'avance (inspection entre 36 h et 13 h avant la panne) : aire
   sous la courbe Recall par panne / inspections, et au seuil, comparé à un calendrier au même budget ;
5. SHAP sur le test : effet de chaque famille de features, raisons de chaque alerte ;
6. modèle enregistré avec ses métadonnées (seuil, features, horizon, réglages).
"""

import warnings
from dataclasses import asdict, dataclass, field

import mlflow
import pandas as pd
from mlflow.models import infer_signature
from sklearn.metrics import average_precision_score

from indusense.maintenance import figures
from indusense.maintenance.carbon import measure
from indusense.maintenance.config import TrainingConfig
from indusense.maintenance.data import Dataset, failures, load_gold, prepare
from indusense.maintenance.evaluate import best_f_beta_threshold, evaluate_inspections, hour_metrics, inspection_area
from indusense.maintenance.explain import by_family, contributions, explain_alerts, mean_abs_by_family, shap_explanation
from indusense.maintenance.model import DEFAULTS, LABELS
from indusense.maintenance.train import fit, git_revision, log_csv, log_figure, log_stage, use_experiment
from indusense.maintenance.tune import tune

SKOPS_TRUSTED_TYPES = {"logreg": ["numpy.dtype"],  # SimpleImputer
                       "random_forest": ["sklearn.tree._tree.Tree"]}


@dataclass
class TrainingResult:
    run_id: str
    model_uri: str
    model_version: str | None
    params: dict  # réglages du modèle retenu
    tuned: bool  # True si le réglage optimisé a été gardé
    threshold: float
    metrics: dict = field(default_factory=dict)
    stages: dict[str, dict] = field(default_factory=dict)  # durée, énergie et CO₂ de chaque étape


def run_training(config: TrainingConfig, gold: pd.DataFrame | None = None) -> TrainingResult:
    """Rejoue toute la chaîne et enregistre le modèle. `gold` remplace la lecture de `config.gold` (tests)."""
    experiment_id = use_experiment(config.tracking_uri, config.experiment, config.artifact_location)
    kind, stages, metrics = config.model, {}, {}
    if kind not in DEFAULTS:
        raise ValueError(f"Modèle inconnu {kind!r} : choisir parmi {', '.join(DEFAULTS)}")

    with mlflow.start_run(experiment_id=experiment_id, run_name=f"{kind}-{config.horizon}h") as run:
        mlflow.set_tags({"git_revision": git_revision(), "model": LABELS[kind]})
        mlflow.log_params({k: v for k, v in asdict(config).items()
                           if k not in ("tracking_uri", "artifact_location", "experiment")})

        # 1. Données
        with measure("data", config.carbon) as stages["data"]:
            df = load_gold(config.gold) if gold is None else gold
            data = prepare(df, config.horizon)
        log_stage("data", stages["data"])
        log_data(data)

        # 2. Entraînement aux réglages de départ
        with measure("training", config.carbon) as stages["training"]:
            model = train(kind, data, config.seed)
        log_stage("training", stages["training"])
        params, tuned = dict(DEFAULTS[kind]), False
        val_baseline = average_precision_score(data.y("validation"), proba(model, data, "validation"))
        metrics["val_pr_auc_baseline"] = val_baseline

        # 3. Optimisation
        if config.tune:
            with measure("tuning", config.carbon) as stages["tuning"]:
                search = tune(kind, data, config.n_trials, config.n_folds, config.seed)
                tuned_model = train(kind, data, config.seed, **search.best_params)
            log_stage("tuning", stages["tuning"])
            val_tuned = average_precision_score(data.y("validation"), proba(tuned_model, data, "validation"))
            metrics |= {"cv_pr_auc_baseline": search.baseline_cv, "cv_pr_auc_tuned": search.best_cv,
                        "val_pr_auc_tuned": val_tuned}
            mlflow.log_params({f"tuned_{k}": v for k, v in search.best_params.items()})
            log_csv(search.trials, "tuning/trials.csv", index=False)
            if val_tuned > val_baseline:
                model, params, tuned = tuned_model, DEFAULTS[kind] | search.best_params, True
        mlflow.set_tag("settings", "optimisés" if tuned else "départ")
        mlflow.log_params({f"model_{k}": v for k, v in params.items()})

        # 4. Évaluation
        with measure("evaluation", config.carbon) as stages["evaluation"]:
            p_val, p_test = proba(model, data, "validation"), proba(model, data, "test")
            threshold = best_f_beta_threshold(data.y("validation"), p_val, config.beta)["threshold"]
            for split, p in [("val", p_val), ("test", p_test)]:
                y = data.y("validation" if split == "val" else "test")
                metrics |= {f"{split}_{k}": v for k, v in hour_metrics(y, p, threshold, config.beta).items()}
                metrics |= failure_metrics(split, data, p, threshold)
            metrics["threshold"] = threshold
            log_figure(figures.pr_curves({"validation": (data.y("validation"), p_val),
                                          "test": (data.y("test"), p_test)}, threshold), "evaluation/pr_curves.png")
            log_figure(figures.confusion(data.y("test"), p_test, threshold, f"Test, seuil {threshold:.3f}"),
                       "evaluation/confusion_test.png")
        log_stage("evaluation", stages["evaluation"])
        mlflow.log_metrics(metrics)

        # 5. Explicabilité
        with measure("explainability", config.carbon) as stages["explainability"]:
            X_test = data.X("test")
            background = data.X("train") if kind == "logreg" else None
            explanation = shap_explanation(model, X_test, background)
            families = by_family(contributions(explanation, X_test.index))
            alerts = explain_alerts(pd.Series(p_test, index=X_test.index), families, threshold)
            alerts = data.df.loc[alerts.index, ["machine_id_std", "window_start"]].join(alerts).assign(
                panne_dans_horizon=data.y("test")[alerts.index])
            effect = mean_abs_by_family(families)
            log_csv(alerts, "explainability/alert_reasons.csv", index=False)
            log_csv(effect.rename("mean_abs_contribution").to_frame(), "explainability/family_effect.csv")
            log_figure(figures.beeswarm(explanation), "explainability/beeswarm.png")
            log_figure(figures.family_bars(effect), "explainability/family_effect.png")
        log_stage("explainability", stages["explainability"])

        # 6. Sauvegarde
        with measure("save", config.carbon) as stages["save"]:
            X_val = data.X("validation").astype("float64")  # entiers en float : une valeur manquante reste admise
            if kind == "xgboost":
                flavor, options = mlflow.xgboost, {}
            else:  # sérialisation skops : types déclarés sûrs, le fichier est produit ici même
                flavor, options = mlflow.sklearn, {"skops_trusted_types": SKOPS_TRUSTED_TYPES[kind]}
            info = flavor.log_model(
                model, name="model", registered_model_name=config.registered_model, **options,
                signature=infer_signature(X_val, p_val), input_example=X_val.head(5),
                metadata={"threshold": threshold, "features": data.features, "horizon": config.horizon,
                          "kind": kind, "params": params, "beta": config.beta},
            )
        log_stage("save", stages["save"])
        totals = {name: sum(s.get(name, 0) for s in stages.values()) for name in ("duration_s", "energy_wh", "co2_g")}
        log_stage("total", totals if config.carbon else {"duration_s": totals["duration_s"]})

    return TrainingResult(run_id=run.info.run_id, model_uri=info.model_uri,
                          model_version=str(info.registered_model_version), params=params, tuned=tuned,
                          threshold=threshold, metrics=metrics, stages=stages)


def failure_metrics(split: str, data: Dataset, p, threshold: float) -> dict:
    """Critère métier sur un split : aire Recall par panne / inspections (calendrier : 0,5), puis au seuil, Recall
    par panne avec au moins 12 h d'avance, cas ratés, inspections par semaine, et Recall d'un calendrier au même
    budget. Pour information, le Recall par panne avec une inspection dans les `horizon` heures qui précèdent."""
    mask = data.masks["validation" if split == "val" else "test"]
    lead = evaluate_inspections(data.df, mask, p, threshold)
    budget = lead["inspections / machine / semaine"]
    within_horizon = evaluate_inspections(data.df, mask, p, threshold, lead_min=1, lead_max=data.horizon)
    return {f"{split}_area_recall_per_failure": inspection_area(data.df, mask, p),
            f"{split}_recall_per_failure": lead["Recall par panne"],
            f"{split}_failures": len(lead["par panne"]),
            f"{split}_missed_failures": int((~lead["par panne"]).sum()),
            f"{split}_inspections_per_machine_week": budget,
            f"{split}_calendar_recall_same_budget": min(1.0, budget / 7),
            f"{split}_recall_per_failure_within_horizon": within_horizon["Recall par panne"]}


def train(kind: str, data: Dataset, seed: int, **params):
    """Entraîne sur le train ; XGBoost s'arrête sur la validation."""
    return fit(kind, data.X("train"), data.y("train"), data.X("validation"), data.y("validation"), seed, **params)


def proba(model, data: Dataset, split: str):
    return model.predict_proba(data.X(split))[:, 1]


def log_data(data: Dataset) -> None:
    """Jeu de données du run (empreinte et schéma ; sa source est le paramètre `gold`), taille, taux de positifs et
    pannes par split."""
    with warnings.catch_warnings():  # schéma descriptif : l'avertissement sur les entiers vise la signature du modèle
        warnings.simplefilter("ignore", UserWarning)
        mlflow.log_input(mlflow.data.from_pandas(data.df, name="gold"), context="training")
    mlflow.log_param("n_features", len(data.features))
    fails = failures(data.df)
    for split, mask in data.masks.items():
        mlflow.log_metrics({f"data_rows_{split}": int(mask.sum()),
                            f"data_positive_rate_{split}": float(data.target[mask].mean()),
                            f"data_failures_{split}": int(fails[mask].sum())})
