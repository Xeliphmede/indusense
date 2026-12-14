"""Évaluation par panne de `indusense.maintenance.evaluate`, sur de petites séries construites à la main."""

import numpy as np
import pandas as pd

import pytest

from indusense.maintenance.evaluate import alert_precision, arbitrage_table, cost_per_point, LEAD_MAX, LEAD_MIN, WEEK, best_f_beta_threshold, evaluate_inspections, hour_metrics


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
