"""Évaluation : métriques par heure, seuil de décision, et évaluation par panne (règle d'inspection, aire
Recall par panne / budget d'inspections).

Reprend à l'identique les sections 4.2, 5.5, 8.1 et 8.2 de `machine-learning.ipynb`.
"""

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, confusion_matrix, precision_recall_curve, roc_auc_score

from indusense.maintenance.data import failures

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
