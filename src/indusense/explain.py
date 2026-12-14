"""Lecture des contributions SHAP par famille de features, pour expliquer une alerte à l'atelier.

Les features jumelles (`temp_mean_6h`, `temp_mean_12h`, `temp_mean_24h`…) se partagent l'effet d'une même
mesure, parfois avec des signes opposés : leurs contributions ne se lisent pas une à une. Additionnées par
famille, elles disent ce que la mesure, dans son ensemble, apporte au score.
"""

import pandas as pd

FAMILIES = {
    "température": ("temp_",),
    "pression": ("pressure_",),
    "tension": ("voltage_",),
    "rotation": ("rotation_",),
    "production": ("pieces_produced_", "capacity_utilization"),
    "incidents passés": ("incident_", "hours_since_last_incident", "type_"),
    "maintenance": ("maintenance_", "days_since_last_maintenance"),
}


def feature_family(feature: str) -> str:
    """Famille d'une feature gold : le capteur mesuré, la production, les incidents ou la maintenance."""
    for family, prefixes in FAMILIES.items():
        if feature.startswith(prefixes):
            return family
    raise ValueError(f"Famille inconnue pour la feature {feature!r}")


def by_family(contributions: pd.DataFrame) -> pd.DataFrame:
    """Somme des contributions (une colonne par feature, une ligne par prédiction) par famille,
    dans l'ordre de `FAMILIES`."""
    summed = contributions.T.groupby(feature_family).sum().T
    return summed[[family for family in FAMILIES if family in summed.columns]]


def reasons(contributions: pd.Series, n: int = 3) -> str:
    """Les `n` contributions positives les plus fortes (ce qui pousse vers l'alerte), en texte."""
    top = contributions[contributions > 0].nlargest(n)
    return ", ".join(f"{name} ({value:+.2f})" for name, value in top.items()) or "aucune"
