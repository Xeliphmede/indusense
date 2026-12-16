"""Données images MVTec AD : téléchargement, chargement, redimensionnement, normalisation, split, masques.

Structure d'une catégorie (`config.MVTEC_DIR / <catégorie>`) :
`train/good/` (saines), `test/good/` et `test/<défaut>/`, `ground_truth/<défaut>/<image>_mask.png`.
Seules des saines servent à l'entraînement : une fraction est réservée à la validation (calibrage du seuil).
"""

import hashlib
from dataclasses import dataclass, field
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image

from indusense import config

CATEGORY = "metal_nut"
HF_REPO = "MSherbinii/mvtec-ad-metal-nut"  # miroir Hugging Face de la seule catégorie metal_nut
IMAGE_SIZE = 256
VAL_FRACTION = 0.2
GOOD = "good"


def category_dir(category: str = CATEGORY) -> Path:
    return config.MVTEC_DIR / category


def download(force: bool = False) -> Path:
    """Télécharge `metal_nut` depuis le miroir Hugging Face dans `config.MVTEC_DIR` ; rien si elle est déjà là."""
    target = category_dir(CATEGORY)
    if (target / "train" / GOOD).is_dir() and not force:
        return target
    from huggingface_hub import snapshot_download

    snapshot_download(repo_id=HF_REPO, repo_type="dataset", local_dir=config.MVTEC_DIR,
                      allow_patterns=[f"{CATEGORY}/*"])
    return target


def load_image(path: Path, size: int = IMAGE_SIZE) -> np.ndarray:
    """Image RGB redimensionnée en `size`×`size` (bilinéaire, anticrénelé), en float32 dans [0, 1]."""
    with Image.open(path) as image:
        resized = image.convert("RGB").resize((size, size), Image.Resampling.BILINEAR)
    return np.asarray(resized, dtype=np.float32) / 255.0


def load_mask(path: Path, size: int = IMAGE_SIZE) -> np.ndarray:
    """Masque de vérité terrain binaire (0 sain, 1 défaut) en `size`×`size` ; plus proche voisin pour rester binaire."""
    with Image.open(path) as mask:
        resized = mask.convert("L").resize((size, size), Image.Resampling.NEAREST)
    return (np.asarray(resized) > 127).astype(np.float32)


def defect_types(root: Path) -> list[str]:
    """Types de défaut présents dans `test/`, par ordre alphabétique."""
    return sorted(p.name for p in (root / "test").iterdir() if p.is_dir() and p.name != GOOD)


def _images(folder: Path) -> list[Path]:
    return sorted(folder.glob("*.png"))


def mask_path(root: Path, image: Path) -> Path:
    """Masque d'une image de test défectueuse : `ground_truth/<défaut>/<nom>_mask.png`."""
    return root / "ground_truth" / image.parent.name / f"{image.stem}_mask.png"


def check(root: Path) -> list[str]:
    """Contrôles avant entraînement : images présentes, masque pour chaque défaut, aucune image de test déjà vue à
    l'entraînement (contenu identique). Renvoie la liste des problèmes, vide si tout va bien."""
    train, good = _images(root / "train" / GOOD), _images(root / "test" / GOOD)
    kinds = defect_types(root) if (root / "test").is_dir() else []
    defects = [p for kind in kinds for p in _images(root / "test" / kind)]
    problems = [f"aucune image {name}" for name, paths in [("saine d'entraînement", train), ("saine de test", good),
                                                           ("défectueuse de test", defects)] if not paths]
    problems += [f"masque absent : {mask_path(root, p).relative_to(root)}" for p in defects
                 if not mask_path(root, p).is_file()]
    seen = {hashlib.sha256(p.read_bytes()).hexdigest() for p in train}
    problems += [f"image de test déjà dans l'entraînement : {p.relative_to(root)}" for p in good + defects
                 if hashlib.sha256(p.read_bytes()).hexdigest() in seen]
    return problems


def split_train_val(paths: list[Path], val_fraction: float, seed: int) -> tuple[list[Path], list[Path]]:
    """Tirage reproductible d'une fraction des saines pour la validation ; les deux listes restent triées."""
    order = np.random.default_rng(seed).permutation(len(paths))
    n_val = round(len(paths) * val_fraction)
    val = set(order[:n_val].tolist())
    return ([p for i, p in enumerate(paths) if i not in val], [p for i, p in enumerate(paths) if i in val])


@dataclass
class MVTecData:
    """Une catégorie prête pour l'auto-encodeur : tableaux (N, H, W, 3) en float32 dans [0, 1].

    `y_test` vaut 1 pour une pièce défectueuse, `defect_test` donne le type (`good` pour une saine) et `masks_test`
    le masque (N, H, W), tout à zéro pour une saine.
    """
    x_train: np.ndarray
    x_val: np.ndarray
    x_test: np.ndarray
    y_test: np.ndarray
    defect_test: np.ndarray
    masks_test: np.ndarray
    paths: dict[str, list[Path]] = field(repr=False)
    category: str = CATEGORY

    def counts(self) -> pd.DataFrame:
        """Nombre d'images par split et par type."""
        rows = [("train", GOOD, len(self.x_train)), ("validation", GOOD, len(self.x_val))]
        kinds, n = np.unique(self.defect_test, return_counts=True)
        rows += [("test", kind, int(count)) for kind, count in zip(kinds, n, strict=True)]
        return pd.DataFrame(rows, columns=["split", "type", "images"])


def load(category: str = CATEGORY, size: int = IMAGE_SIZE, val_fraction: float = VAL_FRACTION,
         seed: int | None = None) -> MVTecData:
    """Charge, redimensionne et normalise une catégorie ; réserve `val_fraction` des saines d'entraînement."""
    root = category_dir(category)
    train, val = split_train_val(_images(root / "train" / GOOD), val_fraction,
                                 config.RANDOM_SEED if seed is None else seed)
    test = [p for kind in [GOOD, *defect_types(root)] for p in _images(root / "test" / kind)]
    if not train or not test:
        raise FileNotFoundError(f"images introuvables dans {root} : lancer scripts/download_data.py --mvtec")
    defect = np.array([p.parent.name for p in test])
    blank = np.zeros((size, size), dtype=np.float32)

    def stack(paths: list[Path]) -> np.ndarray:
        return np.stack([load_image(p, size) for p in paths]) if paths else np.empty((0, size, size, 3), np.float32)

    return MVTecData(
        x_train=stack(train), x_val=stack(val), x_test=stack(test),
        y_test=(defect != GOOD).astype(int), defect_test=defect,
        masks_test=np.stack([blank if kind == GOOD else load_mask(mask_path(root, p), size)
                             for p, kind in zip(test, defect, strict=True)]),
        paths={"train": train, "validation": val, "test": test}, category=category)


def samples_figure(data: MVTecData, n_good: int = 4) -> plt.Figure:
    """Saines d'entraînement (1re ligne) et un exemple par défaut, contour du masque en rouge (2e ligne)."""
    kinds = sorted(set(data.defect_test) - {GOOD})
    first = [int(np.flatnonzero(data.defect_test == kind)[0]) for kind in kinds]
    cols = max(n_good, len(kinds))
    fig, axes = plt.subplots(2, cols, figsize=(2.6 * cols, 5.8))
    for ax in axes.ravel():
        ax.axis("off")
    for ax, i in zip(axes[0], np.linspace(0, len(data.x_train) - 1, n_good).astype(int), strict=False):
        ax.imshow(data.x_train[i])
        ax.set_title(f"saine · {data.paths['train'][i].stem}", fontsize=9)
    for ax, kind, i in zip(axes[1], kinds, first, strict=False):
        ax.imshow(data.x_test[i])
        ax.contour(data.masks_test[i], levels=[0.5], colors="red", linewidths=1)
        ax.set_title(f"défaut · {kind}", fontsize=9, color="#c0392b")
    size = data.x_train.shape[1]
    fig.suptitle(f"{data.category} : {size}×{size}, normalisées (min {data.x_train.min():.2f}, "
                 f"max {data.x_train.max():.2f}) · rouge = masque de vérité terrain")
    fig.tight_layout()
    return fig
