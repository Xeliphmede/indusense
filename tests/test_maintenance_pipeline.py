"""Script `run_maintenance_pipeline.py` de bout en bout, sur un petit gold synthétique, avec des dossiers de sortie
et un MLflow temporaires ; puis `run_maintenance_predict.py` sur le modèle produit."""

import importlib.util
import json

import mlflow
import numpy as np
import pandas as pd
import pytest

from indusense import config
from indusense.settings import PROJECT_ROOT


def load_script(name: str):
    spec = importlib.util.spec_from_file_location(name, PROJECT_ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


pipeline = load_script("run_maintenance_pipeline")
predict = load_script("run_maintenance_predict")


@pytest.fixture(scope="module")
def gold_path(tmp_path_factory) -> str:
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
    path = tmp_path_factory.mktemp("gold") / "gold.parquet"
    pd.concat(frames, ignore_index=True).to_parquet(path)
    return str(path)


@pytest.fixture
def outputs(tmp_path, monkeypatch):
    """Dossiers de sortie et MLflow temporaires."""
    monkeypatch.setattr(config, "MODELS_DIR", tmp_path / "models")
    monkeypatch.setattr(config, "REPORTS_DIR", tmp_path / "reports")
    monkeypatch.setattr(config, "FIGURES_DIR", tmp_path / "reports" / "figures")
    monkeypatch.setattr(config, "MLFLOW_ARTIFACTS", tmp_path / "mlruns")
    monkeypatch.setattr(config, "SHAP_SAMPLE", 300)
    return tmp_path


def run(gold_path, outputs, *options):
    argv = ["--gold", gold_path, "--quick", "--no-carbon", "--tracking-uri", f"sqlite:///{outputs}/mlflow.db",
            *options]
    assert pipeline.main(argv) == 0
    reports = outputs / "reports" / "maintenance" / "24h"
    return reports, json.loads((reports / "metrics.json").read_text())


REPORTS = {"baseline.csv", "arbitrage.csv", "stages.csv", "top_features.csv", "family_effect.csv",
           "alert_types.csv", "alert_reasons.csv", "metrics.json"}


def test_pipeline_writes_model_reports_and_mlflow_run(gold_path, outputs):
    reports, metrics = run(gold_path, outputs, "--tune")

    assert REPORTS | {"tuning_trials.csv"} <= {p.name for p in reports.iterdir()}
    figures = {p.name for p in (outputs / "reports" / "figures" / "maintenance" / "24h").iterdir()}
    assert {"pr_curves.png", "optuna_history.png", "shap_beeswarm.png", "shap_bar.png"} <= figures
    assert any(name.startswith("shap_waterfall_") for name in figures)
    assert sum(name.startswith("shap_dependence_") for name in figures) == 3
    arbitrage = pd.read_csv(reports / "arbitrage.csv")
    assert len(arbitrage) == 4 and (arbitrage["décision"] == "retenu").sum() == 1
    assert {"test_pr_auc", "val_recall_per_failure", "threshold", "cv_pr_auc_tuned"} <= metrics.keys()
    assert (outputs / "models" / "maintenance_xgboost_24h.json").exists()

    mlflow.set_tracking_uri(f"sqlite:///{outputs}/mlflow.db")
    run_info = mlflow.search_runs(experiment_names=[config.MLFLOW_EXPERIMENT], output_format="list")[0]
    assert run_info.info.run_name == "xgboost-24h" and run_info.info.status == "FINISHED"
    artifacts = {a.path for a in mlflow.MlflowClient().list_artifacts(run_info.info.run_id, "reports")}
    assert "reports/arbitrage.csv" in artifacts
    assert mlflow.MlflowClient().get_registered_model("indusense-panne-24h").latest_versions
    alerts = pd.read_csv(reports / "alert_reasons.csv")
    assert set(alerts["type"]) <= {"rechute", "capteur", "contexte"}
    assert alerts["fiabilité"].between(0, 1).all() and alerts["détail"].str.contains(" = ").all()
    types = pd.read_csv(reports / "alert_types.csv", index_col="type")
    assert types["alertes test"].sum() == len(alerts)


def test_unchanged_model_does_not_create_a_new_version(gold_path, outputs):
    run(gold_path, outputs)
    run(gold_path, outputs)
    client = mlflow.MlflowClient(tracking_uri=f"sqlite:///{outputs}/mlflow.db")
    assert len(client.search_runs([client.get_experiment_by_name(config.MLFLOW_EXPERIMENT).experiment_id])) == 2
    versions = client.search_model_versions("name='indusense-panne-24h'")
    assert len(versions) == 1 and versions[0].tags["fingerprint"]


def test_pipeline_without_mlflow_creates_no_run(gold_path, outputs):
    run(gold_path, outputs, "--no-mlflow")
    assert not (outputs / "mlflow.db").exists()
    assert (outputs / "models" / "maintenance_xgboost_24h.meta.json").exists()


def test_two_runs_give_the_same_results(gold_path, outputs):
    """Idempotence : la seconde exécution écrase la première et retrouve les mêmes scores et rapports."""
    reports, first = run(gold_path, outputs, "--no-mlflow", "--tune")
    snapshot = {name: pd.read_csv(reports / name) for name in REPORTS - {"metrics.json", "stages.csv"}}
    trials = pd.read_csv(reports / "tuning_trials.csv").drop(columns="duration")
    (reports / "orphelin.csv").write_text("x")

    reports, second = run(gold_path, outputs, "--no-mlflow", "--tune")
    assert second == first
    for name, table in snapshot.items():
        pd.testing.assert_frame_equal(pd.read_csv(reports / name), table)
    pd.testing.assert_frame_equal(pd.read_csv(reports / "tuning_trials.csv").drop(columns="duration"), trials)
    assert not (reports / "orphelin.csv").exists()


def test_bad_gold_keeps_previous_results(gold_path, outputs, tmp_path, capsys):
    """Gold introuvable ou incomplet : message clair, code 1, modèle et rapports précédents intacts."""
    reports, _ = run(gold_path, outputs, "--no-mlflow")
    before = {p.name: p.read_bytes() for p in [*reports.iterdir(), *(outputs / "models").iterdir()]}
    broken = tmp_path / "troue.parquet"
    pd.read_parquet(gold_path).drop(index=100).to_parquet(broken)
    for path, message in [(tmp_path / "absent.parquet", "Gold illisible"), (broken, "1 trou(s)")]:
        assert pipeline.main(["--gold", str(path), "--no-mlflow", "--no-carbon"]) == 1
        assert message in capsys.readouterr().err
    assert {p.name: p.read_bytes() for p in [*reports.iterdir(), *(outputs / "models").iterdir()]} == before


def test_invalid_horizon_is_refused():
    with pytest.raises(SystemExit):
        pipeline.parse_args(["--horizon", "0"])


def test_predict_without_model_explains_what_to_run(gold_path, outputs, capsys):
    assert predict.main(["--gold", gold_path]) == 1
    assert "run_maintenance_pipeline.py" in capsys.readouterr().err


def test_predict_on_new_data_without_split(gold_path, outputs, tmp_path):
    run(gold_path, outputs, "--no-mlflow")
    fresh, output = tmp_path / "nouveau.parquet", tmp_path / "alertes.csv"
    pd.read_parquet(gold_path).drop(columns="split_set").to_parquet(fresh)
    assert predict.main(["--gold", str(fresh), "--split", "all", "--output", str(output)]) == 0
    assert len(pd.read_csv(output))


@pytest.mark.parametrize("kind", ["logreg", "random_forest"])
def test_pipeline_keeps_a_baseline_when_asked(gold_path, outputs, kind):
    run(gold_path, outputs, "--no-mlflow", "--model", kind)
    assert (outputs / "models" / f"maintenance_{kind}_24h.joblib").exists()


def test_predict_from_local_model(gold_path, outputs):
    run(gold_path, outputs, "--no-mlflow")
    output = outputs / "alertes.csv"
    assert predict.main(["--gold", gold_path, "--output", str(output)]) == 0
    metadata = json.loads((outputs / "models" / "maintenance_xgboost_24h.meta.json").read_text())
    alerts = pd.read_csv(output)
    assert len(alerts) and (alerts["score"] >= metadata["threshold"] - 1e-4).all()
    assert alerts["détail"].str.len().gt(0).all()
    assert alerts["fiabilité"].notna().all()


def test_predict_from_mlflow_registry(gold_path, outputs):
    run(gold_path, outputs)
    output = outputs / "alertes.csv"
    assert predict.main(["--gold", gold_path, "--output", str(output), "--model-uri",
                         "models:/indusense-panne-24h/latest", "--tracking-uri",
                         f"sqlite:///{outputs}/mlflow.db"]) == 0
    assert len(pd.read_csv(output))
