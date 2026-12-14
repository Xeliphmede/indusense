"""Espaces de recherche et élagage Optuna de `indusense.maintenance.tune`."""

import numpy as np
import optuna
import pandas as pd
import pytest

from indusense.maintenance.data import Dataset, time_series_folds
from indusense.maintenance.tune import PruningCallback, cv_scores, fold_table, suggest


@pytest.mark.parametrize("space", ["large", "narrow"])
def test_xgboost_space_covers_regularisation_and_class_weight(space):
    study = optuna.create_study(sampler=optuna.samplers.RandomSampler(seed=0))
    for _ in range(20):
        trial = study.ask()
        params = suggest("xgboost", trial, space, spw=5.0)
        assert {"max_depth", "learning_rate", "subsample", "colsample_bytree", "min_child_weight", "reg_lambda",
                "reg_alpha", "scale_pos_weight"} <= params.keys()
        low, high = (0.25, 2.0) if space == "large" else (0.5, 1.5)
        assert low * 5.0 <= params["scale_pos_weight"] <= high * 5.0
        assert ("n_estimators" in params) == (space == "large")
        study.tell(trial, 0.5)


def test_unknown_space_is_an_error():
    with pytest.raises(ValueError, match="tiny"):
        suggest("xgboost", optuna.create_study().ask(), "tiny")


def test_callback_reports_each_step_and_prunes_a_hopeless_trial():
    study = optuna.create_study(direction="maximize", pruner=optuna.pruners.ThresholdPruner(lower=0.99))
    trial = study.ask()
    callback = PruningCallback(trial, offset=2000, every=10)
    assert callback.after_iteration(None, 5, {"validation_0": {"aucpr": [0.3]}}) is False  # pas un multiple de 10
    with pytest.raises(optuna.TrialPruned):
        callback.after_iteration(None, 10, {"validation_0": {"aucpr": [0.3]}})
    assert trial.storage.get_trial(trial._trial_id).intermediate_values == {2010: 0.3}


def test_pruned_xgboost_trial_stops_during_training():
    rng = np.random.default_rng(0)
    n = 400
    df = pd.DataFrame({"temp_mean_1h": rng.normal(size=n), "voltage_mean_1h": rng.normal(size=n)})
    target = pd.Series(rng.random(n) < 0.3)
    data = Dataset(df=df, features=list(df.columns), target=target, masks={}, horizon=24)
    first = pd.Series(np.arange(n) < n // 2)
    study = optuna.create_study(direction="maximize", pruner=optuna.pruners.ThresholdPruner(lower=0.99))
    trial = study.ask()
    with pytest.raises(optuna.TrialPruned):
        cv_scores("xgboost", data, [(first, ~first)], trial=trial)
    assert list(trial.storage.get_trial(trial._trial_id).intermediate_values) == [0]  # arrêté à la 1re itération


def test_base_space_keeps_the_five_starting_settings():
    trial = optuna.create_study(sampler=optuna.samplers.RandomSampler(seed=0)).ask()
    assert set(suggest("xgboost", trial, "base")) == {"learning_rate", "max_depth", "min_child_weight", "subsample",
                                                      "colsample_bytree"}


def test_fold_table_describes_each_fold(machines):
    df = machines({"A": [100, 250, 400], "B": [150, 350]}, hours=500)
    df["window_start"] = pd.Timestamp("2026-01-01") + pd.to_timedelta(df["window_start"], unit="h")
    mask = pd.Series(True, index=df.index)
    data = Dataset(df=df, features=[], target=pd.Series(0.0, index=df.index), masks={"train": mask}, horizon=24)
    folds = time_series_folds(df, mask, n_folds=3, gap=24)
    table = fold_table(data, folds)
    assert list(table.index) == ["pli 1", "pli 2", "pli 3"]
    assert table["lignes d'entraînement"].is_monotonic_increasing
    assert table["pannes en validation"].sum() == sum(int(df.loc[valid, "incident_count_1h"].sum()) for _, valid in folds)
