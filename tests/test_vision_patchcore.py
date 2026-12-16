import numpy as np
import pytest

pytest.importorskip("tensorflow", reason="groupe dl non installé (uv sync --group dl)")

from tensorflow import keras

from indusense.vision import anomaly, patchcore

SIZE = 32


@pytest.fixture
def extractor() -> keras.Model:
    """Extracteur minimal, sans téléchargement : la couleur moyenne de chaque zone de 4×4 pixels."""
    inputs = keras.Input((SIZE, SIZE, 3))
    return keras.Model(inputs, keras.layers.AveragePooling2D(4)(inputs))


@pytest.fixture
def healthy() -> np.ndarray:
    """Fond sombre à gauche, métal clair à droite, légèrement bruités."""
    images = np.full((6, SIZE, SIZE, 3), 0.1, np.float32)
    images[:, :, SIZE // 2:] = 0.8
    return images + np.random.default_rng(0).uniform(0, 0.02, images.shape).astype(np.float32)


def test_extractor_gives_one_vector_per_zone():
    extractor = patchcore.build_extractor(size=64, weights=None)
    assert extractor.output_shape == (None, 8, 8, 512 + 1024)
    assert not extractor.trainable_weights


def test_coreset_covers_every_group_without_duplicates():
    rng = np.random.default_rng(0)
    groups = np.repeat([[0.0, 0.0], [10.0, 0.0], [0.0, 10.0]], [100, 5, 2], axis=0) + rng.normal(0, 0.1, (107, 2))
    chosen = patchcore.coreset(groups.astype(np.float32), 3, seed=1)
    assert len(set(chosen)) == 3
    assert {0 if i < 100 else 1 if i < 105 else 2 for i in chosen} == {0, 1, 2}  # même les groupes rares


def test_memory_keeps_the_requested_fraction(extractor, healthy):
    detector = patchcore.PatchCore(extractor, memory_fraction=0.1).fit(healthy)
    assert detector.n_patches == 6 * 8 * 8 and detector.memory.shape == (38, 3)


def test_unseen_zone_stands_out_at_the_right_place(extractor, healthy):
    detector = patchcore.PatchCore(extractor, memory_fraction=0.1).fit(healthy[:4])
    defective = healthy[4:].copy()
    defective[1, 8:16, 20:28] = [0.8, 0.1, 0.1]  # tache rouge sur le métal
    maps = detector.error_maps(defective)
    assert maps.shape == (2, SIZE, SIZE) and maps.dtype == np.float32
    scores = anomaly.image_scores(maps)
    assert scores[1] > 5 * scores[0]
    y, x = np.unravel_index(maps[1].argmax(), maps[1].shape)
    assert 8 <= y < 16 and 20 <= x < 28


def test_error_maps_needs_a_memory(extractor, healthy):
    with pytest.raises(ValueError, match="fit"):
        patchcore.PatchCore(extractor).error_maps(healthy)
