"""Augmentation Albumentations des pièces saines d'entraînement (jamais de la validation ni du test).

L'auto-encodeur apprend ce qu'est une pièce « normale » : toute transformation élargit cette notion. On ne garde donc
que des variations qu'une pièce saine peut réellement présenter sur la ligne (orientation, position, éclairage), et on
écarte celles qui imitent un défaut de `metal_nut` (voir `REJECTED`).
"""

import albumentations as A
import cv2
import matplotlib.pyplot as plt
import numpy as np

from indusense import config
from indusense.vision.dataset import MVTecData

ROTATION = 15  # degrés : les saines sont déjà posées dans toutes les orientations, une rotation ne fait que les compléter
SHIFT = 0.03  # fraction de l'image : la pièce reste centrée et entière
SCALE = (0.95, 1.05)  # distance caméra à peine variable
LIGHT = 0.1  # luminosité et contraste : ±10 %


def make_pipeline(seed: int | None = None) -> A.Compose:
    """Pipeline retenu : rotation légère, petite translation et échelle, variation d'éclairage ; reproductible."""
    return A.Compose([
        # bords remplis par réflexion : le fond sombre se prolonge, sans coins noirs artificiels
        A.Affine(rotate=(-ROTATION, ROTATION), translate_percent=(-SHIFT, SHIFT), scale=SCALE,
                 border_mode=cv2.BORDER_REFLECT_101, p=0.8),
        A.RandomBrightnessContrast(brightness_limit=LIGHT, contrast_limit=LIGHT, p=0.5),
    ], seed=config.RANDOM_SEED if seed is None else seed)


# Transformations écartées : chacune fabrique une pièce saine qui ressemble à un défaut (ou en efface un).
# type de défaut imité → (nom, transformation, raison)
REJECTED: dict[str, tuple[str, A.BasicTransform, str]] = {
    "flip": ("retournement miroir", A.HorizontalFlip(p=1), "une saine retournée a la forme d'une pièce `flip`"),
    "color": ("teinte, saturation", A.HueSaturationValue(hue_shift_limit=(25, 25), sat_shift_limit=(40, 40),
                                                         val_shift_limit=0, p=1),
              "la couleur devient une variation normale : une tache passerait"),
    "bent": ("déformation élastique", A.ElasticTransform(alpha=900, sigma=14, border_mode=cv2.BORDER_REFLECT_101, p=1),
             "une patte déformée imite une pièce tordue"),
    "scratch": ("flou", A.GaussianBlur(blur_limit=(9, 9), sigma_limit=(3, 3), p=1),
                "le flou apprend au modèle à ignorer les détails fins, donc les rayures"),
}


def augment(images: np.ndarray, pipeline: A.Compose, copies: int = 1) -> np.ndarray:
    """`copies` versions augmentées de chaque image (N, H, W, 3) en float32 dans [0, 1], dans l'ordre des images."""
    out = [pipeline(image=image)["image"] for image in images for _ in range(copies)]
    return np.clip(np.stack(out), 0.0, 1.0).astype(np.float32)


def augmented_figure(images: np.ndarray, pipeline: A.Compose, copies: int = 4) -> plt.Figure:
    """Une ligne par image : l'original puis `copies` versions augmentées."""
    fig, axes = plt.subplots(len(images), copies + 1, figsize=(2.3 * (copies + 1), 2.4 * len(images)), squeeze=False)
    for row, image in zip(axes, images, strict=True):
        versions = augment(image[None], pipeline, copies)
        for ax, version, title in zip(row, [image, *versions], ["original", *[f"augmentée {i + 1}" for i in
                                                                              range(copies)]], strict=True):
            ax.imshow(version)
            ax.set_title(title, fontsize=9, color="#12805c" if title == "original" else "black")
            ax.axis("off")
    fig.suptitle("Pipeline retenu : rotation ±15°, translation ±3 %, échelle ±5 %, éclairage ±10 %")
    fig.tight_layout()
    return fig


def rejected_figure(data: MVTecData, index: int = 0) -> plt.Figure:
    """Pour chaque transformation écartée : une saine, sa version transformée et le vrai défaut qu'elle imite."""
    healthy = data.x_train[index]
    fig, axes = plt.subplots(len(REJECTED), 3, figsize=(7.2, 2.5 * len(REJECTED)), squeeze=False)
    for row, (kind, (name, transform, _)) in zip(axes, REJECTED.items(), strict=True):
        defect = data.x_test[int(np.flatnonzero(data.defect_test == kind)[0])]
        changed = np.clip(A.Compose([transform], seed=config.RANDOM_SEED)(image=healthy)["image"], 0, 1)
        for ax, image, title, color in zip(row, [healthy, changed, defect],
                                           ["saine", f"saine + {name}", f"vrai défaut · {kind}"],
                                           ["#12805c", "#c8641f", "#c0392b"], strict=True):
            ax.imshow(image)
            ax.set_title(title, fontsize=9, color=color)
            ax.axis("off")
    fig.suptitle("Transformations écartées : chacune rapproche une saine d'un défaut")
    fig.tight_layout()
    return fig
