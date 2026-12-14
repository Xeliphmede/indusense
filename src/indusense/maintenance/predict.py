"""Prédire avec un modèle enregistré : score de chaque heure, alertes au seuil du modèle et leurs raisons."""

import pandas as pd

from indusense.maintenance.explain import alert_explanations

COLUMNS = ["machine_id_std", "window_start", "score", "type", "fiabilité", "familles", "détail"]


def predict_alerts(model, metadata: dict, df: pd.DataFrame) -> pd.DataFrame:
    """Une ligne par alerte (score ≥ seuil enregistré avec le modèle) : machine, heure, score, type d'alerte
    (rechute, capteur, contexte), sa fiabilité (part des alertes de ce type suivies d'une panne en validation, si
    elle est enregistrée avec le modèle), les familles de features et les features qui poussent vers l'alerte.

    Pour une régression logistique, la référence SHAP est la moyenne des lignes scorées (le train n'est pas
    enregistré avec le modèle) : les raisons se lisent alors par rapport à la période prédite."""
    missing = [f for f in metadata["features"] if f not in df.columns]
    if missing:
        raise ValueError(f"Features absentes des données : {', '.join(missing)}")
    X = df[metadata["features"]]
    scores = pd.Series(model.predict_proba(X)[:, 1], index=df.index)
    background = X if metadata.get("kind") == "logreg" else None
    explained = alert_explanations(model, X, scores, metadata["threshold"], background)
    if explained.empty:
        return pd.DataFrame(columns=COLUMNS)
    explained.insert(2, "fiabilité", explained["type"].map(metadata.get("alert_precision", {})).round(3))
    return df.loc[explained.index, ["machine_id_std", "window_start"]].join(explained)[COLUMNS].sort_values(
        ["window_start", "machine_id_std"])
