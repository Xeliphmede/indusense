"""Variables explicatives du gold, calculées **sur le seul passé** de chaque ligne (machine, t).

Historique des incidents (silver.releves_incidents, incidents d'instant <= t, même machine) :

- `hours_since_last_incident` : heures depuis le dernier incident ; NULL si aucun depuis le début des données ;
- `incidents_24h`, `incidents_7d` : nombre d'incidents dans `]t - 24 h, t]` et `]t - 7 j, t]` ;
- `last_incident_severity` : gravité du dernier incident ; NULL si aucun depuis le début des données ;
- `max_severity_7d` : gravité maximale dans `]t - 7 j, t]`, 0 s'il n'y en a aucun.

Tendances des capteurs (mesures standardisées, donc en écarts-types), pour chaque mesure de SENSORS :

- `<mesure>_{mean,std}_{6h,24h}` : moyenne et écart-type (échantillon) des heures `]t - W, t]` (les W dernières
  mesures, t compris) ;
- `<mesure>_delta_24h` : valeur à t moins la moyenne des 24 heures précédentes `[t - 24 h, t[` ;
- `<mesure>_slope_6h` : pente (moindres carrés) des 6 dernières heures, en écarts-types par heure.

Variables redondantes retirées (corrélation > 0,9 sur le train, voir docs/feature_selection.md) : le minimum et le
maximum de chaque fenêtre (redondants avec la moyenne), et `voltage_mean_6h` (0,93 avec `voltage_mean_v_scaled`).

Règle NULL plutôt que 0 : une variable vaut NULL quand sa fenêtre commence avant le début des données de la
machine (historique incomplet), ou quand elle n'a pas assez de valeurs (aucune mesure ; moins de 2 pour l'écart-type
et la pente). Les mesures NULL de la fenêtre sont ignorées. Fonctions pures : aucun accès à la base.
"""

from bisect import bisect_right
from collections import defaultdict
from collections.abc import Iterable
from datetime import datetime, timedelta

import pandas as pd

from indusense.gold.scaling import scaled_column

HOUR = timedelta(hours=1)
SENSORS = {"temperature": "temperature_c", "pressure": "pressure_bar", "voltage": "voltage_mean_v",
           "rotation": "rotation_mean_rpm"}  # préfixe de la variable -> mesure standardisée
WINDOWS = {"6h": 6, "24h": 24}  # suffixe -> heures
STATISTICS = {"mean": "moyenne", "std": "écart-type (échantillon)"}
REDUNDANT = {"voltage_mean_6h"}  # corrélée à 0,93 avec voltage_mean_v_scaled
INCIDENT_WINDOWS = {"24h": timedelta(hours=24), "7d": timedelta(days=7)}

INCIDENT_FEATURES = {
    "hours_since_last_incident": ("DOUBLE", "Heures depuis le dernier incident déclaré sur la machine (instant <= "
                                            "timestamp) ; NULL si aucun depuis le début des données"),
    "incidents_24h": ("INTEGER", "Nombre d'incidents déclarés sur la machine dans ]timestamp - 24 h, timestamp] ; "
                                 "NULL si la fenêtre commence avant le début des données"),
    "incidents_7d": ("INTEGER", "Nombre d'incidents déclarés sur la machine dans ]timestamp - 7 j, timestamp] ; "
                                "NULL si la fenêtre commence avant le début des données"),
    "last_incident_severity": ("INTEGER", "Gravité (1 à 5) du dernier incident déclaré sur la machine ; NULL si "
                                          "aucun depuis le début des données"),
    "max_severity_7d": ("INTEGER", "Gravité maximale des incidents de ]timestamp - 7 j, timestamp], 0 si aucun ; "
                                   "NULL si la fenêtre commence avant le début des données"),
}


def sensor_features() -> dict[str, str]:
    """Nom -> commentaire de chaque variable de tendance des capteurs, dans l'ordre des colonnes."""
    features = {}
    for prefix, measure in SENSORS.items():
        for suffix, hours in WINDOWS.items():
            for name, label in STATISTICS.items():
                features[f"{prefix}_{name}_{suffix}"] = (
                    f"{label.capitalize()} de {scaled_column(measure)} sur les {hours} dernières heures "
                    f"(]timestamp - {hours} h, timestamp]), en écarts-types")
        features[f"{prefix}_delta_24h"] = (f"{scaled_column(measure)} moins sa moyenne des 24 heures précédentes "
                                           f"([timestamp - 24 h, timestamp[), en écarts-types")
        features[f"{prefix}_slope_6h"] = (f"Pente (moindres carrés) de {scaled_column(measure)} sur les 6 dernières "
                                          f"heures, en écarts-types par heure")
    return {name: comment for name, comment in features.items() if name not in REDUNDANT}


FEATURE_COLUMNS = list(INCIDENT_FEATURES) + list(sensor_features())


def outlier_column(measure: str) -> str:
    """Indicateur de valeur aberrante d'une mesure de capteur : `temperature_c` -> `temperature_outlier`."""
    return f"{next(p for p, m in SENSORS.items() if m == measure)}_outlier"


def incident_history(incidents: Iterable[tuple[str, datetime, int]]) -> dict[str, tuple[list[datetime], list[int]]]:
    """Instants et gravités des incidents de chaque machine, triés par instant."""
    by_machine = defaultdict(list)
    for machine, at, severity in incidents:
        by_machine[machine].append((at, severity))
    return {machine: ([at for at, _ in sorted(values)], [s for _, s in sorted(values)])
            for machine, values in by_machine.items()}


def incident_features(machine: str, at: datetime, start: datetime,
                      history: dict[str, tuple[list[datetime], list[int]]]) -> dict[str, float | int | None]:
    """Variables d'historique des incidents de la ligne (machine, at) ; `start` : début des données de la machine."""
    times, severities = history.get(machine, ([], []))
    last = bisect_right(times, at)  # incidents d'instant <= at : times[:last]
    features = {
        "hours_since_last_incident": (at - times[last - 1]) / HOUR if last else None,
        "last_incident_severity": severities[last - 1] if last else None,
    }
    for suffix, window in INCIDENT_WINDOWS.items():
        first = bisect_right(times, at - window)  # premier incident d'instant > at - window
        covered = at - window >= start
        features[f"incidents_{suffix}"] = last - first if covered else None
        if suffix == "7d":
            features["max_severity_7d"] = max(severities[first:last], default=0) if covered else None
    return {name: features[name] for name in INCIDENT_FEATURES}


def machine_sensor_features(frame: pd.DataFrame) -> pd.DataFrame:
    """Variables de tendance des capteurs d'une machine. `frame` : une ligne par heure, index `timestamp` trié,
    colonnes `<mesure>_scaled`. Retourne une colonne par variable, même index."""
    start = frame.index.min()
    hours = pd.Series((frame.index - start) / pd.Timedelta(hours=1), index=frame.index, dtype=float)
    out = {}
    for prefix, measure in SENSORS.items():
        values = frame[scaled_column(measure)].astype(float)
        for suffix, size in WINDOWS.items():
            window = values.rolling(f"{size}h")  # ]t - size h, t] : les `size` dernières heures, t compris
            covered = frame.index >= start + (size - 1) * HOUR
            for name in STATISTICS:
                out[f"{prefix}_{name}_{suffix}"] = getattr(window, name)().where(covered)
        previous = values.rolling("24h", closed="left").mean()  # [t - 24 h, t[
        out[f"{prefix}_delta_24h"] = (values - previous).where(frame.index >= start + 24 * HOUR)
        present_hours = hours.where(values.notna())  # abscisses des seules mesures présentes
        slope = values.rolling("6h").cov(present_hours) / present_hours.rolling("6h").var()
        out[f"{prefix}_slope_6h"] = slope.where(frame.index >= start + 5 * HOUR)
    return pd.DataFrame(out, index=frame.index)[list(sensor_features())]
