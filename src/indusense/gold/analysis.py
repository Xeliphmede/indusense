"""Indicateurs d'analyse du gold, pour gold.ipynb : rien n'est modifié.

- `column_groups` : les colonnes numériques du gold, par famille, dans l'ordre de la table ;
- `strong_pairs` : les paires de variables très corrélées (redondantes) ;
- `auc` : pouvoir séparateur d'une variable prise seule sur une cible binaire ;
- `null_summary` : valeurs NULL de chaque colonne, en distinguant le début de série de la machine.
"""

import numpy as np
import pandas as pd

from indusense.gold.features import INCIDENT_FEATURES, SENSORS, sensor_features
from indusense.gold.labels import HORIZONS
from indusense.gold.schema import target_column

SENSOR_LABELS = {"temperature": "température", "pressure": "pression", "voltage": "tension", "rotation": "rotation"}


def column_groups(frame: pd.DataFrame) -> dict[str, list[str]]:
    """Familles de colonnes numériques : mesures, valeurs aberrantes, incidents, tendances par capteur, cibles."""
    return {
        "Mesures": [c for c in frame.columns if c.endswith("_scaled")],
        "Aberrantes": [c for c in frame.columns if c.endswith("_outlier")],
        "Incidents": list(INCIDENT_FEATURES),
        **{f"Tendances {SENSOR_LABELS[p]}": [c for c in sensor_features() if c.startswith(p + "_")] for p in SENSORS},
        "Cibles": [target_column(h) for h in HORIZONS],
    }


def strong_pairs(corr: pd.DataFrame, threshold: float = 0.9) -> pd.DataFrame:
    """Paires de colonnes distinctes dont |corrélation| >= threshold, de la plus forte à la plus faible."""
    upper = corr.where(np.triu(np.ones(corr.shape, dtype=bool), 1)).stack()
    pairs = upper[upper.abs() >= threshold].sort_values(key=abs, ascending=False)
    return pd.DataFrame({"variable": pairs.index.get_level_values(0),
                         "variable corrélée": pairs.index.get_level_values(1), "corrélation": pairs.values})


def auc(values: pd.Series, target: pd.Series) -> float:
    """Aire sous la courbe ROC de `values` pour prédire `target` (0/1), lignes NULL ignorées. 0,5 = aucun signal ;
    sous 0,5, la variable sépare en sens inverse (plus basse avant un incident)."""
    pair = pd.DataFrame({"x": values, "y": target}).dropna()
    positives, negatives = (pair["y"] == 1).sum(), (pair["y"] == 0).sum()
    if not positives or not negatives:
        return float("nan")
    ranks = pair["x"].rank()  # rangs moyens en cas d'égalité
    return float((ranks[pair["y"] == 1].sum() - positives * (positives + 1) / 2) / (positives * negatives))


def null_summary(frame: pd.DataFrame, columns: list[str], warmup_hours: int = 24) -> pd.DataFrame:
    """NULL de chaque colonne : total, dans les `warmup_hours` premières heures de chaque machine (historique
    incomplet), et ensuite (mesure absente dans la fenêtre)."""
    rank = frame.groupby("machine_id")["timestamp"].rank(method="first")
    warmup = rank <= warmup_hours
    rows = [{"colonne": c, "NULL": int(frame[c].isna().sum()),
             f"dans les {warmup_hours} premières heures": int((frame[c].isna() & warmup).sum()),
             "ensuite": int((frame[c].isna() & ~warmup).sum())} for c in columns]
    return pd.DataFrame(rows)
