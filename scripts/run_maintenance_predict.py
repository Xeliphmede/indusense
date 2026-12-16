"""Score un gold avec le modèle de maintenance et écrit ses alertes, avec leurs raisons, en CSV.

    uv run python scripts/run_maintenance_predict.py                    # modèle local models/, split test du gold
    uv run python scripts/run_maintenance_predict.py --split all --model-uri models:/indusense-panne-24h/latest
"""

import argparse
import logging
import os
import sys
from datetime import datetime
from pathlib import Path

os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")

from indusense import config


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Alertes du modèle de maintenance, avec les familles de features "
                                                 "qui les expliquent (SHAP).")
    parser.add_argument("--horizon", type=int, default=24, help="modèle local de cet horizon (défaut : %(default)s)")
    parser.add_argument("--model", default="xgboost", help="modèle local (défaut : %(default)s)")
    parser.add_argument("--model-uri", help="modèle MLflow (ex. models:/indusense-panne-24h/latest) au lieu du "
                                            "modèle local")
    parser.add_argument("--gold", default=config.GOLD_URL, help="parquet du gold, chemin ou URL (défaut : %(default)s)")
    parser.add_argument("--split", choices=["train", "validation", "test", "all"], default="test",
                        help="lignes scorées, selon split_set (défaut : %(default)s)")
    parser.add_argument("--output", type=Path, help="CSV écrit (défaut : reports/predictions/alertes_<horodatage>.csv)")
    parser.add_argument("--tracking-uri", default=config.MLFLOW_TRACKING_URI, help="MLflow (défaut : %(default)s)")
    args = parser.parse_args(argv)

    from indusense.maintenance.data import load_gold
    from indusense.maintenance.predict import predict_alerts
    from indusense.maintenance.train import load_local_model, model_path

    if args.model_uri:
        import mlflow

        from indusense.maintenance.train import load_model

        logging.getLogger("mlflow").setLevel(logging.WARNING)  # après l'import : MLflow règle son logger à l'import
        mlflow.set_tracking_uri(args.tracking_uri)
        model, metadata = load_model(args.model_uri)
    else:
        try:
            model, metadata = load_local_model(model_path(args.model, args.horizon))
        except FileNotFoundError as error:
            print(f"{error} ; lancer d'abord scripts/run_maintenance_pipeline.py --model {args.model} "
                  f"--horizon {args.horizon}", file=sys.stderr)
            return 1
    df = load_gold(args.gold)
    if args.split != "all":
        df = df[df["split_set"] == args.split]
    alerts = predict_alerts(model, metadata, df)

    output = args.output or config.REPORTS_DIR / "predictions" / f"alertes_{datetime.now():%Y%m%d-%H%M%S}.csv"
    output.parent.mkdir(parents=True, exist_ok=True)
    alerts.to_csv(output, index=False)
    print(f"{len(alerts)} alerte(s) sur {len(df)} heure(s), seuil {metadata['threshold']:.3f} : {output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
