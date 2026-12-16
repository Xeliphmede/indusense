"""Préparation des données de modélisation.

Reprend à l'identique les étapes de `machine-learning.ipynb` : cible sans fuite (1.3), split temporel (1.4).
"""

from dataclasses import dataclass
from itertools import pairwise

import numpy as np
import pandas as pd

from indusense import config

IDENTIFIERS = ["machine_id_std", "window_start", "window_end", "split_set"]
SPLITS = ["train", "validation", "test"]
REQUIRED = ["machine_id_std", "window_start", "split_set", "incident_count_1h"]  # cible et découpage


def load_gold(url: str | None = None) -> pd.DataFrame:
    """Charge le gold dataset (défaut : `config.GOLD_URL`), trié par machine puis par temps."""
    return pd.read_parquet(url or config.GOLD_URL).sort_values(["machine_id_std", "window_start"], ignore_index=True)


def check_gold(df: pd.DataFrame) -> list[str]:
    """Contrôles avant entraînement, sur un gold trié par `load_gold`. Renvoie les problèmes, liste vide si tout va bien.

    La cible compte des lignes (`incident_between`) : une heure manquante ou en double la fausserait sans erreur
    visible. Les parties doivent aussi se suivre dans le temps, sinon le modèle apprend du futur."""
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        return [f"colonnes absentes : {', '.join(missing)}"]
    problems = []
    if duplicates := int(df.duplicated(["machine_id_std", "window_start"]).sum()):
        problems.append(f"{duplicates} heure(s) en double pour une même machine")
    steps = df.groupby("machine_id_std", observed=True)["window_start"].diff().dropna()
    if gaps := int((steps > pd.Timedelta(hours=1)).sum()):
        problems.append(f"{gaps} trou(s) dans les heures des machines")
    periods = df.groupby("split_set", observed=True)["window_start"].agg(["min", "max"])
    if absent := [name for name in SPLITS if name not in periods.index]:
        return [*problems, f"parties absentes de split_set : {', '.join(absent)}"]
    problems += [f"{after} commence avant la fin de {before}" for before, after in pairwise(SPLITS)
                 if periods.loc[after, "min"] <= periods.loc[before, "max"]]
    return problems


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
            for start, end in pairwise(edges[1:])]


SENSORS = ["temp", "pressure", "voltage", "rotation"]
WEEK = 168


def enriched_features(df: pd.DataFrame) -> pd.DataFrame:
    """Features de tendance testées dans `machine-learning.ipynb` (section 7.2), non retenues : pour chaque capteur,
    écart de la moyenne 24 h à la semaine précédente (en écarts-types), évolution sur 48 h et sur 7 jours, dispersion
    24 h rapportée à la dispersion habituelle ; et le nombre d'incidents des 30 derniers jours. La référence s'arrête
    24 h avant la fenêtre courante."""
    machine = df["machine_id_std"]
    new = {}
    for sensor in SENSORS:
        hourly = df[f"{sensor}_mean_1h"].groupby(machine, observed=True)
        ref_mean = hourly.transform(lambda s: s.rolling(WEEK - 24, min_periods=72).mean().shift(24))
        ref_std = hourly.transform(lambda s: s.rolling(WEEK - 24, min_periods=72).std().shift(24))
        mean_24h = df[f"{sensor}_mean_24h"]
        std_24h = df[f"{sensor}_std_24h"]
        usual_std = std_24h.groupby(machine, observed=True).transform(
            lambda s: s.rolling(WEEK - 24, min_periods=72).median().shift(24))
        new[f"{sensor}_dev_7d"] = (mean_24h - ref_mean) / ref_std
        new[f"{sensor}_trend_48h"] = mean_24h - mean_24h.groupby(machine, observed=True).shift(24)
        new[f"{sensor}_trend_7d"] = mean_24h - mean_24h.groupby(machine, observed=True).shift(WEEK)
        new[f"{sensor}_std_ratio_7d"] = std_24h / usual_std
    new["incident_count_prev_30d"] = df["incident_count_1h"].fillna(0).groupby(machine, observed=True).transform(
        lambda s: s.rolling(30 * 24, min_periods=1).sum())
    return pd.DataFrame(new).replace([np.inf, -np.inf], np.nan)


@dataclass
class Dataset:
    """Gold prêt pour l'apprentissage : features, cible « panne entre t+1 h et t+`horizon` h » et masques
    train / validation / test (lignes à cible connue)."""
    df: pd.DataFrame
    features: list[str]
    target: pd.Series
    masks: dict[str, pd.Series]
    horizon: int

    def rows(self, rows: str | pd.Series) -> pd.Series:
        return self.masks[rows] if isinstance(rows, str) else rows

    def X(self, rows: str | pd.Series) -> pd.DataFrame:
        """Features d'un split (`"train"`, `"validation"`, `"test"`) ou d'un masque de lignes."""
        return self.df.loc[self.rows(rows), self.features]

    def y(self, rows: str | pd.Series) -> pd.Series:
        return self.target[self.rows(rows)].astype(int)


def prepare(df: pd.DataFrame, horizon: int) -> Dataset:
    """Cible sans fuite « panne entre t+1 h et t+`horizon` h » et split temporel fourni (`split_set`)."""
    target = incident_between(df, 1, horizon)
    return Dataset(df=df, features=feature_columns(df), target=target, masks=temporal_split(df, target),
                   horizon=horizon)
