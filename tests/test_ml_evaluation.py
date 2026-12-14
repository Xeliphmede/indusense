"""Évaluation par panne de `indusense.ml.evaluation`, sur de petites séries construites à la main."""

import numpy as np
import pandas as pd

from indusense.ml.evaluation import LEAD_MAX, LEAD_MIN, WEEK, evaluate_inspections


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
