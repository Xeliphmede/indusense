"""Cible sans fuite et validation croisée temporelle de `indusense.maintenance.data`, sur de petites séries construites à la main."""

import numpy as np
import pandas as pd

from indusense.maintenance.data import (SENSORS, check_gold, enriched_features, feature_columns, incident_between,
                                         time_series_folds)
from indusense.maintenance.evaluate import LEAD_MAX


def test_feature_columns_exclude_leakage_labels_and_identifiers():
    df = pd.DataFrame(columns=["machine_id_std", "window_start", "window_end", "split_set", "temp_mean_1h",
                               "future_incident_count_24h", "label_failure_next_24h", "incident_count_1h"])
    assert feature_columns(df) == ["temp_mean_1h", "incident_count_1h"]


def test_target_excludes_current_window_and_stays_within_machine(machines):
    df = machines({"A": [10], "B": []}, hours=30)
    y = incident_between(df, 1, 3)
    a = y[df["machine_id_std"] == "A"].to_numpy()
    assert list(np.flatnonzero(a == 1)) == [7, 8, 9]  # 1 à 3 h avant la panne, pas la fenêtre de la panne
    assert np.isnan(a[-3:]).all()  # fenêtre au-delà des données : cible inconnue, pas 0
    b = y[df["machine_id_std"] == "B"].to_numpy()
    assert np.nansum(b) == 0  # la panne de A ne déborde pas sur B


def test_time_series_folds_train_before_validation_with_gap(machines):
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


def test_enriched_features_only_look_at_the_past():
    rng = np.random.default_rng(0)
    hours = 400
    df = pd.DataFrame({"machine_id_std": "A", "incident_count_1h": (rng.random(hours) < 0.02).astype(float)})
    for sensor in SENSORS:
        df[f"{sensor}_mean_1h"] = rng.normal(0, 1, hours)
        df[f"{sensor}_mean_24h"] = df[f"{sensor}_mean_1h"].rolling(24, min_periods=1).mean()
        df[f"{sensor}_std_24h"] = df[f"{sensor}_mean_1h"].rolling(24, min_periods=2).std()
    features = enriched_features(df)
    assert features.shape == (hours, 4 * len(SENSORS) + 1)
    assert not np.isinf(features.to_numpy()).any()
    changed = df.copy()
    changed.iloc[300:, 1:] += 100  # le futur change, le passé non
    pd.testing.assert_frame_equal(enriched_features(changed).iloc[:300], features.iloc[:300])


def _gold() -> pd.DataFrame:
    """Deux machines, 30 heures sans trou, trois parties qui se suivent."""
    hours = pd.date_range("2026-01-01", periods=30, freq="h")
    return pd.concat([pd.DataFrame({"machine_id_std": m, "window_start": hours, "incident_count_1h": 0,
                                    "split_set": ["train"] * 15 + ["validation"] * 8 + ["test"] * 7})
                      for m in ("A", "B")], ignore_index=True)


def test_check_gold_accepts_a_clean_gold():
    assert check_gold(_gold()) == []


def test_check_gold_reports_what_would_silently_break_the_target():
    gold = _gold()
    assert check_gold(gold.drop(index=5)) == ["1 trou(s) dans les heures des machines"]
    assert check_gold(pd.concat([gold, gold.iloc[[3]]]).sort_values(["machine_id_std", "window_start"])) == [
        "1 heure(s) en double pour une même machine"]
    assert check_gold(gold.drop(columns="split_set")) == ["colonnes absentes : split_set"]
    assert check_gold(gold[gold["split_set"] != "test"]) == ["parties absentes de split_set : test"]
    late = gold.assign(split_set=gold["split_set"].where(gold.index != 25, "train"))
    assert "validation commence avant la fin de train" in check_gold(late)
