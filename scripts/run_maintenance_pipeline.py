"""Rejoue toute la chaîne d'entraînement en une commande et enregistre le modèle dans MLflow.

    uv run python scripts/run_maintenance_pipeline.py              # XGBoost, cible 24 h, optimisation Optuna (24 essais)
    uv run python scripts/run_maintenance_pipeline.py --quick      # vérification rapide de la chaîne (2 essais, 2 plis)
    uv run mlflow ui --backend-store-uri sqlite:///mlflow.db   # consulter les runs
"""

import argparse
import logging
import os
import sys
from dataclasses import replace

os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")

from indusense.maintenance.config import TrainingConfig  # noqa: E402
from indusense.maintenance.model import DEFAULTS  # noqa: E402


def parse_config(argv: list[str] | None = None) -> TrainingConfig:
    default = TrainingConfig()
    parser = argparse.ArgumentParser(
        description="Données → entraînement → optimisation → évaluation → explicabilité → sauvegarde, "
                    "dans un run MLflow ; le modèle est enregistré dans le registre.")
    parser.add_argument("--model", choices=list(DEFAULTS), default=default.model, help="modèle (défaut : %(default)s)")
    parser.add_argument("--gold", default=default.gold, help="parquet du gold, chemin ou URL (défaut : %(default)s)")
    parser.add_argument("--horizon", type=int, default=default.horizon,
                        help="cible : panne entre t+1 h et t+HORIZON h (défaut : %(default)s)")
    parser.add_argument("--trials", type=int, help=f"essais Optuna (défaut : {default.n_trials})")
    parser.add_argument("--folds", type=int, help=f"plis de validation croisée temporelle (défaut : {default.n_folds})")
    parser.add_argument("--no-tune", action="store_true", help="garder les réglages de départ, sans Optuna")
    parser.add_argument("--no-carbon", action="store_true", help="ne pas mesurer énergie et CO₂ (CodeCarbon)")
    parser.add_argument("--quick", action="store_true", help="vérification rapide : 2 essais sur 2 plis")
    parser.add_argument("--tracking-uri", default=default.tracking_uri, help="MLflow (défaut : %(default)s)")
    args = parser.parse_args(argv)

    config = TrainingConfig(gold=args.gold, horizon=args.horizon, model=args.model, tune=not args.no_tune,
                            carbon=not args.no_carbon, tracking_uri=args.tracking_uri,
                            registered_model=f"indusense-panne-{args.horizon}h")
    if args.quick:
        config = config.quick()
    if args.trials is not None:
        config = replace(config, n_trials=args.trials)
    if args.folds is not None:
        config = replace(config, n_folds=args.folds)
    return config


def main(argv: list[str] | None = None) -> int:
    config = parse_config(argv)
    from indusense.maintenance.pipeline import run_training

    logging.getLogger("mlflow").setLevel(logging.WARNING)  # après l'import : MLflow règle son logger à l'import

    result = run_training(config)
    m = result.metrics
    print(f"Modèle {config.model}, cible {config.horizon} h, réglages {'optimisés' if result.tuned else 'de départ'}")
    print(f"  réglages : {result.params}")
    print(f"  seuil (F{config.beta:g} max en validation) : {result.threshold:.3f}")
    for split, name in [("val", "validation"), ("test", "test")]:
        print(f"  {name:10} PR-AUC {m[f'{split}_pr_auc']:.3f}  ROC-AUC {m[f'{split}_roc_auc']:.3f}  "
              f"Precision {m[f'{split}_precision']:.3f}  Recall {m[f'{split}_recall']:.3f}  "
              f"F{config.beta:g} {m[f'{split}_f_beta']:.3f}")
    print("  critère métier (inspection entre 36 h et 13 h avant la panne) :")
    for split, name in [("val", "validation"), ("test", "test")]:
        print(f"  {name:10} aire {m[f'{split}_area_recall_per_failure']:.3f}  "
              f"Recall par panne {m[f'{split}_recall_per_failure']:.1%} "
              f"({m[f'{split}_missed_failures']:.0f} ratées sur {m[f'{split}_failures']:.0f})  "
              f"{m[f'{split}_inspections_per_machine_week']:.1f} inspections / machine / semaine  "
              f"(calendrier au même budget : {m[f'{split}_calendar_recall_same_budget']:.1%})")
    print("Étapes :")
    for stage, measured in result.stages.items():
        energy = f"  {measured['energy_wh']:.3f} Wh  {measured['co2_g'] * 1000:.2f} mg CO₂" if "energy_wh" in measured else ""
        print(f"  {stage:15} {measured['duration_s']:7.1f} s{energy}")
    print(f"Run MLflow : {result.run_id}")
    print(f"Modèle enregistré : {config.registered_model}, version {result.model_version}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
