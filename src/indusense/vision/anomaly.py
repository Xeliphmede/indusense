"""Détection : erreur de reconstruction, score par image, seuil, métriques et figures.

Chaîne : image et reconstruction → carte d'erreur (H, W) → un score par image → comparaison au seuil.
Le seuil ne dépend que des saines de validation : ni les défauts ni le test n'interviennent dans son calcul.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.ndimage import uniform_filter
from skimage.metrics import structural_similarity
from sklearn.metrics import ConfusionMatrixDisplay, confusion_matrix, roc_auc_score

from indusense import config
from indusense.vision.dataset import GOOD, MVTecData

GREEN, RED = "#12805c", "#c0392b"  # titres : sain, défaut
BLUE = "#2a78d6"  # histogramme : bleu/rouge, distincts aussi pour un daltonien
WINDOW = 11  # côté, en pixels, de la fenêtre de lissage des cartes d'erreur
PERCENTILE = 99


def error_maps(images: np.ndarray, reconstructions: np.ndarray, kind: str = "ssim") -> np.ndarray:
    """Cartes d'erreur (N, H, W), lissées sur `WINDOW` pixels pour qu'un pixel isolé ne compte pas.

    `squared` : carré de l'écart de couleur ; `ssim` : 1 − similarité de structure (motif et contraste locaux)."""
    if kind == "squared":
        maps = ((images - reconstructions) ** 2).mean(axis=-1)
    elif kind == "ssim":
        maps = np.stack([1 - structural_similarity(a, b, channel_axis=-1, data_range=1.0, full=True,
                                                   gaussian_weights=True, sigma=1.5,
                                                   use_sample_covariance=False)[1].mean(axis=-1)
                         for a, b in zip(images, reconstructions, strict=True)])
    else:
        raise ValueError(f"carte d'erreur inconnue : {kind}")
    return np.stack([uniform_filter(m, WINDOW) for m in maps]).astype(np.float32)


def image_scores(maps: np.ndarray, how: str = "max") -> np.ndarray:
    """Un score par image : `max` (la pire zone, pour les défauts localisés) ou `mean` (toute l'image)."""
    return {"max": np.max, "mean": np.mean}[how](maps, axis=(1, 2))


def calibrate_threshold(validation_scores: np.ndarray, percentile: float = PERCENTILE) -> float:
    """Seuil : centile des scores des saines de validation."""
    return float(np.percentile(validation_scores, percentile))


def detection_metrics(y_true: np.ndarray, scores: np.ndarray, threshold: float) -> dict:
    """AUROC (sans seuil), puis précision, rappel, taux de fausses alertes et matrice de confusion au seuil."""
    tn, fp, fn, tp = confusion_matrix(y_true, scores > threshold, labels=[0, 1]).ravel()
    return {"auroc": float(roc_auc_score(y_true, scores)), "precision": float(tp / (tp + fp)) if tp + fp else 0.0,
            "recall": float(tp / (tp + fn)), "false_alarm_rate": float(fp / (fp + tn)),
            "tp": int(tp), "fp": int(fp), "fn": int(fn), "tn": int(tn)}


def auroc_interval(y_true: np.ndarray, scores: np.ndarray, n: int = 2000, seed: int | None = None) -> tuple:
    """Intervalle à 95 % de l'AUROC par bootstrap (tirage avec remise des saines et des défectueuses)."""
    rng = np.random.default_rng(config.RANDOM_SEED if seed is None else seed)
    groups = [np.flatnonzero(y_true == label) for label in (0, 1)]
    draws = [np.concatenate([rng.choice(g, len(g)) for g in groups]) for _ in range(n)]
    low, high = np.percentile([roc_auc_score(y_true[i], scores[i]) for i in draws], [2.5, 97.5])
    return float(low), float(high)


def by_defect(data: MVTecData, scores: np.ndarray, threshold: float) -> pd.DataFrame:
    """Par type de défaut : images, détectées au seuil, rappel et AUROC contre les saines de test."""
    good = data.defect_test == GOOD
    rows = []
    for kind in sorted(set(data.defect_test) - {GOOD}):
        mask = data.defect_test == kind
        found = int((scores[mask] > threshold).sum())
        rows.append({"défaut": kind, "images": int(mask.sum()), "détectées": found, "rappel": found / mask.sum(),
                     "AUROC": roc_auc_score(data.y_test[good | mask], scores[good | mask])})
    return pd.DataFrame(rows).set_index("défaut")


def pixel_auroc(maps: np.ndarray, masks: np.ndarray) -> float:
    """AUROC niveau pixel : les pixels du masque ont-ils une erreur plus forte que les autres ?"""
    return float(roc_auc_score(masks.ravel() > 0.5, maps.ravel()))


def threshold_table(validation_scores: np.ndarray, y_true: np.ndarray, scores: np.ndarray,
                    percentiles: tuple = (50, 75, 90, 95, 99, 100)) -> pd.DataFrame:
    """Rappel et fausses alertes sur le test pour plusieurs centiles de calibrage."""
    rows = []
    for p in percentiles:
        threshold = calibrate_threshold(validation_scores, p)
        m = detection_metrics(y_true, scores, threshold)
        rows.append({"centile": p, "seuil": threshold, "défauts trouvés": m["tp"], "défauts manqués": m["fn"],
                     "fausses alertes": m["fp"], "rappel": m["recall"], "taux de fausses alertes": m["false_alarm_rate"]})
    return pd.DataFrame(rows).set_index("centile")


# --- Figures -----------------------------------------------------------------------------------------------------

def _title_color(kind: str) -> str:
    return GREEN if kind == GOOD else RED


def reconstruction_figure(data: MVTecData, reconstructions: dict[str, np.ndarray], indices: list[int]) -> plt.Figure:
    """Une colonne par image de test ; première ligne : l'original, puis une ligne par modèle."""
    fig, axes = plt.subplots(len(reconstructions) + 1, len(indices), squeeze=False,
                             figsize=(2.2 * len(indices), 2.3 * (len(reconstructions) + 1)))
    for row, (name, images) in zip(axes, [("original", data.x_test), *reconstructions.items()], strict=True):
        for ax, i in zip(row, indices, strict=True):
            ax.imshow(images[i])
            ax.set(xticks=[], yticks=[])
        row[0].set_ylabel(name, fontsize=9)
    for ax, i in zip(axes[0], indices, strict=True):
        ax.set_title(data.defect_test[i], fontsize=9, color=_title_color(data.defect_test[i]))
    fig.tight_layout()
    return fig


def histogram_figure(y_true: np.ndarray, scores: dict[str, np.ndarray], thresholds: dict[str, float]) -> plt.Figure:
    """Scores des saines et des défectueuses de test, en part de chaque groupe, et le seuil ; un panneau par modèle."""
    fig, axes = plt.subplots(1, len(scores), figsize=(4.8 * len(scores), 3.6), squeeze=False)
    for ax, (name, values) in zip(axes[0], scores.items(), strict=True):
        bins = np.histogram_bin_edges(values, 24)
        for label, text, color in ((0, "saines", BLUE), (1, "défectueuses", RED)):
            group = values[y_true == label]
            ax.hist(group, bins, weights=np.full(len(group), 100 / len(group)), color=color, alpha=0.55,
                    label=f"{text} ({len(group)})")
        ax.axvline(thresholds[name], color="black", lw=1.5, ls="--", label=f"seuil {thresholds[name]:.3g}")
        ax.set(title=name, xlabel="score d'anomalie", ylabel="% du groupe")
        ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    return fig


def confusion_figure(y_true: np.ndarray, scores: np.ndarray, threshold: float) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(4, 3.6))
    ConfusionMatrixDisplay.from_predictions(y_true, scores > threshold, labels=[0, 1], cmap="Blues", colorbar=False,
                                            display_labels=["saine", "défaut"], ax=ax)
    ax.set(xlabel="décision du modèle", ylabel="réalité")
    fig.tight_layout()
    return fig


def heatmap_figure(data: MVTecData, reconstructions: np.ndarray, maps: np.ndarray, scores: np.ndarray,
                   threshold: float, indices: list[int]) -> plt.Figure:
    """Une ligne par image de test : original | reconstruction | heatmap | masque ; même échelle de couleur partout."""
    fig, axes = plt.subplots(len(indices), 4, figsize=(9.2, 2.35 * len(indices)), squeeze=False)
    low, high = np.percentile(maps, [1, 99.9])
    for row, i in zip(axes, indices, strict=True):
        row[0].imshow(data.x_test[i])
        row[1].imshow(reconstructions[i])
        row[2].imshow(maps[i], cmap="magma", vmin=low, vmax=high)
        row[3].imshow(data.masks_test[i], cmap="gray", vmin=0, vmax=1)
        decision = "alerte" if scores[i] > threshold else "pas d'alerte"
        row[0].set_ylabel(data.defect_test[i], fontsize=10, color=_title_color(data.defect_test[i]))
        row[2].set_xlabel(f"score {scores[i]:.3g} : {decision}", fontsize=8)
        for ax in row:
            ax.set(xticks=[], yticks=[])
    for ax, title in zip(axes[0], ["original", "reconstruction", "heatmap (clair = erreur)", "masque ground-truth"],
                         strict=True):
        ax.set_title(title, fontsize=9)
    fig.tight_layout()
    return fig


def comparison_figure(data: MVTecData, maps: dict[str, np.ndarray], scores: dict[str, np.ndarray],
                      thresholds: dict[str, float], indices: list[int]) -> plt.Figure:
    """Une ligne par image de test : original | heatmap de chaque méthode | masque. Chaque méthode a sa propre échelle
    de couleur (leurs unités diffèrent), la même pour toutes ses images."""
    fig, axes = plt.subplots(len(indices), len(maps) + 2, squeeze=False,
                             figsize=(2.3 * (len(maps) + 2), 2.35 * len(indices)))
    limits = {name: np.percentile(m, [1, 99.9]) for name, m in maps.items()}
    for row, i in zip(axes, indices, strict=True):
        row[0].imshow(data.x_test[i])
        row[0].set_ylabel(data.defect_test[i], fontsize=10, color=_title_color(data.defect_test[i]))
        for ax, (name, m) in zip(row[1:-1], maps.items(), strict=True):
            ax.imshow(m[i], cmap="magma", vmin=limits[name][0], vmax=limits[name][1])
            decision = "alerte" if scores[name][i] > thresholds[name] else "pas d'alerte"
            ax.set_xlabel(f"{scores[name][i]:.3g} (seuil {thresholds[name]:.3g}) : {decision}", fontsize=8)
        row[-1].imshow(data.masks_test[i], cmap="gray", vmin=0, vmax=1)
        for ax in row:
            ax.set(xticks=[], yticks=[])
    for ax, title in zip(axes[0], ["original", *maps, "masque ground-truth"], strict=True):
        ax.set_title(title, fontsize=9)
    fig.tight_layout()
    return fig


def alert_figure(image: np.ndarray, error_map: np.ndarray, score: float, threshold: float) -> plt.Figure:
    """Une photo en alerte et sa heatmap, la zone la plus suspecte entourée sur la photo."""
    fig, axes = plt.subplots(1, 2, figsize=(7, 3.7))
    y, x = np.unravel_index(error_map.argmax(), error_map.shape)
    axes[0].imshow(image)
    axes[0].add_patch(plt.Circle((x, y), image.shape[0] * 0.08, fill=False, color="#ff5a36", lw=2))
    axes[1].imshow(error_map, cmap="magma")
    for ax, title in zip(axes, ["photo, zone la plus suspecte", "heatmap (clair = suspect)"], strict=True):
        ax.set_title(title, fontsize=9)
        ax.axis("off")
    fig.suptitle(f"score {score:.3g}, seuil {threshold:.3g}", fontsize=10)
    fig.tight_layout()
    return fig
