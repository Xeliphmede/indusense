"""Préparation des données et évaluation par panne, communes aux notebooks de modélisation.

Reprend à l'identique les étapes de `machine-learning.ipynb` : cible sans fuite (1.3), split temporel (1.4),
règle d'inspection et aire Recall par panne / budget d'inspections (8.1, 8.2).
"""

import numpy as np
import pandas as pd

GOLD_URL = "hf://datasets/dacodemaniak/indusense/gold_dataset_20260622-080603.parquet"
IDENTIFIERS = ["machine_id_std", "window_start", "window_end", "split_set"]
SPLITS = ["train", "validation", "test"]

LEAD_MIN, LEAD_MAX = 13, 36  # incident entre t+13 h et t+36 h : au moins 12 h d'avance (cible 7.1, règle d'inspection 8.1)
COOLDOWN = 24  # heures pendant lesquelles une machine inspectée ne déclenche plus d'inspection
WEEK = 168
BUDGETS = np.linspace(0, 7, 141)  # inspections par machine et par semaine
SWEEP = np.linspace(0.002, 0.8, 120)  # part des heures en alerte, pour balayer le seuil


def load_gold(url: str = GOLD_URL) -> pd.DataFrame:
    """Charge le gold dataset, trié par machine puis par temps."""
    return pd.read_parquet(url).sort_values(["machine_id_std", "window_start"], ignore_index=True)


def feature_columns(df: pd.DataFrame) -> list[str]:
    """Features gold : tout sauf la fuite (`future_*`), les labels (`label_*`) et les identifiants."""
    return [c for c in df.columns
            if not c.startswith(("future_", "label_")) and c not in IDENTIFIERS]


def failures(df: pd.DataFrame) -> pd.Series:
    """Une ligne avec au moins un incident est une panne."""
    return df["incident_count_1h"].fillna(0) > 0


def incident_between(df: pd.DataFrame, first: int, last: int) -> pd.Series:
    """1 si une panne survient entre `first` et `last` fenêtres après la fenêtre courante (bornes incluses) ;
    NaN si la fenêtre dépasse la fin des données de la machine."""
    by_machine = failures(df).groupby(df["machine_id_std"], observed=True)
    rows_after = df.groupby("machine_id_std", observed=True).cumcount(ascending=False)
    hit = pd.Series(False, index=df.index)
    for k in range(first, last + 1):
        hit |= by_machine.shift(-k, fill_value=False)
    return hit.astype(float).where(rows_after >= last)


def temporal_split(df: pd.DataFrame, target: pd.Series) -> dict[str, pd.Series]:
    """Masques train / validation / test du `split_set` fourni, lignes à cible inconnue exclues."""
    return {name: (df["split_set"] == name) & target.notna() for name in SPLITS}


def time_series_folds(df: pd.DataFrame, mask: pd.Series, n_folds: int,
                      gap: int) -> list[tuple[pd.Series, pd.Series]]:
    """Validation croisée temporelle sur les lignes de `mask`, comme `TimeSeriesSplit` mais découpée par dates
    (les lignes sont triées par machine, pas par temps).

    La période est coupée en `n_folds + 1` blocs de même durée : le pli k s'entraîne sur les blocs avant
    le bloc k + 1 et se valide sur lui. Les `gap` heures juste avant la validation sont retirées de
    l'entraînement : `gap` doit valoir l'horizon de la cible, sinon la cible de ces lignes regarde dans la validation."""
    time = df["window_start"]
    edges = pd.date_range(time[mask].min(), time[mask].max() + pd.Timedelta(hours=1), periods=n_folds + 2)
    return [(mask & (time < start - pd.Timedelta(hours=gap)), mask & (time >= start) & (time < end))
            for start, end in zip(edges[1:-1], edges[2:])]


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
