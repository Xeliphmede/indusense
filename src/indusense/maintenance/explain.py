"""Contributions SHAP d'une prédiction, et leur lecture par famille de features pour expliquer une alerte à
l'atelier (voir `explicabilite-shap.ipynb`).

Les features jumelles (`temp_mean_6h`, `temp_mean_12h`, `temp_mean_24h`…) se partagent l'effet d'une même
mesure, parfois avec des signes opposés : leurs contributions ne se lisent pas une à une. Additionnées par
famille, elles disent ce que la mesure, dans son ensemble, apporte au score.
"""

import warnings

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shap
from sklearn.metrics import average_precision_score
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


# Type d'une alerte selon la famille qui la pousse le plus : une rechute (incidents récents) n'a pas la même
# fiabilité qu'un signal capteur ou que le contexte (maintenance, production)
ALERT_TYPES = {"incidents passés": "rechute", "température": "capteur", "pression": "capteur", "tension": "capteur",
               "rotation": "capteur", "production": "contexte", "maintenance": "contexte"}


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


def alert_type(family_contributions: pd.Series) -> str:
    """Type d'une alerte : celui de la famille qui pousse le plus vers l'alerte (`ALERT_TYPES`)."""
    return ALERT_TYPES[family_contributions.idxmax()]


def _value(value) -> str:
    return "absente" if pd.isna(value) else f"{value:.4g}"


def feature_reasons(contributions: pd.Series, values: pd.Series, n: int = 3) -> str:
    """Les `n` features qui poussent le plus vers l'alerte, avec leur valeur : `feature = valeur ; …`."""
    top = contributions[contributions > 0].nlargest(n)
    return " ; ".join(f"{name} = {_value(values[name])}" for name in top.index) or "aucune"


def explain_alerts(scores: pd.Series, contributions: pd.DataFrame, X: pd.DataFrame, threshold: float,
                   n_reasons: int = 3) -> pd.DataFrame:
    """Une ligne par alerte (score ≥ seuil) : score, type d'alerte (rechute, capteur, contexte), familles qui
    poussent vers l'alerte, de la plus forte à la plus faible, et les features décisives avec leur valeur.
    `contributions` (SHAP, une colonne par feature) doit couvrir les alertes."""
    alerts = scores.index[scores >= threshold]
    families = by_family(contributions.loc[alerts])
    return pd.DataFrame({
        "score": scores[alerts].round(4),
        "type": [alert_type(families.loc[i]) for i in alerts],
        "familles": [", ".join(families.loc[i][lambda f: f > 0].sort_values(ascending=False).index) or "aucune"
                     for i in alerts],
        "détail": [feature_reasons(contributions.loc[i], X.loc[i], n_reasons) for i in alerts],
    }, index=alerts)


ALERT_COLUMNS = ["score", "type", "familles", "détail"]


def alert_explanations(model, X: pd.DataFrame, scores: pd.Series, threshold: float,
                       background: pd.DataFrame | None = None) -> pd.DataFrame:
    """Explique les alertes de `X` (score ≥ seuil) : SHAP sur ces seules lignes, puis `explain_alerts`."""
    alerts = scores.index[scores >= threshold]
    if alerts.empty:
        return pd.DataFrame(columns=ALERT_COLUMNS)
    contrib = contributions(shap_explanation(model, X.loc[alerts], background), alerts)
    return explain_alerts(scores[alerts], contrib, X, threshold)


def mean_abs_by_family(family_contributions: pd.DataFrame) -> pd.Series:
    """Effet moyen de chaque famille (moyenne des |contributions|), du plus fort au plus faible."""
    return family_contributions.abs().mean().sort_values(ascending=False)



def sample_rows(X: pd.DataFrame, n: int, seed: int = 42) -> pd.DataFrame:
    """Échantillon reproductible de `n` lignes (toutes si `X` est plus petit), dans l'ordre d'origine."""
    return X if len(X) <= n else X.sample(n, random_state=seed).sort_index()


def top_features(contributions: pd.DataFrame, X: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Les `n` features au plus fort impact moyen (|contribution| moyenne), leur part de l'impact total, et l'effet
    d'une hausse de la valeur, lu sur les heures où la feature est renseignée (corrélation de rang entre valeur et
    contribution : au-delà de ±0,3, l'effet est dit monotone). Une feature absente (`NaN`, par exemple aucun incident
    dans la fenêtre) a sa propre contribution moyenne : elle ne se déduit pas de la direction."""
    impact = contributions.abs().mean()
    top = impact.nlargest(n).index
    with warnings.catch_warnings():  # contribution constante (feature jamais utilisée) : corrélation indéfinie
        warnings.simplefilter("ignore", RuntimeWarning)
        rank = pd.Series({f: X[f].corr(contributions[f], method="spearman") for f in top})
    effect = np.select([rank > 0.3, rank < -0.3], ["augmente le risque", "diminue le risque"], "non monotone")
    missing = pd.Series({f: contributions.loc[X[f].isna(), f].mean() if X[f].isna().any() else np.nan for f in top})
    return pd.DataFrame({"impact moyen": impact[top], "part de l'impact": impact[top] / impact.sum(),
                         "effet d'une hausse": effect, "corrélation de rang": rank,
                         "part absente": X[top].isna().mean(), "contribution si absente": missing})


def concentration(contributions: pd.DataFrame, top: int = 5) -> dict:
    """L'impact est-il concentré sur quelques features ou diffus ? Part des `top` premières dans l'impact total, et
    nombre de features nécessaires pour en atteindre 80 %."""
    impact = contributions.abs().mean().sort_values(ascending=False)
    cumulated = impact.cumsum() / impact.sum()
    return {f"top{top}_share": float(cumulated.iloc[top - 1]),
            "features_for_80pct": int((cumulated < 0.8).sum() + 1), "n_features": len(impact)}


# --- Figures ----------------------------------------------------------------------------------------------------

def permutation_by_family(model, X: pd.DataFrame, y: pd.Series, groups: dict[str, list[str]], n_repeats: int = 5,
                          seed: int = 42) -> pd.DataFrame:
    """Importance par permutation d'une famille de features : perte de PR-AUC quand toutes les colonnes de la famille
    sont mélangées ensemble (les mêmes lignes pour toutes). Une ligne par famille : moyenne et écart-type des
    `n_repeats` tirages."""
    rng = np.random.default_rng(seed)
    base = average_precision_score(y, model.predict_proba(X)[:, 1])
    drops = {}
    for name, columns in groups.items():
        losses = []
        for _ in range(n_repeats):
            shuffled = X.copy()
            shuffled[columns] = X[columns].to_numpy()[rng.permutation(len(X))]
            losses.append(base - average_precision_score(y, model.predict_proba(shuffled)[:, 1]))
        drops[name] = {"mean": np.mean(losses), "std": np.std(losses)}
    return pd.DataFrame(drops).T


def _current_figure(size: tuple[float, float], title: str) -> plt.Figure:
    fig = plt.gcf()
    fig.set_size_inches(*size)
    plt.title(title)
    fig.tight_layout()
    return fig


def beeswarm_figure(explanation: shap.Explanation, max_display: int = 15) -> plt.Figure:
    """Summary plot : une contribution par ligne et par feature, colorée par la valeur de la feature."""
    plt.figure()
    shap.plots.beeswarm(explanation, max_display=max_display, show=False)
    return _current_figure((9, 7), "Contributions SHAP (log-cote)")


def bar_figure(explanation: shap.Explanation, max_display: int = 15) -> plt.Figure:
    """Importance globale : moyenne des |contributions| par feature."""
    plt.figure()
    shap.plots.bar(explanation, max_display=max_display, show=False)
    return _current_figure((9, 6), "Importance SHAP : moyenne des |contributions|")


def waterfall_figure(explanation: shap.Explanation, row: int, title: str, max_display: int = 12) -> plt.Figure:
    """Explication locale d'une prédiction : de la valeur de base au score, feature par feature."""
    plt.figure()
    shap.plots.waterfall(explanation[row], max_display=max_display, show=False)
    return _current_figure((9, 6), title)


def dependence_figure(explanation: shap.Explanation, feature: str) -> plt.Figure:
    """Dependence plot : contribution d'une feature selon sa valeur, colorée par la feature qui interagit le plus."""
    fig, ax = plt.subplots(figsize=(7, 5))
    with np.errstate(invalid="ignore"):  # SHAP cherche l'interaction par corrélation : feature constante → NaN
        shap.plots.scatter(explanation[:, feature], color=explanation, ax=ax, show=False)
    ax.set_title(f"Dépendance SHAP : {feature}")
    fig.tight_layout()
    return fig


def family_figure(effect: pd.Series) -> plt.Figure:
    """Effet moyen de chaque famille de features."""
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.barh(effect.index[::-1], effect.to_numpy()[::-1], color="#2e86c1", height=0.7)
    ax.set_xlabel("moyenne des |contributions| (log-cote)")
    ax.set_title("Effet de chaque famille de features")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    return fig
