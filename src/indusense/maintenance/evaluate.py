"""Évaluation : métriques par heure, seuil de décision, critère métier (Recall par panne avec au moins 12 h
d'avance, aire Recall par panne / budget d'inspections), comparaison des modèles et tableau d'arbitrage.

Reprend les sections 4.2, 5.5, 8.1 et 8.2 de `machine-learning.ipynb`.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import (ConfusionMatrixDisplay, average_precision_score, confusion_matrix,
                             precision_recall_curve, roc_auc_score)

from indusense.maintenance.data import Dataset, failures
from indusense.maintenance.model import INTERPRETABILITY, LABELS

BLUE, ORANGE, GREEN, RED = "#2e86c1", "#e67e22", "#27ae60", "#c0392b"

LEAD_MIN, LEAD_MAX = 13, 36  # incident entre t+13 h et t+36 h : au moins 12 h d'avance (cible 7.1, règle d'inspection 8.1)
COOLDOWN = 24  # heures pendant lesquelles une machine inspectée ne déclenche plus d'inspection
WEEK = 168
BUDGETS = np.linspace(0, 7, 141)  # inspections par machine et par semaine
SWEEP = np.linspace(0.002, 0.8, 120)  # part des heures en alerte, pour balayer le seuil


def best_f_beta_threshold(y_true: pd.Series, proba: np.ndarray, beta: float = 2) -> dict:
    """Seuil qui maximise le F-beta (β = 2 : le Recall compte deux fois plus que la Precision), avec la Precision
    et le Recall associés."""
    precision, recall, thresholds = precision_recall_curve(y_true, proba)
    precision, recall = precision[:-1], recall[:-1]  # le dernier point n'a pas de seuil
    f_beta = (1 + beta**2) * precision * recall / np.maximum(beta**2 * precision + recall, 1e-12)
    i = f_beta.argmax()
    return {"threshold": float(thresholds[i]), "precision": float(precision[i]), "recall": float(recall[i]),
            "f_beta": float(f_beta[i])}


def hour_metrics(y_true: pd.Series, proba: np.ndarray, threshold: float, beta: float = 2) -> dict:
    """Métriques par heure : PR-AUC et ROC-AUC (indépendantes du seuil), puis Precision, Recall, F-beta et
    matrice de confusion au seuil."""
    tn, fp, fn, tp = confusion_matrix(y_true, proba >= threshold, labels=[0, 1]).ravel()
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f_beta = (1 + beta**2) * precision * recall / max(beta**2 * precision + recall, 1e-12)
    return {"pr_auc": float(average_precision_score(y_true, proba)), "roc_auc": float(roc_auc_score(y_true, proba)),
            "precision": float(precision), "recall": float(recall), "f_beta": float(f_beta),
            "tp": int(tp), "fp": int(fp), "fn": int(fn), "tn": int(tn)}


def evaluate_inspections(df: pd.DataFrame, mask: pd.Series, proba: np.ndarray, threshold: float,
                         lead_min: int = LEAD_MIN, lead_max: int = LEAD_MAX) -> dict:
    """Applique la règle d'inspection : Recall par panne, inspections par machine et par semaine,
    et pour chaque panne si elle a été anticipée, c'est-à-dire inspectée entre `lead_max` et `lead_min` heures
    avant (par défaut entre 36 h et 13 h : au moins 12 h d'avance)."""
    machine = df.loc[mask, "machine_id_std"].to_numpy()
    fail = failures(df)[mask].to_numpy()
    alert = proba >= threshold
    starts = np.r_[0, np.flatnonzero(machine[1:] != machine[:-1]) + 1]
    ends = np.r_[starts[1:], len(machine)]
    n_inspections, anticipated = 0, []
    for a, b in zip(starts, ends):  # lignes contiguës d'une même machine, triées par temps
        inspected = np.zeros(b - a, bool)
        last = -COOLDOWN
        for i in np.flatnonzero(alert[a:b]):
            if i - last >= COOLDOWN:
                inspected[i], last = True, i
        n_inspections += inspected.sum()
        for f in np.flatnonzero(fail[a:b]):
            if f >= lead_max:  # fenêtre d'anticipation entièrement dans la période
                anticipated.append(inspected[f - lead_max:f - lead_min + 1].any())
    anticipated = np.array(anticipated)
    return {"Recall par panne": anticipated.mean(),
            "inspections / machine / semaine": n_inspections / (len(machine) / WEEK),
            "par panne": anticipated}


def inspection_area(df: pd.DataFrame, mask: pd.Series, proba: np.ndarray,
                    lead_min: int = LEAD_MIN, lead_max: int = LEAD_MAX) -> float:
    """Aire sous la courbe Recall par panne / inspections par semaine, entre 0 et 7 inspections
    (calendrier : 0,5 ; parfait : 1)."""
    rows = sorted((evaluate_inspections(df, mask, proba, np.quantile(proba, 1 - q), lead_min, lead_max)
                   for q in SWEEP),
                  key=lambda r: r["inspections / machine / semaine"])
    budget = [r["inspections / machine / semaine"] for r in rows]
    recall = [r["Recall par panne"] for r in rows]
    return np.interp(BUDGETS, np.r_[0, budget], np.r_[0, recall]).mean()


def failure_metrics(data: Dataset, split: str, proba: np.ndarray, threshold: float) -> dict:
    """Critère métier sur un split : aire Recall par panne / inspections (calendrier : 0,5), puis au seuil, Recall
    par panne avec au moins 12 h d'avance, pannes ratées, inspections par semaine, et Recall d'un calendrier au même
    budget. Pour information, le Recall par panne avec une inspection dans les `horizon` heures qui précèdent."""
    mask = data.masks[split]
    lead = evaluate_inspections(data.df, mask, proba, threshold)
    budget = lead["inspections / machine / semaine"]
    within = evaluate_inspections(data.df, mask, proba, threshold, lead_min=1, lead_max=data.horizon)
    return {"area_recall_per_failure": inspection_area(data.df, mask, proba),
            "recall_per_failure": lead["Recall par panne"],
            "failures": len(lead["par panne"]),
            "missed_failures": int((~lead["par panne"]).sum()),
            "inspections_per_machine_week": budget,
            "calendar_recall_same_budget": min(1.0, budget / 7),
            "recall_per_failure_within_horizon": within["Recall par panne"]}


def alert_precision(types: pd.Series, y: pd.Series) -> pd.DataFrame:
    """Par type d'alerte (rechute, capteur, contexte) : nombre d'alertes, part, et Precision (part suivie d'une panne
    dans l'horizon), à comparer au taux de positifs du split."""
    table = pd.DataFrame({"type": types, "panne": y.loc[types.index]}).groupby("type")["panne"].agg(["size", "mean"])
    table = table.rename(columns={"size": "alertes", "mean": "precision"}).sort_values("precision", ascending=False)
    table.insert(1, "part", table["alertes"] / table["alertes"].sum())
    return table


def model_scores(model, data: Dataset, split: str = "validation") -> dict:
    """PR-AUC et ROC-AUC d'un modèle sur un split, et aire Recall par panne (critère métier)."""
    proba = model.predict_proba(data.X(split))[:, 1]
    return {"pr_auc": float(average_precision_score(data.y(split), proba)),
            "roc_auc": float(roc_auc_score(data.y(split), proba)),
            "area_recall_per_failure": inspection_area(data.df, data.masks[split], proba)}


def compare_models(models: dict, data: Dataset, split: str = "validation") -> pd.DataFrame:
    """Une ligne par modèle : PR-AUC, ROC-AUC et aire Recall par panne sur `split`."""
    return pd.DataFrame({name: model_scores(model, data, split) for name, model in models.items()}).T


def cost_per_point(co2_g: float, pr_auc: float, baseline_pr_auc: float) -> float:
    """gCO₂eq dépensés par point de PR-AUC gagné (0,01) sur la baseline ; infini s'il n'y a pas de gain."""
    gain = (pr_auc - baseline_pr_auc) * 100
    return co2_g / gain if gain > 0 else float("inf")


def arbitrage_table(scores: pd.DataFrame, co2_g: pd.Series, retained: str) -> pd.DataFrame:
    """Tableau d'arbitrage : une ligne par modèle (`scores` indexé par `<modèle>` ou `<modèle> | <réglages>`),
    PR-AUC et aire de validation, gCO₂eq de son entraînement (optimisation comprise), interprétabilité, décision."""
    kinds = [name.split(" | ")[0] for name in scores.index]
    return pd.DataFrame({
        "modèle": [LABELS[k] + (f" ({name.split(' | ')[1]})" if " | " in name else "") for k, name in
                   zip(kinds, scores.index)],
        "PR-AUC validation": scores["pr_auc"].round(3).to_numpy(),
        "aire Recall par panne validation": scores["area_recall_per_failure"].round(3).to_numpy(),
        "gCO₂eq": co2_g.reindex(scores.index).round(4).to_numpy(),
        "interprétabilité": [INTERPRETABILITY[k] for k in kinds],
        "décision": ["retenu" if name == retained else "écarté" for name in scores.index],
    })


# --- Figures ----------------------------------------------------------------------------------------------------

def _clean(ax: plt.Axes) -> None:
    ax.spines[["top", "right"]].set_visible(False)


def pr_curves_figure(curves: dict[str, tuple[pd.Series, np.ndarray]], threshold: float) -> plt.Figure:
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


def confusion_figure(y: pd.Series, proba: np.ndarray, threshold: float, title: str) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(5, 4.5))
    ConfusionMatrixDisplay.from_predictions(y, proba >= threshold, display_labels=["pas de panne", "panne"],
                                            cmap="Blues", colorbar=False, ax=ax)
    ax.set_title(title)
    fig.tight_layout()
    return fig


def perf_vs_co2_figure(points: pd.DataFrame) -> plt.Figure:
    """Performance contre CO₂ : `points` indexé par stratégie, colonnes `co2_g` et `pr_auc`."""
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.scatter(points["co2_g"], points["pr_auc"], s=70, color=BLUE, zorder=3)
    for name, row in points.iterrows():
        ax.annotate(name, (row["co2_g"], row["pr_auc"]), xytext=(6, 4), textcoords="offset points")
    ax.set_xscale("log")
    ax.margins(x=0.25, y=0.15)
    ax.set_xlabel("gCO₂eq (échelle log)")
    ax.set_ylabel("PR-AUC")
    ax.set_title("Performance contre émissions")
    ax.grid(color="#e5e5e5")
    ax.set_axisbelow(True)
    _clean(ax)
    fig.tight_layout()
    return fig
