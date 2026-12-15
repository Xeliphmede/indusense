from pathlib import Path

import matplotlib
import numpy as np
import pytest
from PIL import Image

from indusense import config
from indusense.vision import dataset

matplotlib.use("Agg")

N_TRAIN, DEFECTS = 10, {"bent": 2, "scratch": 3}


def _png(path: Path, array: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(array).save(path)


@pytest.fixture
def mvtec(tmp_path, monkeypatch) -> Path:
    """Fausse catégorie MVTec 40×40 : 10 saines d'entraînement, 2 saines de test, des défauts et leurs masques."""
    monkeypatch.setattr(config, "MVTEC_DIR", tmp_path)
    root = tmp_path / dataset.CATEGORY
    rng = np.random.default_rng(0)

    def image() -> np.ndarray:
        array = rng.integers(0, 256, (40, 40, 3), dtype=np.uint8)
        array[:20, :20] = 255  # zone blanche : doit valoir 1 après normalisation
        return array

    for i in range(N_TRAIN):
        _png(root / "train" / "good" / f"{i:03d}.png", image())
    for i in range(2):
        _png(root / "test" / "good" / f"{i:03d}.png", image())
    for kind, n in DEFECTS.items():
        for i in range(n):
            _png(root / "test" / kind / f"{i:03d}.png", image())
            mask = np.zeros((40, 40), dtype=np.uint8)
            mask[10:20, 10:30] = 255
            _png(root / "ground_truth" / kind / f"{i:03d}_mask.png", mask)
    return root


def test_load_resizes_and_normalises(mvtec):
    data = dataset.load(size=16)
    for x in (data.x_train, data.x_val, data.x_test):
        assert x.dtype == np.float32 and x.shape[1:] == (16, 16, 3)
        assert 0.0 <= x.min() and x.max() <= 1.0
    assert data.x_train.max() == 1.0  # divisé par 255 : le blanc vaut 1


def test_validation_is_a_reproducible_fraction_of_the_healthy_train_images(mvtec):
    data = dataset.load(size=8, val_fraction=0.3)
    assert (len(data.x_train), len(data.x_val)) == (7, 3)
    assert not set(data.paths["train"]) & set(data.paths["validation"])
    assert dataset.load(size=8, val_fraction=0.3).paths == data.paths
    assert dataset.load(size=8, val_fraction=0.3, seed=1).paths["validation"] != data.paths["validation"]


def test_test_labels_and_masks(mvtec):
    data = dataset.load(size=20)
    assert list(data.defect_test) == ["good"] * 2 + ["bent"] * 2 + ["scratch"] * 3
    assert list(data.y_test) == [0, 0, 1, 1, 1, 1, 1]
    assert data.masks_test.shape == (7, 20, 20)
    assert set(np.unique(data.masks_test)) <= {0.0, 1.0}
    assert data.masks_test[data.y_test == 0].sum() == 0
    assert np.allclose(data.masks_test[data.y_test == 1].mean(axis=(1, 2)), 0.125, atol=0.03)


def test_counts(mvtec):
    counts = dataset.load(size=8).counts().set_index(["split", "type"])["images"]
    assert counts.to_dict() == {("train", "good"): 8, ("validation", "good"): 2, ("test", "bent"): 2,
                                ("test", "good"): 2, ("test", "scratch"): 3}


def test_load_without_images_explains_how_to_download(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "MVTEC_DIR", tmp_path)
    (tmp_path / dataset.CATEGORY / "test").mkdir(parents=True)
    with pytest.raises(FileNotFoundError, match="download_data.py --mvtec"):
        dataset.load()


def test_download_skips_when_present(mvtec, monkeypatch):
    import huggingface_hub

    def fail(*args, **kwargs):
        raise AssertionError("aucun téléchargement attendu")

    monkeypatch.setattr(huggingface_hub, "snapshot_download", fail)
    assert dataset.download() == mvtec


def test_download_fetches_only_the_category(tmp_path, monkeypatch):
    import huggingface_hub

    monkeypatch.setattr(config, "MVTEC_DIR", tmp_path)
    calls = []
    monkeypatch.setattr(huggingface_hub, "snapshot_download", lambda **kwargs: calls.append(kwargs))
    dataset.download()
    assert calls == [{"repo_id": dataset.HF_REPO, "repo_type": "dataset", "local_dir": tmp_path,
                      "allow_patterns": ["metal_nut/*"]}]


def test_samples_figure(mvtec):
    fig = dataset.samples_figure(dataset.load(size=16))
    titles = [ax.get_title() for ax in fig.axes if ax.get_title()]
    assert sum(t.startswith("saine") for t in titles) == 4
    assert [t for t in titles if t.startswith("défaut")] == ["défaut · bent", "défaut · scratch"]
