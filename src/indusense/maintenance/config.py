"""Réglages d'un entraînement. Les valeurs par défaut sont celles des notebooks."""

from dataclasses import dataclass, replace

from indusense import config


@dataclass(frozen=True)
class TrainingConfig:
    gold: str = config.GOLD_URL  # parquet du gold : chemin local ou URL (hf://…)
    horizon: int = 24  # cible : panne entre t+1 h et t+horizon
    model: str = "xgboost"  # logreg, random_forest ou xgboost
    tune: bool = True
    n_trials: int = 24  # budget de tuning-optuna.ipynb pour XGBoost
    n_folds: int = 3
    beta: float = 2.0  # seuil au F-beta maximal : le Recall compte β fois plus que la Precision
    seed: int = config.RANDOM_SEED
    carbon: bool = True  # mesurer énergie et CO₂ de chaque étape
    tracking_uri: str = config.MLFLOW_TRACKING_URI
    artifact_location: str = config.MLFLOW_ARTIFACTS.as_uri()  # utilisé à la création de l'expérience
    experiment: str = config.MLFLOW_EXPERIMENT
    registered_model: str = "indusense-panne-24h"

    def quick(self) -> "TrainingConfig":
        """Version rapide, pour vérifier la chaîne : 2 essais sur 2 plis."""
        return replace(self, n_trials=2, n_folds=2)
