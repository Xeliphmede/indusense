"""Préparation des données de modélisation.

Reprend à l'identique les étapes de `machine-learning.ipynb` : cible sans fuite (1.3), split temporel (1.4).
"""

import pandas as pd

GOLD_URL = "hf://datasets/dacodemaniak/indusense/gold_dataset_20260622-080603.parquet"
IDENTIFIERS = ["machine_id_std", "window_start", "window_end", "split_set"]
SPLITS = ["train", "validation", "test"]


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

