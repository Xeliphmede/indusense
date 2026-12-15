import matplotlib
import numpy as np
import pytest

pytest.importorskip("albumentations", reason="groupe dl non installé (uv sync --group dl)")

from indusense.vision import augment

matplotlib.use("Agg")


@pytest.fixture
def images() -> np.ndarray:
    """Trois images 32×32 : un disque clair sur fond sombre, comme une pièce centrée."""
    yy, xx = np.mgrid[:32, :32]
    disc = ((yy - 16) ** 2 + (xx - 16) ** 2 < 100)[..., None]
    base = np.where(disc, 0.8, 0.05).astype(np.float32)
    return np.stack([base * f for f in (1.0, 0.9, 0.8)]).repeat(3, axis=-1).astype(np.float32)


def test_augment_keeps_shape_type_and_range(images):
    out = augment.augment(images, augment.make_pipeline(), copies=4)
    assert out.shape == (12, 32, 32, 3) and out.dtype == np.float32
    assert 0.0 <= out.min() and out.max() <= 1.0


def test_augment_changes_images_but_stays_close(images):
    out = augment.augment(images, augment.make_pipeline(), copies=8)
    originals = images.repeat(8, axis=0)
    diff = np.abs(out - originals).mean(axis=(1, 2, 3))
    assert (diff > 0).sum() >= 6  # p < 1 : quelques copies peuvent sortir inchangées
    assert diff.max() < 0.2  # transformations légères : l'image reste reconnaissable


def test_pipeline_is_reproducible(images):
    first = augment.augment(images, augment.make_pipeline(seed=3), copies=2)
    assert np.array_equal(first, augment.augment(images, augment.make_pipeline(seed=3), copies=2))
    assert not np.array_equal(first, augment.augment(images, augment.make_pipeline(seed=4), copies=2))


def test_pipeline_has_no_flip_and_no_colour_shift():
    names = {type(t).__name__ for t in augment.make_pipeline().transforms}
    assert names == {"Affine", "RandomBrightnessContrast"}
    assert not names & {type(t).__name__ for _, t, _ in augment.REJECTED.values()}


def test_rejected_covers_every_metal_nut_defect():
    assert set(augment.REJECTED) == {"bent", "color", "flip", "scratch"}


def test_augmented_figure(images):
    fig = augment.augmented_figure(images[:2], augment.make_pipeline(), copies=3)
    assert len(fig.axes) == 8
    assert [ax.get_title() for ax in fig.axes[:4]] == ["original", "augmentée 1", "augmentée 2", "augmentée 3"]
