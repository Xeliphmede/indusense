import matplotlib
import numpy as np
import pytest

pytest.importorskip("tensorflow", reason="groupe dl non installé (uv sync --group dl)")
pytest.importorskip("albumentations", reason="groupe dl non installé (uv sync --group dl)")

from indusense import config
from indusense.vision import anomaly, train
from indusense.vision.dataset import MVTecData
from indusense.vision.model import LOSSES, bottleneck, build_autoencoder, ssim_loss

matplotlib.use("Agg")

SIZE = 32


@pytest.fixture
def data() -> MVTecData:
    """Disques clairs sur fond sombre ; les défectueuses portent un carré noir, repris par leur masque."""
    yy, xx = np.mgrid[:SIZE, :SIZE]
    disc = np.where((yy - 16) ** 2 + (xx - 16) ** 2 < 120, 0.8, 0.1)[..., None].repeat(3, axis=-1)
    images = np.stack([disc * f for f in np.linspace(0.8, 1.0, 20)]).astype(np.float32)
    test, masks = images[12:].copy(), np.zeros((8, SIZE, SIZE), np.float32)
    masks[4:, 12:20, 12:20] = 1
    test[masks == 1] = 0.0
    defect = np.array(["good"] * 4 + ["bent"] * 2 + ["scratch"] * 2)
    return MVTecData(x_train=images[:8], x_val=images[8:12], x_test=test, y_test=(defect != "good").astype(int),
                     defect_test=defect, masks_test=masks, paths={})


# --- Modèle ------------------------------------------------------------------------------------------------------

def test_three_convolutions_three_deconvolutions_and_sigmoid():
    model = build_autoencoder(size=64)
    kinds = [type(layer).__name__ for layer in model.layers[1:]]
    assert kinds == ["Conv2D"] * 3 + ["Conv2DTranspose"] * 3
    assert model.output_shape == model.input_shape == (None, 64, 64, 3)
    assert model.layers[-1].activation.__name__ == "sigmoid"


def test_bottleneck_ratio():
    wide = bottleneck(build_autoencoder(size=256))
    assert wide == {"shape": (32, 32, 128), "input_values": 196608, "latent_values": 131072, "ratio": 1.5}
    tight = bottleneck(build_autoencoder(size=256, latent_channels=8, strides=(4, 4, 4)))
    assert tight["shape"] == (4, 4, 8) and tight["ratio"] == 1536


def test_size_must_match_the_strides():
    with pytest.raises(ValueError, match="divisible"):
        build_autoencoder(size=100)


def test_ssim_loss_is_zero_for_a_perfect_copy(data):
    assert float(ssim_loss(data.x_train, data.x_train)) == pytest.approx(0, abs=1e-5)
    assert float(ssim_loss(data.x_train, 1 - data.x_train)) > 0.5


# --- Entraînement ------------------------------------------------------------------------------------------------

def test_batches_have_the_input_as_target_and_change_every_epoch(data):
    batches = train.AugmentedImages(data.x_train, batch_size=5, seed=0)
    assert len(batches) == 2 and [len(batches[i][0]) for i in range(2)] == [5, 3]
    first, target = batches[0]
    assert first is target
    assert not np.array_equal(first, batches[0][0])


@pytest.mark.parametrize("loss", LOSSES)
def test_fit_learns_and_the_saved_model_reconstructs_the_same(data, tmp_path, loss):
    model = build_autoencoder(size=SIZE, filters=(4, 8), latent_channels=4)
    history = train.fit(model, data, loss=loss, epochs=4)
    assert history["val_loss"][-1] < history["val_loss"][0]
    train.save_model(model, {"threshold": 0.5}, tmp_path / "ae")
    loaded, metadata = train.load_model(tmp_path / "ae")
    assert metadata == {"threshold": 0.5}
    assert np.allclose(train.reconstruct(model, data.x_val), train.reconstruct(loaded, data.x_val), atol=1e-5)


def test_log_run(tmp_path, monkeypatch):
    import mlflow

    monkeypatch.setattr(config, "MLFLOW_ARTIFACTS", tmp_path / "mlruns")
    uri = f"sqlite:///{tmp_path / 'mlflow.db'}"
    previous = mlflow.get_tracking_uri()
    try:
        run_id = train.log_run("essai", {"loss_name": "mse"}, {"test_auroc": 0.7}, build_autoencoder(size=SIZE),
                               {"loss": [0.2, 0.1], "val_loss": [0.3, 0.2]}, tracking_uri=uri)
        run = mlflow.get_run(run_id)
        assert run.data.params["compression_ratio"] == "1.5" and run.data.metrics["test_auroc"] == 0.7
        assert [m.value for m in mlflow.MlflowClient().get_metric_history(run_id, "val_loss")] == [0.3, 0.2]
    finally:
        mlflow.set_tracking_uri(previous)


# --- Détection ---------------------------------------------------------------------------------------------------

@pytest.fixture
def maps(data) -> np.ndarray:
    """Reconstruction idéale : la pièce sans son défaut."""
    healed = data.x_test.copy()
    healed[data.masks_test == 1] = 0.7
    return anomaly.error_maps(data.x_test, healed, "squared")


@pytest.mark.parametrize("kind", ["squared", "ssim"])
def test_error_is_null_on_a_perfect_copy_and_located_on_the_defect(data, kind):
    assert np.allclose(anomaly.error_maps(data.x_test, data.x_test, kind), 0, atol=1e-6)
    healed = data.x_test.copy()
    healed[data.masks_test == 1] = 0.7
    maps = anomaly.error_maps(data.x_test, healed, kind)
    assert maps.shape == data.masks_test.shape
    assert maps[4:, 14:18, 14:18].min() > maps[4:, :4, :4].max()


def test_unknown_error_map(data):
    with pytest.raises(ValueError, match="inconnue"):
        anomaly.error_maps(data.x_test, data.x_test, "autre")


def test_scores_and_metrics_on_an_ideal_reconstruction(data, maps):
    scores = anomaly.image_scores(maps)
    assert np.array_equal(scores, maps.max(axis=(1, 2)))
    metrics = anomaly.detection_metrics(data.y_test, scores, threshold=scores[:4].max())
    assert metrics == {"auroc": 1.0, "precision": 1.0, "recall": 1.0, "false_alarm_rate": 0.0,
                       "tp": 4, "fp": 0, "fn": 0, "tn": 4}
    assert anomaly.pixel_auroc(maps, data.masks_test) > 0.95
    table = anomaly.by_defect(data, scores, scores[:4].max())
    assert list(table.index) == ["bent", "scratch"] and (table["AUROC"] == 1).all() and (table["rappel"] == 1).all()


def test_threshold_comes_from_the_validation_percentile():
    assert anomaly.calibrate_threshold(np.arange(101), 99) == 99
    table = anomaly.threshold_table(np.arange(101), np.array([0, 0, 1, 1]), np.array([10, 60, 70, 200]), (50, 100))
    assert table["défauts trouvés"].tolist() == [2, 1] and table["fausses alertes"].tolist() == [1, 0]


def test_auroc_interval_contains_the_estimate():
    rng = np.random.default_rng(0)
    y = np.repeat([0, 1], 40)
    scores = rng.normal(y, 1.0)
    low, high = anomaly.auroc_interval(y, scores, n=200)
    assert low < anomaly.detection_metrics(y, scores, 0.5)["auroc"] < high


def test_figures(data, maps):
    scores = anomaly.image_scores(maps)
    assert len(anomaly.heatmap_figure(data, data.x_test, maps, scores, 0.1, [0, 4]).axes) == 8
    assert len(anomaly.reconstruction_figure(data, {"modèle": data.x_test}, [0, 4, 6]).axes) == 6
    assert len(anomaly.histogram_figure(data.y_test, {"a": scores, "b": scores}, {"a": 0.1, "b": 0.1}).axes) == 2
    two = {"a": maps, "b": maps}
    assert len(anomaly.comparison_figure(data, two, dict.fromkeys(two, scores), dict.fromkeys(two, 0.1), [0, 4]).axes) == 8
    assert anomaly.confusion_figure(data.y_test, scores, 0.1).axes
    assert len(train.history_figure({"a": {"loss": [2, 1], "val_loss": [2, 1]}}).axes) == 1
