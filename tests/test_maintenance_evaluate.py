"""Évaluation par panne de `indusense.maintenance.evaluate`, sur de petites séries construites à la main."""

import numpy as np
import pandas as pd
import pytest

from indusense.maintenance.evaluate import (BUDGETS, LEAD_MAX, LEAD_MIN, SWEEP, WEEK, alert_precision, arbitrage_table,
                                            area_under, auc_by_hour, best_f_beta_threshold, bootstrap_areas,
                                            cost_per_point, evaluate_inspections, hour_metrics, inspection_area,
                                            inspection_sweep, threshold_for_recall)


def test_inspection_anticipates_failure_only_between_lead_bounds(machines):
    df = machines({"A": [60]})
    mask = pd.Series(True, index=df.index)
    for alert_at, anticipated in [(60 - LEAD_MAX, True), (60 - LEAD_MIN, True),
                                  (60 - LEAD_MIN + 1, False), (60 - LEAD_MAX - 1, False)]:
        proba = np.zeros(len(df))
        proba[alert_at] = 1
        result = evaluate_inspections(df, mask, proba, threshold=0.5)
        assert result["Recall par panne"] == anticipated, alert_at
        assert result["inspections / machine / semaine"] == WEEK / len(df)


def test_cooldown_counts_one_inspection_for_consecutive_alerts(machines):
    df = machines({"A": [70]})  # fenêtre d'anticipation : heures 34 à 57
    proba = np.zeros(len(df))
    proba[40:50] = 1  # 10 heures d'alerte d'affilée
    result = evaluate_inspections(df, pd.Series(True, index=df.index), proba, threshold=0.5)
    assert result["inspections / machine / semaine"] * len(df) / WEEK == 1
    assert result["Recall par panne"] == 1


def test_inspection_window_follows_the_target_horizon(machines):
    df = machines({"A": [60]})
    mask = pd.Series(True, index=df.index)
    for alert_at, anticipated in [(60 - 24, True), (60 - 1, True), (60, False), (60 - 25, False)]:
        proba = np.zeros(len(df))
        proba[alert_at] = 1
        result = evaluate_inspections(df, mask, proba, threshold=0.5, lead_min=1, lead_max=24)
        assert result["Recall par panne"] == anticipated, alert_at


def test_best_f_beta_threshold_favours_recall():
    y = pd.Series([0, 0, 0, 0, 1, 1, 0, 1])
    proba = np.array([0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8])
    # seuil 0,5 : Recall 1, Precision 3/4 ; seuil 0,8 : Precision 1 mais Recall 1/3
    assert best_f_beta_threshold(y, proba, beta=2)["threshold"] == 0.5
    assert best_f_beta_threshold(y, proba, beta=2)["recall"] == 1


def test_hour_metrics_at_threshold():
    y = pd.Series([0, 0, 1, 1])
    metrics = hour_metrics(y, np.array([0.2, 0.6, 0.4, 0.9]), threshold=0.5, beta=1)
    assert (metrics["tp"], metrics["fp"], metrics["fn"], metrics["tn"]) == (1, 1, 1, 1)
    assert metrics["precision"] == metrics["recall"] == metrics["f_beta"] == 0.5
    assert metrics["roc_auc"] == 0.75


def test_cost_per_point_of_pr_auc():
    assert cost_per_point(2.0, 0.60, 0.58) == pytest.approx(1.0)  # 2 g pour 2 points
    assert cost_per_point(2.0, 0.57, 0.58) == float("inf")


def test_arbitrage_table_marks_the_retained_model():
    scores = pd.DataFrame({"pr_auc": [0.40, 0.58, 0.59], "area_recall_per_failure": [0.6, 0.7, 0.71]},
                          index=["logreg", "xgboost", "xgboost | optimisé"])
    table = arbitrage_table(scores, pd.Series({"logreg": 0.01, "xgboost": 0.1, "xgboost | optimisé": 3.0}),
                            retained="xgboost")
    assert table["modèle"].tolist() == ["régression logistique", "XGBoost", "XGBoost (optimisé)"]
    assert table["décision"].tolist() == ["écarté", "retenu", "écarté"]
    assert table["gCO₂eq"].tolist() == [0.01, 0.1, 3.0]


def test_alert_precision_by_type():
    types = pd.Series(["rechute", "rechute", "capteur", "capteur", "capteur", "capteur"], index=list("abcdef"))
    y = pd.Series([1, 1, 0, 1, 0, 0, 1], index=list("abcdefg"))
    table = alert_precision(types, y)
    assert list(table.index) == ["rechute", "capteur"]
    assert table["precision"].tolist() == [1.0, 0.25]
    assert table["alertes"].tolist() == [2, 4]
    assert table["part"].tolist() == pytest.approx([1 / 3, 2 / 3])


def test_inspection_reports_lead_and_missed_failures(machines):
    df = machines({"A": [60, 95]})
    proba = np.zeros(len(df))
    proba[30] = 1  # 30 h avant la première panne, rien avant la seconde
    result = evaluate_inspections(df, pd.Series(True, index=df.index), proba, threshold=0.5)
    assert (result["pannes"], result["FN (cas ratés)"]) == (2, 1)
    assert result["avances"] == [29]  # convention de machine-learning.ipynb : avance en heures pleines
    assert result["avance médiane (h)"] == 29
    assert list(result["par panne"]) == [True, False]


def test_inspection_area_is_the_area_under_the_sweep(machines):
    df = machines({"A": [50, 90], "B": [45, 80]})
    mask = pd.Series(True, index=df.index)
    proba = np.random.default_rng(0).random(len(df))
    budget, hits = inspection_sweep(df, mask, proba)
    assert np.all(np.diff(budget) >= 0)
    assert hits.shape == (len(SWEEP), 4)
    assert inspection_area(df, mask, proba) == area_under(budget, hits.mean(axis=1))
    assert area_under(BUDGETS, BUDGETS / 7) == pytest.approx(0.5)  # calendrier


def test_bootstrap_draws_the_same_failures_for_every_variant(machines):
    df = machines({"A": [50, 90], "B": [45, 80]})
    sweep = inspection_sweep(df, pd.Series(True, index=df.index), np.random.default_rng(0).random(len(df)))
    boot = bootstrap_areas({"a": sweep, "b": sweep}, n_boot=50, seed=1)
    assert boot.shape == (50, 2)
    assert (boot["a"] == boot["b"]).all()
    pd.testing.assert_frame_equal(boot, bootstrap_areas({"a": sweep, "b": sweep}, n_boot=50, seed=1))


def test_threshold_for_recall_takes_the_highest_threshold_reaching_it():
    curve = pd.DataFrame({"seuil": [0.9, 0.5, 0.2], "Recall par panne": [0.5, 0.9, 1.0]})
    assert threshold_for_recall(curve, 0.9) == 0.5
    assert threshold_for_recall(curve, 0.95) == 0.2
    assert threshold_for_recall(curve.iloc[:1], 0.95) == -np.inf


def test_auc_by_hour_sees_the_failure_only_when_the_score_rises(machines):
    df = machines({"A": [60]})
    mask = pd.Series(True, index=df.index)
    proba = np.zeros(len(df))
    proba[55:60] = 1  # le score monte dans les 5 h qui précèdent la panne
    healthy = proba == 0
    auc = auc_by_hour(df, mask, proba, healthy, max_h=10)
    assert list(auc.index) == list(range(1, 11))
    assert (auc.loc[1:5] == 1).all() and (auc.loc[6:] == 0.5).all()
