"""PatchCore (Roth et al., 2022) : comparer chaque zone d'une pièce à une mémoire de zones saines.

Aucun entraînement : un ResNet50 déjà entraîné sur ImageNet décrit chaque zone par un vecteur. La mémoire garde un
échantillon représentatif des vecteurs des saines ; l'anomalie d'une zone est sa distance au souvenir le plus proche.

Version simplifiée : ResNet50 au lieu de WideResNet50 (absent de Keras), sans repondération du score par le voisinage.
"""

import numpy as np
import tensorflow as tf
from scipy.ndimage import uniform_filter
from tensorflow import keras

from indusense import config
from indusense.vision.anomaly import WINDOW
from indusense.vision.dataset import IMAGE_SIZE

# Couches intermédiaires : assez fines pour situer un défaut, assez abstraites pour reconnaître un motif. Les
# premières ne voient que des bords, les dernières reconnaissent des objets entiers d'ImageNet (chat, voiture…).
LAYERS = ("conv3_block4_out", "conv4_block6_out")
MEMORY_FRACTION = 0.01  # part des zones saines gardées en mémoire (1 % : réglage courant de l'article)
PROJECTION = 128  # dimensions, après projection aléatoire, pour choisir les souvenirs plus vite


def build_extractor(size: int = IMAGE_SIZE, weights: str | None = "imagenet") -> keras.Model:
    """ResNet50 figé : image dans [0, 1] → un vecteur par zone. Télécharge les poids ImageNet au premier appel."""
    inputs = keras.Input((size, size, 3))
    x = keras.applications.resnet50.preprocess_input(inputs * 255.0)
    backbone = keras.applications.ResNet50(include_top=False, weights=weights, input_tensor=x)
    fine, coarse = (backbone.get_layer(name).output for name in LAYERS)
    # moyenne 3×3 : chaque zone tient compte de ses voisines ; la grille grossière est agrandie sur la fine
    fine, coarse = (keras.layers.AveragePooling2D(3, strides=1, padding="same")(f) for f in (fine, coarse))
    coarse = keras.layers.UpSampling2D(fine.shape[1] // coarse.shape[1], interpolation="bilinear")(coarse)
    extractor = keras.Model(inputs, keras.layers.Concatenate()([fine, coarse]), name="extracteur")
    extractor.trainable = False
    return extractor


def coreset(features: np.ndarray, n: int, seed: int | None = None) -> np.ndarray:
    """Indices de `n` vecteurs représentatifs : on ajoute à chaque fois le plus éloigné de ceux déjà choisis."""
    rng = np.random.default_rng(config.RANDOM_SEED if seed is None else seed)
    if features.shape[1] > PROJECTION:
        features = features @ rng.normal(size=(features.shape[1], PROJECTION)).astype(np.float32) / PROJECTION**0.5
    chosen = [int(rng.integers(len(features)))]
    distance = ((features - features[chosen[0]]) ** 2).sum(axis=1)
    while len(chosen) < n:
        chosen.append(int(distance.argmax()))
        np.minimum(distance, ((features - features[chosen[-1]]) ** 2).sum(axis=1), out=distance)
    return np.array(chosen)


class PatchCore:
    """`fit` remplit la mémoire avec des saines ; `error_maps` donne les cartes d'anomalie d'images nouvelles."""

    def __init__(self, extractor: keras.Model, memory_fraction: float = MEMORY_FRACTION, seed: int | None = None):
        self.extractor, self.memory_fraction, self.seed = extractor, memory_fraction, seed
        self.memory: np.ndarray | None = None
        self.n_patches = 0

    def _features(self, images: np.ndarray) -> np.ndarray:
        return self.extractor.predict(images, batch_size=16, verbose=0)

    def fit(self, images: np.ndarray) -> PatchCore:
        features = self._features(images)
        patches = features.reshape(-1, features.shape[-1])
        self.n_patches = len(patches)
        self.memory = patches[coreset(patches, max(1, round(self.n_patches * self.memory_fraction)), self.seed)]
        return self

    def error_maps(self, images: np.ndarray) -> np.ndarray:
        """Cartes (N, H, W) : distance de chaque zone au souvenir le plus proche, agrandies à la taille de l'image et
        lissées comme celles de l'auto-encodeur."""
        if self.memory is None:
            raise ValueError("mémoire vide : appeler fit avec des pièces saines")
        squares = (self.memory**2).sum(axis=1)
        maps = []
        for patches in self._features(images):
            flat = patches.reshape(-1, patches.shape[-1])
            squared = (flat**2).sum(axis=1)[:, None] + squares - 2 * flat @ self.memory.T
            maps.append(np.sqrt(np.maximum(squared.min(axis=1), 0)).reshape(patches.shape[:2]))
        resized = tf.image.resize(np.stack(maps)[..., None], images.shape[1:3], method="bilinear").numpy()[..., 0]
        return np.stack([uniform_filter(m, WINDOW) for m in resized]).astype(np.float32)
