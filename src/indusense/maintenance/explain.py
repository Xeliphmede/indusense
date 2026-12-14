"""Contributions SHAP d'une prédiction, et leur lecture par famille de features pour expliquer une alerte à
l'atelier (voir `explicabilite-shap.ipynb`).

Les features jumelles (`temp_mean_6h`, `temp_mean_12h`, `temp_mean_24h`…) se partagent l'effet d'une même
mesure, parfois avec des signes opposés : leurs contributions ne se lisent pas une à une. Additionnées par
famille, elles disent ce que la mesure, dans son ensemble, apporte au score.
"""

import pandas as pd
import shap
from sklearn.pipeline import Pipeline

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


def shap_explanation(model, X: pd.DataFrame, background: pd.DataFrame | None = None) -> shap.Explanation:
    """Contributions SHAP de chaque ligne de `X` pour la classe « panne » : valeur de base + somme des
    contributions = sortie du modèle.

    - XGBoost : `TreeExplainer`, exact, en log-cote (avant la sigmoïde) ; il s'arrête au meilleur arbre ;
    - Random Forest : `TreeExplainer`, en probabilité (moyenne des arbres) ;
    - pipeline imputation → standardisation → régression logistique : `LinearExplainer` sur les données
      transformées, avec `background` (le train) comme référence. Les valeurs affichées restent celles de `X`,
      imputées, dans leur unité d'origine.
    """
    if isinstance(model, Pipeline):
        if background is None:
            raise ValueError("Une régression logistique a besoin d'un fond de référence (background)")
        prepare = model[:-1]
        reference = shap.maskers.Independent(prepare.transform(background), max_samples=len(background))
        explanation = shap.LinearExplainer(model[-1], reference)(prepare.transform(X))
        explanation.data = model["imputer"].transform(X)
        explanation.feature_names = list(X.columns)
        return explanation
    explanation = shap.TreeExplainer(model)(X)
    return explanation[:, :, 1] if explanation.values.ndim == 3 else explanation  # Random Forest : deux classes


def contributions(explanation: shap.Explanation, index: pd.Index) -> pd.DataFrame:
    """Contributions en tableau : une ligne par prédiction, une colonne par feature."""
    return pd.DataFrame(explanation.values, index=index, columns=explanation.feature_names)


def explain_alerts(scores: pd.Series, family_contributions: pd.DataFrame, threshold: float,
                   n_reasons: int = 3) -> pd.DataFrame:
    """Une ligne par alerte (score ≥ seuil) : score et familles qui poussent le plus vers l'alerte."""
    alerts = scores.index[scores >= threshold]
    return pd.DataFrame({"score": scores[alerts].round(4),
                         "raisons": [reasons(family_contributions.loc[i], n_reasons) for i in alerts]},
                        index=alerts)


def mean_abs_by_family(family_contributions: pd.DataFrame) -> pd.Series:
    """Effet moyen de chaque famille (moyenne des |contributions|), du plus fort au plus faible."""
    return family_contributions.abs().mean().sort_values(ascending=False)

