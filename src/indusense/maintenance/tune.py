"""Optimisation des hyperparamètres par Optuna (TPE), notée par validation croisée temporelle.

Reprend `tuning-optuna.ipynb` : chaque essai est noté par la PR-AUC moyenne de plis temporels découpés dans le
train (`time_series_folds`, trou égal à l'horizon de la cible) ; la validation ne sert pas à la recherche.
"""

from dataclasses import dataclass

import numpy as np
import optuna
import pandas as pd
from sklearn.metrics import average_precision_score

from indusense.maintenance.data import Dataset, time_series_folds
from indusense.maintenance.train import fit

N_STARTUP_TRIALS = 5  # essais au hasard avant que TPE prenne la main


@dataclass
class TuningResult:
    best_params: dict
    best_cv: float  # PR-AUC moyenne des plis, meilleur essai
    baseline_cv: float  # PR-AUC moyenne des plis, réglages de départ
    trials: pd.DataFrame  # un essai par ligne : numéro, PR-AUC, réglages


def suggest(kind: str, trial: optuna.Trial) -> dict:
    """Espace de recherche de chaque modèle (mêmes plages que la grid et la random search)."""
    if kind == "logreg":
        return {"C": trial.suggest_float("C", 1e-4, 1e2, log=True),
                "l1_ratio": trial.suggest_categorical("l1_ratio", [0, 1])}
    if kind == "random_forest":
        return {"min_samples_leaf": trial.suggest_int("min_samples_leaf", 2, 200),
                "max_features": trial.suggest_float("max_features", 0.05, 0.4),
                "max_depth": trial.suggest_categorical("max_depth", [None, 8, 16, 32])}
    return {"learning_rate": trial.suggest_float("learning_rate", 0.01, 0.3, log=True),
            "max_depth": trial.suggest_int("max_depth", 2, 10),
            "min_child_weight": trial.suggest_float("min_child_weight", 1, 300, log=True),
            "subsample": trial.suggest_float("subsample", 0.5, 1.0),
            "colsample_bytree": trial.suggest_float("colsample_bytree", 0.3, 1.0)}


def cv_scores(kind: str, data: Dataset, folds: list[tuple[pd.Series, pd.Series]], seed: int = 42,
              **params) -> np.ndarray:
    """Un entraînement par pli (XGBoost s'arrête sur la validation du pli), la PR-AUC de chaque pli."""
    scores = []
    for train, valid in folds:
        model = fit(kind, data.X(train), data.y(train), data.X(valid), data.y(valid), seed=seed, **params)
        scores.append(average_precision_score(data.y(valid), model.predict_proba(data.X(valid))[:, 1]))
    return np.array(scores)


def tune(kind: str, data: Dataset, n_trials: int, n_folds: int = 3, seed: int = 42) -> TuningResult:
    """Cherche les réglages qui maximisent la PR-AUC moyenne des `n_folds` plis temporels du train."""
    folds = time_series_folds(data.df, data.masks["train"], n_folds=n_folds, gap=data.horizon)

    def objective(trial):
        return cv_scores(kind, data, folds, seed, **suggest(kind, trial)).mean()

    optuna.logging.set_verbosity(optuna.logging.WARNING)
    sampler = optuna.samplers.TPESampler(seed=seed, n_startup_trials=min(N_STARTUP_TRIALS, n_trials))
    study = optuna.create_study(direction="maximize", sampler=sampler)
    study.optimize(objective, n_trials=n_trials)
    trials = study.trials_dataframe(attrs=("number", "value", "params")).rename(columns={"value": "pr_auc_cv"})
    return TuningResult(best_params=study.best_params, best_cv=study.best_value,
                        baseline_cv=float(cv_scores(kind, data, folds, seed).mean()), trials=trials)
