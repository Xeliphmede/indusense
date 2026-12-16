"""Défauts visuels en une commande : images → contrôles → entraînement → évaluation → sauvegarde → MLflow.
Orchestration seule : les calculs sont dans `indusense.vision`. Demande le groupe dl (`uv sync --group dl`).

    uv run python scripts/run_vision_pipeline.py                       # PatchCore retenu, auto-encodeur comparé
    uv run python scripts/run_vision_pipeline.py --only                # PatchCore seul, sans la comparaison
    uv run python scripts/run_vision_pipeline.py --model autoencoder   # retenir l'auto-encodeur du TP
    uv run python scripts/run_vision_pipeline.py --quick --no-mlflow   # vérification rapide

Produit, en écrasant l'exécution précédente (idempotent) :
- `models/vision_<modèle>_metal_nut.*` : modèle retenu, son seuil et, pour PatchCore, sa mémoire ;
- `reports/vision/` : comparison.csv, by_defect.csv, thresholds.csv, test_scores.csv, stages.csv, emissions.csv,
  metrics.json ;
- `reports/figures/vision/pipeline/` : histogrammes, confusion, heatmaps, courbe d'apprentissage ;
- sauf `--no-mlflow` : un run MLflow avec ces fichiers, le modèle enregistré `indusense-defauts-visuels`.
"""

import argparse
import json
import logging
import os
import shutil
import sys

os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")  # messages techniques de TensorFlow

from indusense import config

KINDS = ["patchcore", "autoencoder"]


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Entraîne les détecteurs de défauts visuels, les évalue et sauvegarde "
                                                 "le modèle retenu.")
    parser.add_argument("--model", choices=KINDS, default="patchcore", help="modèle retenu (défaut : %(default)s)")
    parser.add_argument("--only", action="store_true", help="n'entraîner que le modèle retenu, sans comparaison")
    parser.add_argument("--size", type=int, default=256, help="côté des images, en pixels (défaut : %(default)s)")
    parser.add_argument("--epochs", type=int, default=300,
                        help="époques au plus pour l'auto-encodeur (défaut : %(default)s)")
    parser.add_argument("--percentile", type=float, default=99,
                        help="centile des saines de validation qui fixe le seuil (défaut : %(default)s)")
    parser.add_argument("--no-carbon", action="store_true", help="ne pas mesurer énergie et CO₂ (CodeCarbon)")
    parser.add_argument("--no-mlflow", action="store_true", help="ne pas créer de run MLflow")
    parser.add_argument("--tracking-uri", default=config.MLFLOW_TRACKING_URI, help="MLflow (défaut : %(default)s)")
    parser.add_argument("--quick", action="store_true", help="vérification rapide : 2 époques, images de 128 pixels, "
                                                             "sorties à part (suffixe _quick), hors registre")
    args = parser.parse_args(argv)
    if args.quick:
        args.epochs, args.size = 2, min(args.size, 128)
    if args.size % 64:
        parser.error("--size doit être un multiple de 64")
    if not 0 < args.percentile <= 100:
        parser.error("--percentile doit être entre 0 et 100")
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

    from indusense.maintenance.carbon import measure, stage_table
    from indusense.vision import anomaly, dataset, detector as det, train

    carbon = not args.no_carbon

    # 1. Données : téléchargées si besoin, contrôlées avant de toucher aux résultats précédents
    root = dataset.download()
    problems = dataset.check(root)
    if problems:
        print(f"Images refusées ({root}) :", *problems, sep="\n  - ", file=sys.stderr)
        return 1
    suffix = "_quick" if args.quick else ""  # un essai rapide n'écrase ni le vrai modèle ni ses rapports
    reports = reset(config.REPORTS_DIR / f"vision{suffix}")
    figures = reset(config.FIGURES_DIR / "vision" / f"pipeline{suffix}")
    stages: dict[str, dict] = {}

    def step(name: str):
        return measure(name, carbon, reports if carbon else None)

    def save_figure(fig, name: str) -> None:
        fig.savefig(figures / name, dpi=110, bbox_inches="tight")
        plt.close(fig)

    with step("data") as stages["data"]:
        data = dataset.load(size=args.size)

    # 2. Entraînement sur les seules saines ; seuil fixé sur la validation
    kinds = [args.model] if args.only else [args.model, *[k for k in KINDS if k != args.model]]
    detectors, histories = {}, {}
    for kind in kinds:
        with step(f"training {kind}") as stages[f"training {kind}"]:
            detectors[kind], histories[kind] = det.train_detector(kind, data, args.percentile, args.epochs)

    # 3. Évaluation sur le test
    results, maps, scores = {}, {}, {}
    with step("evaluation") as stages["evaluation"]:
        for kind, detector in detectors.items():
            scores[kind], maps[kind] = detector.predict(data.x_test)
            low, high = anomaly.auroc_interval(data.y_test, scores[kind])
            results[kind] = anomaly.detection_metrics(data.y_test, scores[kind], detector.threshold) | {
                "auroc_low": low, "auroc_high": high,
                "pixel_auroc": anomaly.pixel_auroc(maps[kind], data.masks_test), "threshold": detector.threshold}
    retained = detectors[args.model]
    metrics, best = results[args.model], scores[args.model]
    comparison = pd.DataFrame(results).T
    comparison.insert(0, "retenu", [kind == args.model for kind in comparison.index])
    comparison.to_csv(reports / "comparison.csv", index_label="modèle")
    per_defect = anomaly.by_defect(data, best, retained.threshold)
    per_defect.to_csv(reports / "by_defect.csv")
    anomaly.threshold_table(retained.predict(data.x_val)[0], data.y_test, best).to_csv(reports / "thresholds.csv")
    pd.DataFrame({"image": [p.relative_to(root).as_posix() for p in data.paths["test"]], "type": data.defect_test,
                  "score": best, "alerte": best > retained.threshold, "défaut": data.y_test == 1,
                  }).to_csv(reports / "test_scores.csv", index=False)

    # 4. Figures : un exemple typique (score médian) de chaque type, puis les erreurs du modèle retenu
    names = {kind: det.LABELS[kind] for kind in kinds}
    by_name = [{names[k]: v for k, v in d.items()} for d in (maps, scores)]
    thresholds = {names[k]: d.threshold for k, d in detectors.items()}
    typical = []
    for kind in [dataset.GOOD, *per_defect.index]:
        found = np.flatnonzero(data.defect_test == kind)
        typical.append(int(found[np.argmin(np.abs(best[found] - np.median(best[found])))]))
    wrong = np.flatnonzero((best > retained.threshold) != (data.y_test == 1))[:8].tolist()
    save_figure(anomaly.histogram_figure(data.y_test, by_name[1], thresholds), "histograms.png")
    save_figure(anomaly.confusion_figure(data.y_test, best, retained.threshold), "confusion_test.png")
    save_figure(anomaly.comparison_figure(data, *by_name, thresholds, typical), "heatmaps.png")
    if wrong:
        save_figure(anomaly.comparison_figure(data, *by_name, thresholds, wrong), "errors.png")
    if histories.get("autoencoder"):
        save_figure(train.history_figure({names["autoencoder"]: histories["autoencoder"]}), "learning_curve.png")

    # 5. Sauvegarde, puis contrôle : le modèle relu doit donner les mêmes scores
    with step("save") as stages["save"]:
        path = train.model_path(retained.category, retained.kind)
        files = det.save(retained, path.with_name(path.name + suffix))
        reloaded = det.load(files[0].with_suffix(""))
        if not np.allclose(reloaded.predict(data.x_val)[0], retained.predict(data.x_val)[0], rtol=1e-4):
            raise RuntimeError("le modèle sauvegardé ne redonne pas les mêmes scores")
    stage_table(stages).to_csv(reports / "stages.csv")
    (reports / "metrics.json").write_text(json.dumps(metrics, indent=2, default=float))

    # 6. Suivi MLflow
    run = None
    if not args.no_mlflow:
        logging.getLogger("mlflow").setLevel(logging.ERROR)  # après l'import : MLflow règle son logger à l'import
        totals = {f"stage_{name.replace(' ', '_')}_{k}": v for name, s in stages.items() for k, v in s.items()}
        others = {f"{k}_test_auroc": results[k]["auroc"] for k in kinds if k != args.model}
        params = {"model": args.model, "size": args.size, "percentile": args.percentile, "seed": config.RANDOM_SEED,
                  "n_train": len(data.x_train), "n_validation": len(data.x_val), "compared": ", ".join(kinds),
                  "quick": args.quick} | ({"max_epochs": args.epochs} if args.model == "autoencoder" else {})
        run_id = train.log_run(f"pipeline-{args.model}", params,
                               {f"test_{k}": v for k, v in metrics.items()} | others | totals,
                               model=retained.backend.model if args.model == "autoencoder" else None,
                               history=histories[args.model], tracking_uri=args.tracking_uri,
                               artifact_dirs={"reports": reports, "figures": figures})
        # un essai rapide n'entre pas au registre : « latest » doit rester un modèle utilisable
        run = (run_id, *(det.register(run_id, retained, files) if not args.quick else (None, False)))

    summary(results, per_defect, stages, args, files, reports, run)
    return 0


def summary(results, per_defect, stages, args, files, reports, run) -> None:
    for kind, m in results.items():
        mark = " (retenu)" if kind == args.model else ""
        print(f"{kind}{mark} : AUROC image {m['auroc']:.3f} [{m['auroc_low']:.2f} ; {m['auroc_high']:.2f}], "
              f"pixel {m['pixel_auroc']:.3f} | seuil {m['threshold']:.4g} : {m['tp']} défauts trouvés sur "
              f"{m['tp'] + m['fn']}, {m['fp']} fausse(s) alerte(s) sur {m['fp'] + m['tn']} saines")
    print(f"Par défaut ({args.model}) :\n{per_defect.round(3).to_string()}")
    print("Étapes :")
    for name, s in stages.items():
        carbon = f"  {s['energy_kwh'] * 1000:.3f} Wh  {s['co2_g']:.4f} gCO₂eq" if "co2_g" in s else ""
        print(f"  {name:22} {s['duration_s']:7.1f} s{carbon}")
    print("Modèle :", *files)
    print(f"Rapports : {reports}")
    if run:
        run_id, version, new = run
        status = ("essai rapide, non enregistré au registre" if version is None
                  else f"registre indusense-defauts-visuels : {'nouvelle version' if new else 'modèle inchangé, version'}"
                       f" {version}")
        print(f"Run MLflow : {run_id} ; {status}")


if __name__ == "__main__":
    sys.exit(main())
