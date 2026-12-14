"""Évaluation par panne : règle d'inspection et aire Recall par panne / budget d'inspections.

Reprend à l'identique les sections 8.1 et 8.2 de `machine-learning.ipynb`.
"""

import numpy as np
import pandas as pd

from indusense.ml.data import failures

LEAD_MIN, LEAD_MAX = 13, 36  # incident entre t+13 h et t+36 h : au moins 12 h d'avance (cible 7.1, règle d'inspection 8.1)
COOLDOWN = 24  # heures pendant lesquelles une machine inspectée ne déclenche plus d'inspection
WEEK = 168
BUDGETS = np.linspace(0, 7, 141)  # inspections par machine et par semaine
SWEEP = np.linspace(0.002, 0.8, 120)  # part des heures en alerte, pour balayer le seuil


def evaluate_inspections(df: pd.DataFrame, mask: pd.Series, proba: np.ndarray, threshold: float) -> dict:
    """Applique la règle d'inspection : Recall par panne, inspections par machine et par semaine,
    et pour chaque panne si elle a été anticipée d'au moins 12 h."""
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
            if f >= LEAD_MAX:  # fenêtre d'anticipation entièrement dans la période
                anticipated.append(inspected[f - LEAD_MAX:f - LEAD_MIN + 1].any())
    anticipated = np.array(anticipated)
    return {"Recall par panne": anticipated.mean(),
            "inspections / machine / semaine": n_inspections / (len(machine) / WEEK),
            "par panne": anticipated}


def inspection_area(df: pd.DataFrame, mask: pd.Series, proba: np.ndarray) -> float:
    """Aire sous la courbe Recall par panne / inspections par semaine, entre 0 et 7 inspections
    (calendrier : 0,5 ; parfait : 1)."""
    rows = sorted((evaluate_inspections(df, mask, proba, np.quantile(proba, 1 - q)) for q in SWEEP),
                  key=lambda r: r["inspections / machine / semaine"])
    budget = [r["inspections / machine / semaine"] for r in rows]
    recall = [r["Recall par panne"] for r in rows]
    return np.interp(BUDGETS, np.r_[0, budget], np.r_[0, recall]).mean()
