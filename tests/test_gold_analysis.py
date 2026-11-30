"""Indicateurs d'analyse du gold (gold.ipynb)."""

import math

import pandas as pd

from indusense.gold.analysis import auc, column_groups, null_summary, strong_pairs
from indusense.gold.features import FEATURE_COLUMNS


def test_auc():
    target = pd.Series([0, 0, 1, 1])
    assert auc(pd.Series([1.0, 2.0, 3.0, 4.0]), target) == 1.0  # séparation parfaite
    assert auc(pd.Series([4.0, 3.0, 2.0, 1.0]), target) == 0.0  # parfaite, en sens inverse
    assert auc(pd.Series([1.0, 1.0, 1.0, 1.0]), target) == 0.5  # aucun signal
    assert auc(pd.Series([1.0, None, 3.0, 2.0]), pd.Series([0, 1, 1, None])) == 1.0  # NULL ignorés
    assert math.isnan(auc(pd.Series([1.0, 2.0]), pd.Series([0, 0])))


def test_strong_pairs_lists_each_pair_once():
    corr = pd.DataFrame([[1.0, 0.95, -0.92], [0.95, 1.0, 0.1], [-0.92, 0.1, 1.0]], index=list("abc"),
                        columns=list("abc"))
    pairs = strong_pairs(corr)
    assert pairs.values.tolist() == [["a", "b", 0.95], ["a", "c", -0.92]]


def test_column_groups_cover_every_numeric_gold_column():
    frame = pd.DataFrame(columns=["machine_id", "temperature_c_scaled", "temperature_outlier"])
    groups = column_groups(frame)
    assert groups["Mesures"] == ["temperature_c_scaled"] and groups["Aberrantes"] == ["temperature_outlier"]
    assert sorted(c for g in list(groups)[2:-1] for c in groups[g]) == sorted(FEATURE_COLUMNS)
    assert groups["Cibles"] == ["target_failure_6h", "target_failure_12h", "target_failure_18h", "target_failure_24h"]


def test_null_summary_separates_the_warmup():
    frame = pd.DataFrame({"machine_id": ["M"] * 4, "timestamp": pd.date_range("2025-06-01", periods=4, freq="h"),
                          "x": [None, 1.0, None, None]})
    assert null_summary(frame, ["x"], warmup_hours=2).values.tolist() == [["x", 3, 1, 2]]
