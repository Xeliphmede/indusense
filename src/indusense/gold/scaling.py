"""Standardisation (z-score) et détection des valeurs aberrantes des mesures de télémétrie.

- Chaque colonne de SCALED_COLUMNS est standardisée : `(x - moyenne) / écart-type`, moyenne et écart-type (de
  population, comme `sklearn.preprocessing.StandardScaler`) calculés **sur les seules lignes train** (split.py), puis
  appliqués à toutes les lignes : la validation et le test ne sont pas vus pendant l'ajustement (pas de fuite
  d'information).
- Un NULL reste NULL : aucune imputation.
- Valeur aberrante (OUTLIER_COLUMNS) : hors de `[Q1 - 3 IQR, Q3 + 3 IQR]`, quartiles des lignes train (bornes
  « extrêmes » de Tukey). La valeur est signalée, jamais modifiée ni retirée.

Fonctions pures : aucun accès à la base.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from statistics import fmean, pstdev, quantiles

SCALED_COLUMNS = ("temperature_c", "pressure_bar", "voltage_mean_v", "rotation_mean_rpm", "pieces_produced")
OUTLIER_COLUMNS = ("temperature_c", "pressure_bar", "voltage_mean_v", "rotation_mean_rpm")  # mesures des capteurs
TUKEY_K = 3.0


def scaled_column(column: str) -> str:
    return f"{column}_scaled"


@dataclass(frozen=True)
class Scaler:
    column: str
    mean: float
    std: float
    rows: int  # valeurs train non NULL ayant servi à l'ajustement
    low: float | None = None  # bornes des valeurs aberrantes (OUTLIER_COLUMNS seulement)
    high: float | None = None

    def transform(self, value: float | None) -> float | None:
        return None if value is None else (value - self.mean) / self.std

    def is_outlier(self, value: float | None) -> int | None:
        """1 si la valeur est hors des bornes, 0 sinon, NULL si elle est absente."""
        return None if value is None else int(value < self.low or value > self.high)


def fit_scaler(column: str, values: Iterable[float | None]) -> Scaler:
    """Ajuste le z-score d'une colonne, et ses bornes de valeurs aberrantes, sur ses valeurs train (les NULL sont
    ignorés). Quartiles par interpolation linéaire, comme `pandas.Series.quantile`."""
    present = [v for v in values if v is not None]
    if not present:
        raise ValueError(f"no train value to scale {column!r}")
    std = pstdev(present)
    if std == 0:
        raise ValueError(f"{column!r} is constant on train: it cannot be standardized")
    low = high = None
    if column in OUTLIER_COLUMNS:
        q1, _, q3 = quantiles(present, n=4, method="inclusive")
        low, high = q1 - TUKEY_K * (q3 - q1), q3 + TUKEY_K * (q3 - q1)
    return Scaler(column, fmean(present), std, len(present), low, high)
