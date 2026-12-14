"""Score un gold avec un modèle enregistré dans MLflow et écrit ses alertes, avec leurs raisons, en CSV.

    uv run python scripts/run_maintenance_predict.py                       # dernière version, split test du gold par défaut
    uv run python scripts/run_maintenance_predict.py --split all --model-uri models:/indusense-panne-24h/3
"""

import argparse
import logging
import os
import sys
from datetime import datetime
from pathlib import Path

os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")

from indusense.maintenance.config import TrainingConfig  # noqa: E402
from indusense.settings import PROJECT_ROOT  # noqa: E402

PREDICTIONS_DIR = PROJECT_ROOT / "artifacts" / "predictions"


def main(argv: list[str] | None = None) -> int:
    default = TrainingConfig()
    parser = argparse.ArgumentParser(description="Alertes d'un modèle enregistré, avec les familles de features "
                                                 "qui les expliquent (SHAP).")
    parser.add_argument("--model-uri", default=f"models:/{default.registered_model}/latest",
                        help="modèle MLflow (défaut : %(default)s)")
    parser.add_argument("--gold", default=default.gold, help="parquet du gold, chemin ou URL (défaut : %(default)s)")
    parser.add_argument("--split", choices=["train", "validation", "test", "all"], default="test",
                        help="lignes scorées, selon split_set (défaut : %(default)s)")
    parser.add_argument("--output", type=Path, help=f"CSV écrit (défaut : {PREDICTIONS_DIR}/alertes_<horodatage>.csv)")
    parser.add_argument("--tracking-uri", default=default.tracking_uri, help="MLflow (défaut : %(default)s)")
    args = parser.parse_args(argv)

    import mlflow

    from indusense.maintenance.data import load_gold
    from indusense.maintenance.predict import predict_alerts
    from indusense.maintenance.train import load_model

    logging.getLogger("mlflow").setLevel(logging.WARNING)  # après l'import : MLflow règle son logger à l'import

    mlflow.set_tracking_uri(args.tracking_uri)
    model, metadata = load_model(args.model_uri)
    df = load_gold(args.gold)
    if args.split != "all":
        df = df[df["split_set"] == args.split]
    alerts = predict_alerts(model, metadata, df)

    output = args.output or PREDICTIONS_DIR / f"alertes_{datetime.now():%Y%m%d-%H%M%S}.csv"
    output.parent.mkdir(parents=True, exist_ok=True)
    alerts.to_csv(output, index=False)
    print(f"{len(alerts)} alerte(s) sur {len(df)} heure(s), seuil {metadata['threshold']:.3f} : {output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
