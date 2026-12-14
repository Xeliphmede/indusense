"""Optimisation des hyperparamètres par Optuna : TPE, pruning, budget borné, graine fixée.

Chaque essai est noté par la PR-AUC moyenne de plis temporels découpés dans le train (`time_series_folds`, trou égal
à l'horizon de la cible) : la validation et le test ne servent pas à la recherche. Pour XGBoost, le pruning suit les
itérations : à chaque pas, l'essai rapporte la PR-AUC de validation du pli, et le pruner l'arrête s'il est nettement
moins bon que les essais précédents au même pas. Pour les autres modèles, l'essai est jugé après chaque pli.
"""

import warnings
from dataclasses import dataclass

import matplotlib.pyplot as plt
import numpy as np
import optuna
import pandas as pd
from sklearn.metrics import average_precision_score
from xgboost.callback import TrainingCallback

from indusense.maintenance.data import Dataset, failures, time_series_folds
from indusense.maintenance.model import MAX_ROUNDS, scale_pos_weight
from indusense.maintenance.train import fit

N_STARTUP_TRIALS = 5  # essais au hasard avant que TPE prenne la main
PRUNERS = {
    "none": lambda: optuna.pruners.NopPruner(),
    # élague un essai sous la médiane des précédents au même pas, après 5 essais complets et 50 itérations
    "median": lambda: optuna.pruners.MedianPruner(n_startup_trials=5, n_warmup_steps=50, interval_steps=10),
    # ne garde que le quart supérieur, dès 3 essais complets et 20 itérations
    "aggressive": lambda: optuna.pruners.PercentilePruner(25.0, n_startup_trials=3, n_warmup_steps=20,
                                                          interval_steps=10),
}


@dataclass
class TuningResult:
    best_params: dict  # réglages du meilleur essai, prêts pour `fit`
    best_cv: float  # PR-AUC moyenne des plis, meilleur essai
    baseline_cv: float  # PR-AUC moyenne des plis, réglages de départ
    trials: pd.DataFrame  # un essai par ligne : numéro, PR-AUC (vide si élagué), état, durée, réglages
    study: optuna.Study

    @property
    def n_pruned(self) -> int:
        return int((self.trials["state"] == "PRUNED").sum())


def suggest(kind: str, trial: optuna.Trial, space: str = "large", spw: float = 1.0) -> dict:
    """Réglages d'un essai. Pour XGBoost, espace `large` (exploration) ou `narrow` (resserré autour des réglages de
    départ), où `scale_pos_weight` est cherché autour de `spw`, le ratio négatifs / positifs du train ; ou `base`, les
    cinq réglages de départ seulement (comparatif grille / hasard / Optuna des notebooks `tuning-*`)."""
    if kind == "logreg":
        return {"C": trial.suggest_float("C", 1e-4, 1e2, log=True),
                "l1_ratio": trial.suggest_categorical("l1_ratio", [0, 1])}
    if kind == "random_forest":
        return {"min_samples_leaf": trial.suggest_int("min_samples_leaf", 2, 200),
                "max_features": trial.suggest_float("max_features", 0.05, 0.4),
                "max_depth": trial.suggest_categorical("max_depth", [None, 8, 16, 32])}
    if space == "base":
        return {"learning_rate": trial.suggest_float("learning_rate", 0.01, 0.3, log=True),
                "max_depth": trial.suggest_int("max_depth", 2, 10),
                "min_child_weight": trial.suggest_float("min_child_weight", 1, 300, log=True),
                "subsample": trial.suggest_float("subsample", 0.5, 1.0),
                "colsample_bytree": trial.suggest_float("colsample_bytree", 0.3, 1.0)}
    if space == "large":
        params = {"n_estimators": trial.suggest_int("n_estimators", 200, MAX_ROUNDS, step=100),
                  "max_depth": trial.suggest_int("max_depth", 2, 10),
                  "learning_rate": trial.suggest_float("learning_rate", 0.01, 0.3, log=True),
                  "subsample": trial.suggest_float("subsample", 0.5, 1.0),
                  "colsample_bytree": trial.suggest_float("colsample_bytree", 0.3, 1.0),
                  "min_child_weight": trial.suggest_float("min_child_weight", 1, 300, log=True),
                  "reg_lambda": trial.suggest_float("reg_lambda", 1e-3, 10, log=True),
                  "reg_alpha": trial.suggest_float("reg_alpha", 1e-3, 10, log=True)}
        factor = trial.suggest_float("scale_pos_weight_factor", 0.25, 2.0, log=True)
    elif space == "narrow":
        params = {"max_depth": trial.suggest_int("max_depth", 4, 8),
                  "learning_rate": trial.suggest_float("learning_rate", 0.02, 0.1, log=True),
                  "subsample": trial.suggest_float("subsample", 0.7, 0.9),
                  "colsample_bytree": trial.suggest_float("colsample_bytree", 0.6, 0.9),
                  "min_child_weight": trial.suggest_float("min_child_weight", 30, 300, log=True),
                  "reg_lambda": trial.suggest_float("reg_lambda", 0.5, 5, log=True),
                  "reg_alpha": trial.suggest_float("reg_alpha", 1e-3, 1, log=True)}
        factor = trial.suggest_float("scale_pos_weight_factor", 0.5, 1.5, log=True)
    else:
        raise ValueError(f"Espace inconnu {space!r} : base, large ou narrow")
    return params | {"scale_pos_weight": factor * spw}


class PruningCallback(TrainingCallback):
    """Rapporte à Optuna la PR-AUC de validation toutes les `every` itérations d'XGBoost (pas = `offset` +
    itération) et arrête l'essai si le pruner le juge sans avenir."""

    def __init__(self, trial: optuna.Trial, offset: int, every: int = 10):
        super().__init__()
        self.trial, self.offset, self.every = trial, offset, every

    def after_iteration(self, model, epoch: int, evals_log: dict) -> bool:
        if epoch % self.every == 0:
            self.trial.report(evals_log["validation_0"]["aucpr"][-1], self.offset + epoch)
            if self.trial.should_prune():
                raise optuna.TrialPruned(f"élagué à l'itération {epoch} (pas {self.offset + epoch})")
        return False


def cv_scores(kind: str, data: Dataset, folds: list[tuple[pd.Series, pd.Series]], seed: int = 42,
              trial: optuna.Trial | None = None, **params) -> np.ndarray:
    """Un entraînement par pli (XGBoost s'arrête sur la validation du pli), la PR-AUC de chaque pli. Avec `trial`,
    l'essai est rapporté au pruner : à chaque itération pour XGBoost, après chaque pli sinon."""
    scores = []
    for k, (train, valid) in enumerate(folds):
        callbacks = [PruningCallback(trial, offset=k * MAX_ROUNDS)] if trial is not None and kind == "xgboost" else None
        model = fit(kind, data.X(train), data.y(train), data.X(valid), data.y(valid), seed=seed, callbacks=callbacks,
                    **params)
        scores.append(average_precision_score(data.y(valid), model.predict_proba(data.X(valid))[:, 1]))
        if trial is not None and kind != "xgboost":
            trial.report(float(np.mean(scores)), k)
            if trial.should_prune():
                raise optuna.TrialPruned(f"élagué après le pli {k + 1}")
    return np.array(scores)


def temporal_folds(data: Dataset, n_folds: int = 3) -> list[tuple[pd.Series, pd.Series]]:
    """Plis temporels du train, séparés par un écart égal à l'horizon de la cible (pas de fuite d'un pli à l'autre)."""
    return time_series_folds(data.df, data.masks["train"], n_folds=n_folds, gap=data.horizon)


def fold_table(data: Dataset, folds: list[tuple[pd.Series, pd.Series]]) -> pd.DataFrame:
    """Une ligne par pli : périodes d'entraînement et de validation, lignes d'entraînement, pannes en validation."""
    def period(rows: pd.Series) -> str:
        time = data.df.loc[rows, "window_start"]
        return f"{time.min():%d/%m/%Y} → {time.max():%d/%m/%Y}"

    return pd.DataFrame({"entraînement": [period(train) for train, _ in folds],
                         "validation": [period(valid) for _, valid in folds],
                         "lignes d'entraînement": [int(train.sum()) for train, _ in folds],
                         "pannes en validation": [int(failures(data.df)[valid].sum()) for _, valid in folds]},
                        index=[f"pli {k}" for k in range(1, len(folds) + 1)])


def objective(kind: str, data: Dataset, folds: list[tuple[pd.Series, pd.Series]], space: str = "large",
              seed: int = 42):
    """Fonction objectif d'Optuna : échantillonne les réglages d'un essai, entraîne sur chaque pli temporel et renvoie
    la PR-AUC moyenne des plis (jamais le test). Les réglages complets sont gardés dans l'essai (`user_attrs`)."""
    spw = scale_pos_weight(data.y("train"))

    def run(trial: optuna.Trial) -> float:
        params = suggest(kind, trial, space, spw)
        trial.set_user_attr("params", params)
        return float(cv_scores(kind, data, folds, seed, trial, **params).mean())

    return run


def tune(kind: str, data: Dataset, n_trials: int, n_folds: int = 3, seed: int = 42, space: str = "large",
         pruner: str = "median", timeout: float | None = None) -> TuningResult:
    """Cherche les réglages qui maximisent la PR-AUC moyenne des `n_folds` plis temporels du train, en au plus
    `n_trials` essais et `timeout` secondes. Avec un `timeout`, le nombre d'essais dépend de la machine : la
    recherche n'est plus reproductible à l'identique."""
    folds = temporal_folds(data, n_folds)
    optuna.logging.set_verbosity(optuna.logging.WARNING)
    sampler = optuna.samplers.TPESampler(seed=seed, n_startup_trials=min(N_STARTUP_TRIALS, n_trials))
    study = optuna.create_study(direction="maximize", sampler=sampler, pruner=PRUNERS[pruner]())
    study.optimize(objective(kind, data, folds, space, seed), n_trials=n_trials, timeout=timeout)
    trials = study.trials_dataframe(attrs=("number", "value", "state", "duration", "params"))
    trials = trials.rename(columns={"value": "pr_auc_cv"}).assign(
        duration=lambda t: t["duration"].dt.total_seconds(),
        # un essai élagué garde sa dernière valeur intermédiaire (un pli, une itération) : pas une PR-AUC de CV
        pr_auc_cv=lambda t: t["pr_auc_cv"].where(t["state"] == "COMPLETE"))
    return TuningResult(best_params=study.best_trial.user_attrs["params"], best_cv=study.best_value,
                        baseline_cv=float(cv_scores(kind, data, folds, seed).mean()), trials=trials, study=study)


def stability(result: TuningResult, top: int = 5) -> dict:
    """Dispersion des meilleurs essais : si des réglages proches donnent des scores très différents, le gain du
    tuning tient du bruit."""
    best = result.trials.loc[result.trials["state"] == "COMPLETE", "pr_auc_cv"].nlargest(top)
    return {"top_mean": float(best.mean()), "top_std": float(best.std()), "top_range": float(best.max() - best.min())}


def top_params(result: TuningResult, n: int = 3) -> list[str]:
    """Les `n` hyperparamètres qui expliquent le plus la variation du score (fANOVA d'Optuna)."""
    return list(optuna.importance.get_param_importances(result.study))[:n]


# --- Figures ----------------------------------------------------------------------------------------------------

def _figure(axes) -> plt.Figure:
    first = axes.flat[0] if isinstance(axes, np.ndarray) else axes
    return first.figure  # pas de tight_layout : la barre de couleur du slice plot ne s'y prête pas


def history_figure(result: TuningResult) -> plt.Figure:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", optuna.exceptions.ExperimentalWarning)
        return _figure(optuna.visualization.matplotlib.plot_optimization_history(result.study))


def importance_figure(result: TuningResult) -> plt.Figure:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", optuna.exceptions.ExperimentalWarning)
        return _figure(optuna.visualization.matplotlib.plot_param_importances(result.study))


def slice_figure(result: TuningResult, params: list[str]) -> plt.Figure:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", optuna.exceptions.ExperimentalWarning)
        return _figure(optuna.visualization.matplotlib.plot_slice(result.study, params=params))
