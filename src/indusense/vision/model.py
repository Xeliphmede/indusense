"""Auto-encodeur convolutionnel : 3 convolutions (encodeur), 3 déconvolutions (décodeur), sortie sigmoïde.

Chaque convolution réduit la largeur et la hauteur par son pas (`strides`). Le goulot est la sortie de la troisième :
sa taille (`bottleneck`) dit si le modèle est obligé de résumer l'image ou s'il peut la recopier.
"""

from math import prod

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers

from indusense.vision.dataset import IMAGE_SIZE

LATENT = "goulot"  # nom de la couche du goulot


def build_autoencoder(size: int = IMAGE_SIZE, filters: tuple[int, int] = (32, 64), latent_channels: int = 128,
                      strides: tuple[int, int, int] = (2, 2, 2)) -> keras.Model:
    """Auto-encodeur `size`×`size`×3 → goulot → `size`×`size`×3, décodeur en miroir de l'encodeur.

    `filters` : filtres des deux premières convolutions ; `latent_channels` : canaux du goulot ; `strides` : réduction
    de chaque convolution. `size` doit être divisible par le produit des pas."""
    if size % prod(strides):
        raise ValueError(f"taille {size} non divisible par la réduction totale {prod(strides)}")

    def options(stride: int) -> dict:
        # noyau = 2 × pas : les fenêtres se recouvrent régulièrement, sans motif en damier dans la reconstruction
        return {"kernel_size": 2 * stride, "strides": stride, "padding": "same"}

    inputs = keras.Input((size, size, 3), name="image")
    x = layers.Conv2D(filters[0], activation="relu", name="conv_1", **options(strides[0]))(inputs)
    x = layers.Conv2D(filters[1], activation="relu", name="conv_2", **options(strides[1]))(x)
    x = layers.Conv2D(latent_channels, activation="relu", name=LATENT, **options(strides[2]))(x)
    x = layers.Conv2DTranspose(filters[1], activation="relu", name="deconv_1", **options(strides[2]))(x)
    x = layers.Conv2DTranspose(filters[0], activation="relu", name="deconv_2", **options(strides[1]))(x)
    # sigmoïde : sortie dans [0, 1], comme les pixels normalisés
    outputs = layers.Conv2DTranspose(3, activation="sigmoid", name="reconstruction", **options(strides[0]))(x)
    return keras.Model(inputs, outputs, name="auto_encodeur")


def bottleneck(model: keras.Model) -> dict:
    """Forme du goulot, nombre de valeurs en entrée et dans le goulot, ratio de compression (entrée ÷ goulot)."""
    shape = tuple(model.get_layer(LATENT).output.shape[1:])
    n_input, n_latent = prod(model.input_shape[1:]), prod(shape)
    return {"shape": shape, "input_values": n_input, "latent_values": n_latent, "ratio": n_input / n_latent}


def ssim_loss(y_true, y_pred):
    """1 − SSIM moyen : compare luminosité, contraste et structure par petites fenêtres, pas pixel à pixel."""
    return 1.0 - tf.reduce_mean(tf.image.ssim(y_true, y_pred, max_val=1.0))


LOSSES = {"mse": "mse", "ssim": ssim_loss}


def compile_model(model: keras.Model, loss: str = "mse", learning_rate: float = 1e-3) -> keras.Model:
    """Adam et la perte `mse` ou `ssim`."""
    model.compile(optimizer=keras.optimizers.Adam(learning_rate), loss=LOSSES[loss])
    return model
