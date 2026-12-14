"""Entraînement (`fit`) et suivi MLflow : runs, registre des modèles, rechargement.

Par défaut, base SQLite `mlflow.db` et artefacts dans `mlruns/`, à la racine du projet (`config`, non versionnés).
Interface : `uv run mlflow ui --backend-store-uri sqlite:///mlflow.db`.
"""

import subprocess

import matplotlib.pyplot as plt
import mlflow
import pandas as pd

from indusense import config
from indusense.maintenance.model import make_model


def fit(kind: str, X_train: pd.DataFrame, y_train: pd.Series, X_valid: pd.DataFrame | None = None,
        y_valid: pd.Series | None = None, seed: int = 42, **params):
    """Entraîne `kind` sur le train. XGBoost compense le déséquilibre par `scale_pos_weight` (calculé sur le train)
    et s'arrête quand la PR-AUC ne progresse plus sur (`X_valid`, `y_valid`), obligatoires pour lui."""
    if kind != "xgboost":
        return make_model(kind, seed, **params).fit(X_train, y_train)
    if X_valid is None or y_valid is None:
        raise ValueError("XGBoost a besoin d'une validation pour l'arrêt précoce")
    scale_pos_weight = (y_train == 0).sum() / (y_train == 1).sum()
    model = make_model(kind, seed, scale_pos_weight=scale_pos_weight, **params)
    return model.fit(X_train, y_train, eval_set=[(X_valid, y_valid)], verbose=False)


def use_experiment(tracking_uri: str, experiment: str, artifact_location: str) -> str:
    """Pointe MLflow sur `tracking_uri` et renvoie l'id de l'expérience, créée au besoin."""
    mlflow.set_tracking_uri(tracking_uri)
    found = mlflow.get_experiment_by_name(experiment)
    return found.experiment_id if found else mlflow.create_experiment(experiment, artifact_location=artifact_location)


def git_revision() -> str:
    """Commit courant, suffixé de `-dirty` si l'arbre de travail a des modifications ; `unknown` hors git."""
    try:
        commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=config.ROOT, capture_output=True, text=True,
                                check=True).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=config.ROOT,
                               capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"
    return commit + ("-dirty" if dirty else "")


def log_figure(fig: plt.Figure, path: str) -> None:
    mlflow.log_figure(fig, path)
    plt.close(fig)


def log_csv(df: pd.DataFrame, path: str, index: bool = True) -> None:
    mlflow.log_text(df.to_csv(index=index), path)


def log_stage(stage: str, measured: dict) -> None:
    """Durée, énergie et CO₂ d'une étape, en métriques `<grandeur>_<étape>`."""
    mlflow.log_metrics({f"{name}_{stage}": value for name, value in measured.items()})


def load_model(model_uri: str):
    """Recharge un modèle enregistré avec son flavor natif (XGBoost ou scikit-learn) et ses métadonnées
    (seuil, features, horizon…)."""
    info = mlflow.models.get_model_info(model_uri)
    flavor = mlflow.xgboost if "xgboost" in info.flavors else mlflow.sklearn
    return flavor.load_model(model_uri), info.metadata or {}
