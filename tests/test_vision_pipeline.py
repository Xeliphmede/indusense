"""Scripts `run_vision_pipeline.py` et `run_vision_predict.py` de bout en bout, sur une fausse catégorie MVTec, avec des
dossiers de sortie et un MLflow temporaires. ResNet50 garde des poids aléatoires : aucun téléchargement."""

import importlib.util
import json

import mlflow
import numpy as np
import pandas as pd
import pytest
from PIL import Image

pytest.importorskip("tensorflow", reason="groupe dl non installé (uv sync --group dl)")
pytest.importorskip("albumentations", reason="groupe dl non installé (uv sync --group dl)")

from indusense import config
from indusense.settings import PROJECT_ROOT
from indusense.vision import dataset, detector, patchcore

SIZE = 64


def load_script(name: str):
    spec = importlib.util.spec_from_file_location(name, PROJECT_ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


pipeline = load_script("run_vision_pipeline")
predict = load_script("run_vision_predict")


@pytest.fixture
def root(tmp_path, monkeypatch):
    """Disques gris sur fond sombre ; les défectueuses portent un carré blanc, repris par leur masque."""
    rng = np.random.default_rng(0)
    yy, xx = np.mgrid[:SIZE, :SIZE]
    disc = (yy - 32) ** 2 + (xx - 32) ** 2 < 500
    square = (abs(yy - 32) < 7) & (abs(xx - 40) < 7)

    def write(path, array):
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(array.astype(np.uint8)).save(path)

    def piece(defect=False):
        image = np.where(disc, 130, 20)[..., None] + rng.integers(0, 8, (SIZE, SIZE, 3))
        image[square & defect] = 255
        return image

    folder = tmp_path / "mvtec" / dataset.CATEGORY
    for i in range(15):
        write(folder / "train" / "good" / f"{i:03d}.png", piece())
    for i in range(4):
        write(folder / "test" / "good" / f"{i:03d}.png", piece())
        write(folder / "test" / "scratch" / f"{i:03d}.png", piece(defect=True))
        write(folder / "ground_truth" / "scratch" / f"{i:03d}_mask.png", square * 255)

    build = patchcore.build_extractor
    monkeypatch.setattr(patchcore, "build_extractor", lambda size: build(size, weights=None))
    monkeypatch.setattr(config, "MVTEC_DIR", tmp_path / "mvtec")
    monkeypatch.setattr(config, "MODELS_DIR", tmp_path / "models")
    monkeypatch.setattr(config, "REPORTS_DIR", tmp_path / "reports")
    monkeypatch.setattr(config, "FIGURES_DIR", tmp_path / "reports" / "figures")
    monkeypatch.setattr(config, "MLFLOW_ARTIFACTS", tmp_path / "mlruns")
    previous = mlflow.get_tracking_uri()
    yield folder
    mlflow.set_tracking_uri(previous)


def run(tmp_path, *options) -> int:
    return pipeline.main(["--size", str(SIZE), "--epochs", "2", "--no-carbon", "--tracking-uri",
                          f"sqlite:///{tmp_path}/mlflow.db", *options])


def test_pipeline_writes_model_reports_and_figures(root, tmp_path):
    assert run(tmp_path, "--no-mlflow") == 0
    reports = tmp_path / "reports" / "vision"
    assert {"comparison.csv", "by_defect.csv", "thresholds.csv", "test_scores.csv", "stages.csv",
            "metrics.json"} <= {p.name for p in reports.iterdir()}
    comparison = pd.read_csv(reports / "comparison.csv", index_col="modèle")
    assert list(comparison.index) == ["patchcore", "autoencoder"] and comparison["retenu"].tolist() == [True, False]
    assert json.loads((reports / "metrics.json").read_text())["auroc"] == 1.0  # carré blanc : défaut évident
    figures = {p.name for p in (tmp_path / "reports" / "figures" / "vision" / "pipeline").iterdir()}
    assert {"histograms.png", "confusion_test.png", "heatmaps.png", "learning_curve.png"} <= figures
    assert not (tmp_path / "mlflow.db").exists()


def test_identical_rerun_keeps_the_registered_version(root, tmp_path):
    for _ in range(2):
        assert run(tmp_path, "--only") == 0
    client = mlflow.MlflowClient()
    assert len(client.search_model_versions(f"name='{detector.REGISTERED_NAME}'")) == 1
    experiment = client.get_experiment_by_name("indusense-vision")
    assert len(client.search_runs([experiment.experiment_id])) == 2


def test_quick_run_keeps_the_real_model_and_the_registry_untouched(root, tmp_path):
    assert run(tmp_path, "--only", "--quick") == 0
    assert (tmp_path / "models" / "vision_patchcore_metal_nut_quick.keras").exists()
    assert not (tmp_path / "models" / "vision_patchcore_metal_nut.keras").exists()
    assert not mlflow.MlflowClient().search_registered_models()


def test_bad_data_stops_before_touching_previous_results(root, tmp_path, capsys):
    (root / "test" / "good" / "copie.png").write_bytes((root / "train" / "good" / "000.png").read_bytes())
    (root / "ground_truth" / "scratch" / "001_mask.png").unlink()
    previous = tmp_path / "reports" / "vision" / "metrics.json"
    previous.parent.mkdir(parents=True)
    previous.write_text("{}")
    assert run(tmp_path, "--no-mlflow") == 1
    message = capsys.readouterr().err
    assert "déjà dans l'entraînement : test/good/copie.png" in message and "001_mask.png" in message
    assert previous.read_text() == "{}"


@pytest.mark.parametrize("kind", detector.KINDS)
def test_saved_detector_gives_the_same_scores(root, tmp_path, kind):
    data = dataset.load(size=SIZE)
    trained, history = detector.train_detector(kind, data, epochs=1)
    assert (history is not None) == (kind == "autoencoder")
    detector.save(trained, tmp_path / "modele")
    loaded = detector.load(tmp_path / "modele")
    assert loaded.metadata() == trained.metadata() and loaded.fingerprint() == trained.fingerprint()
    assert np.allclose(loaded.predict(data.x_test)[0], trained.predict(data.x_test)[0], rtol=1e-4)


def test_predict_flags_defects_and_survives_a_broken_photo(root, tmp_path):
    assert run(tmp_path, "--only", "--no-mlflow") == 0
    (root / "test" / "scratch" / "abimee.png").write_text("pas une image")
    output = tmp_path / "sortie"
    assert predict.main([str(root / "test"), "--output", str(output)]) == 1  # une photo illisible
    table = pd.read_csv(output / "alertes.csv")
    assert len(table) == 9 and (table["statut"] == "illisible").sum() == 1
    defects = table[table["photo"].str.contains("scratch") & (table["statut"] != "illisible")]
    assert (defects["statut"] == "alerte").all()
    assert defects["zone_x"].between(28, 52).all() and defects["zone_y"].between(20, 44).all()
    assert all((output / name).is_file() for name in defects["heatmap"])


def test_predict_from_the_registry(root, tmp_path):
    assert run(tmp_path, "--only") == 0
    photo, output = root / "test" / "scratch" / "000.png", tmp_path / "sortie"
    uri = f"models:/{detector.REGISTERED_NAME}/1"
    assert predict.main([str(photo), "--model-uri", uri, "--tracking-uri", f"sqlite:///{tmp_path}/mlflow.db",
                         "--output", str(output), "--no-heatmaps"]) == 0
    assert pd.read_csv(output / "alertes.csv")["statut"].tolist() == ["alerte"]
    assert not (output / "heatmaps").exists()


def test_missing_model_explains_what_to_run(root, tmp_path):
    with pytest.raises(FileNotFoundError, match="run_vision_pipeline"):
        predict.main([str(root / "test"), "--output", str(tmp_path / "sortie")])
