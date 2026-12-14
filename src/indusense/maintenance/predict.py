"""Prédire avec un modèle enregistré : score de chaque heure, alertes au seuil du modèle et leurs raisons."""

import pandas as pd

from indusense.maintenance.explain import by_family, contributions, explain_alerts, shap_explanation


def predict_alerts(model, metadata: dict, df: pd.DataFrame) -> pd.DataFrame:
    """Une ligne par alerte (score ≥ seuil enregistré avec le modèle) : machine, heure, score et les familles de
    features qui poussent le plus vers l'alerte.

    Pour une régression logistique, la référence SHAP est la moyenne des lignes scorées (le train n'est pas
    enregistré avec le modèle) : les raisons se lisent alors par rapport à la période prédite."""
    missing = [f for f in metadata["features"] if f not in df.columns]
    if missing:
        raise ValueError(f"Features absentes des données : {', '.join(missing)}")
    X = df[metadata["features"]]
    scores = pd.Series(model.predict_proba(X)[:, 1], index=df.index)
    alerts = scores.index[scores >= metadata["threshold"]]
    columns = ["machine_id_std", "window_start", "score", "raisons"]
    if alerts.empty:
        return pd.DataFrame(columns=columns)
    background = X if metadata.get("kind") == "logreg" else None
    families = by_family(contributions(shap_explanation(model, X.loc[alerts], background), alerts))
    explained = explain_alerts(scores[alerts], families, metadata["threshold"])
    return df.loc[alerts, ["machine_id_std", "window_start"]].join(explained)[columns].sort_values(
        ["window_start", "machine_id_std"])
