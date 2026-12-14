"""Pipeline d'entraînement de bout en bout, sur un petit gold synthétique et un MLflow temporaire."""

import numpy as np
import pandas as pd
import pytest

from indusense.maintenance.config import TrainingConfig
from indusense.maintenance.pipeline import run_training
from indusense.maintenance.predict import predict_alerts
from indusense.maintenance.train import load_model


@pytest.fixture(scope="module")
def gold() -> pd.DataFrame:
    """3 machines, 900 heures : une panne toutes les 40 à 80 h, la température monte dans les 12 h qui précèdent."""
    rng = np.random.default_rng(0)
    frames = []
    for machine in ["MACH-01", "MACH-02", "MACH-03"]:
        hours = 900
        incidents = np.zeros(hours)
        at = np.cumsum(rng.integers(40, 80, size=20))
        incidents[at[at < hours]] = 1
        warming = pd.Series(incidents[::-1]).rolling(12, min_periods=1).max().to_numpy()[::-1]  # 12 h avant
        start = pd.Timestamp("2026-01-01") + pd.to_timedelta(np.arange(hours), unit="h")
        frames.append(pd.DataFrame({
            "machine_id_std": machine, "window_start": start, "window_end": start + pd.Timedelta(hours=1),
            "split_set": np.select([np.arange(hours) < 540, np.arange(hours) < 720], ["train", "validation"], "test"),
            "temp_mean_1h": 60 + 8 * warming + rng.normal(0, 2, hours),
            "voltage_mean_1h": 230 + rng.normal(0, 3, hours),
            "pressure_mean_1h": np.where(rng.random(hours) < 0.05, np.nan, 5 + rng.normal(0, 0.5, hours)),
            "incident_count_1h": incidents,
            "incident_count_prev_24h": pd.Series(incidents).rolling(24, min_periods=1).sum().shift(1).fillna(0),
        }))
    return pd.concat(frames, ignore_index=True)


@pytest.mark.parametrize("kind", ["xgboost", "logreg", "random_forest"])
def test_training_pipeline_logs_registers_and_reloads(gold, kind, tmp_path):
    config = TrainingConfig(model=kind, n_trials=2, n_folds=2, carbon=False, gold="synthétique",
                            tracking_uri=f"sqlite:///{tmp_path}/mlflow.db",
                            artifact_location=(tmp_path / "mlruns").as_uri(), registered_model=f"test-{kind}")
    result = run_training(config, gold=gold)

    import mlflow

    run = mlflow.get_run(result.run_id)
    assert run.info.status == "FINISHED"
    assert {"test_pr_auc", "val_recall", "threshold", "test_recall_per_failure", "val_area_recall_per_failure",
            "test_calendar_recall_same_budget"} <= run.data.metrics.keys()
    assert run.data.tags["settings"] == ("optimisés" if result.tuned else "départ")
    artifacts = {a.path for folder in ["evaluation", "explainability", "tuning"]
                 for a in mlflow.MlflowClient().list_artifacts(result.run_id, folder)}
    assert {"explainability/alert_reasons.csv", "explainability/beeswarm.png", "tuning/trials.csv"} <= artifacts
    assert result.metrics["test_pr_auc"] > gold.loc[gold["split_set"] == "test", "incident_count_1h"].mean()

    model, metadata = load_model(f"models:/test-{kind}/{result.model_version}")
    assert metadata["threshold"] == pytest.approx(result.threshold)
    test = gold[gold["split_set"] == "test"]
    alerts = predict_alerts(model, metadata, test)
    assert len(alerts) and (alerts["score"] >= metadata["threshold"] - 1e-4).all()
    assert alerts["raisons"].str.len().gt(0).all()
