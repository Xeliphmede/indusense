"""Figures enregistrées avec chaque run (backend matplotlib sans écran)."""

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import shap  # noqa: E402
from sklearn.metrics import ConfusionMatrixDisplay, precision_recall_curve  # noqa: E402

BLUE, ORANGE, RED = "#2e86c1", "#e67e22", "#c0392b"


def _clean(ax: plt.Axes) -> None:
    ax.spines[["top", "right"]].set_visible(False)


def pr_curves(curves: dict[str, tuple[pd.Series, np.ndarray]], threshold: float) -> plt.Figure:
    """Courbe Precision-Recall de chaque split, avec le point du seuil retenu."""
    fig, ax = plt.subplots(figsize=(7, 5))
    for (name, (y, proba)), color in zip(curves.items(), [BLUE, ORANGE]):
        precision, recall, _ = precision_recall_curve(y, proba)
        ax.plot(recall, precision, color=color, label=name)
        alert = proba >= threshold
        ax.scatter([(alert & (y == 1)).sum() / (y == 1).sum()], [(y[alert] == 1).mean()], color=color, zorder=3)
    ax.set_xlabel("Recall")
    ax.set_ylabel("Precision")
    ax.set_title(f"Courbes Precision-Recall (point : seuil {threshold:.3f})")
    ax.legend(frameon=False)
    _clean(ax)
    fig.tight_layout()
    return fig


def confusion(y: pd.Series, proba: np.ndarray, threshold: float, title: str) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(5, 4.5))
    ConfusionMatrixDisplay.from_predictions(y, proba >= threshold, display_labels=["pas de panne", "panne"],
                                            cmap="Blues", colorbar=False, ax=ax)
    ax.set_title(title)
    fig.tight_layout()
    return fig


def beeswarm(explanation: shap.Explanation, max_display: int = 15) -> plt.Figure:
    shap.plots.beeswarm(explanation, max_display=max_display, show=False)
    fig = plt.gcf()
    fig.set_size_inches(9, 7)
    plt.title("Contributions SHAP par heure (log-cote)")
    fig.tight_layout()
    return fig


def family_bars(effect: pd.Series) -> plt.Figure:
    """Effet moyen de chaque famille de features."""
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.barh(effect.index[::-1], effect.to_numpy()[::-1], color=BLUE, height=0.7)
    ax.set_xlabel("moyenne des |contributions| (log-cote)")
    ax.set_title("Effet de chaque famille de features")
    _clean(ax)
    fig.tight_layout()
    return fig
