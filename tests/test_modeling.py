"""Cible sans fuite et évaluation par panne de `indusense.modeling`, sur de petites séries construites à la main."""

import numpy as np
import pandas as pd

from indusense.modeling import (LEAD_MAX, LEAD_MIN, WEEK, evaluate_inspections, feature_columns, incident_between,
                                time_series_folds)


def machines(incidents: dict[str, list[int]], hours: int = 100) -> pd.DataFrame:
    """Une ligne par heure et par machine ; `incidents` : heures où la machine tombe en panne."""
    frames = []
    for machine, at in incidents.items():
        count = np.zeros(hours)
        count[at] = 1
        frames.append(pd.DataFrame({"machine_id_std": machine, "window_start": range(hours),
                                    "incident_count_1h": count}))
    return pd.concat(frames, ignore_index=True)


def test_feature_columns_exclude_leakage_labels_and_identifiers():
    df = pd.DataFrame(columns=["machine_id_std", "window_start", "window_end", "split_set", "temp_mean_1h",
                               "future_incident_count_24h", "label_failure_next_24h", "incident_count_1h"])
    assert feature_columns(df) == ["temp_mean_1h", "incident_count_1h"]


def test_target_excludes_current_window_and_stays_within_machine():
    df = machines({"A": [10], "B": []}, hours=30)
    y = incident_between(df, 1, 3)
    a = y[df["machine_id_std"] == "A"].to_numpy()
    assert list(np.flatnonzero(a == 1)) == [7, 8, 9]  # 1 à 3 h avant la panne, pas la fenêtre de la panne
    assert np.isnan(a[-3:]).all()  # fenêtre au-delà des données : cible inconnue, pas 0
    b = y[df["machine_id_std"] == "B"].to_numpy()
    assert np.nansum(b) == 0  # la panne de A ne déborde pas sur B


def test_inspection_anticipates_failure_only_between_lead_bounds():
    df = machines({"A": [60]})
    mask = pd.Series(True, index=df.index)
    for alert_at, anticipated in [(60 - LEAD_MAX, True), (60 - LEAD_MIN, True),
                                  (60 - LEAD_MIN + 1, False), (60 - LEAD_MAX - 1, False)]:
        proba = np.zeros(len(df))
        proba[alert_at] = 1
        result = evaluate_inspections(df, mask, proba, threshold=0.5)
        assert result["Recall par panne"] == anticipated, alert_at
        assert result["inspections / machine / semaine"] == WEEK / len(df)


def test_cooldown_counts_one_inspection_for_consecutive_alerts():
    df = machines({"A": [70]})  # fenêtre d'anticipation : heures 34 à 57
    proba = np.zeros(len(df))
    proba[40:50] = 1  # 10 heures d'alerte d'affilée
    result = evaluate_inspections(df, pd.Series(True, index=df.index), proba, threshold=0.5)
    assert result["inspections / machine / semaine"] * len(df) / WEEK == 1
    assert result["Recall par panne"] == 1


def test_time_series_folds_train_before_validation_with_gap():
    df = machines({"A": [], "B": []}, hours=400)
    df["window_start"] = pd.Timestamp("2026-01-01") + pd.to_timedelta(df["window_start"], unit="h")
    mask = pd.Series(True, index=df.index)
    folds = time_series_folds(df, mask, n_folds=3, gap=LEAD_MAX)
    assert len(folds) == 3
    time = df["window_start"]
    for k, (train, val) in enumerate(folds):
        assert not (train & val).any()
        gap = (time[val].min() - time[train].max()) / pd.Timedelta(hours=1)
        assert gap == LEAD_MAX + 1  # la cible de la dernière ligne d'entraînement s'arrête avant la validation
        assert set(df.loc[val, "machine_id_std"]) == {"A", "B"}  # toutes les machines dans chaque pli
        if k:
            assert train.sum() > folds[k - 1][0].sum()  # la fenêtre d'entraînement s'agrandit
            assert time[val].min() > time[folds[k - 1][1]].max()  # validations successives, sans recouvrement
    assert time[folds[-1][1]].max() == time.max()  # le dernier pli va jusqu'au bout de la période
