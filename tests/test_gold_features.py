"""Variables du gold calculées sur le passé : historique des incidents, tendances des capteurs, règle NULL."""

import math
from datetime import UTC, datetime, timedelta

import pandas as pd
import pytest

from indusense.gold.features import (FEATURE_COLUMNS, INCIDENT_FEATURES, incident_features, incident_history,
                                     machine_sensor_features, sensor_features)

START = datetime(2025, 6, 1, tzinfo=UTC)
H = timedelta(hours=1)
HISTORY = incident_history([("M", START + 10 * H, 2), ("M", START + 200 * H, 4), ("M", START + 205 * H, 3),
                            ("N", START + 1 * H, 5)])


def features_at(hours: float, machine: str = "M") -> dict:
    return incident_features(machine, START + hours * H, START, HISTORY)


def test_feature_columns():
    assert len(FEATURE_COLUMNS) == len(INCIDENT_FEATURES) + 4 * 6 - 1
    assert sensor_features().keys() >= {"pressure_mean_6h", "temperature_std_24h", "voltage_delta_24h",
                                        "rotation_slope_6h"}


def test_redundant_features_are_not_kept():
    # min et max redondants avec la moyenne, voltage_mean_6h avec voltage_mean_v_scaled (docs/feature_selection.md)
    assert not [c for c in FEATURE_COLUMNS if "_min_" in c or "_max_" in c]
    assert "voltage_mean_6h" not in FEATURE_COLUMNS and "voltage_mean_24h" in FEATURE_COLUMNS


def test_no_incident_yet_is_unknown_not_zero():
    assert features_at(5) == {"hours_since_last_incident": None, "incidents_24h": None, "incidents_7d": None,
                              "last_incident_severity": None, "max_severity_7d": None}


def test_incident_history_uses_only_the_past_and_includes_t():
    assert features_at(205) == {"hours_since_last_incident": 0.0, "incidents_24h": 2, "incidents_7d": 2,
                                "last_incident_severity": 3, "max_severity_7d": 4}
    assert features_at(204.5)["incidents_24h"] == 1  # l'incident de 205 h est dans le futur


def test_windows_before_the_start_of_data_are_unknown():
    at_30h = features_at(30)  # 24 h couvertes (incident de 10 h compté), 7 j non
    assert (at_30h["incidents_24h"], at_30h["incidents_7d"], at_30h["max_severity_7d"]) == (1, None, None)
    assert features_at(20)["incidents_24h"] is None
    assert at_30h["hours_since_last_incident"] == 20.0 and at_30h["last_incident_severity"] == 2


def test_known_absence_of_incident_is_zero():
    at_190h = features_at(190)  # dernier incident à 10 h : plus de 7 j avant
    assert (at_190h["incidents_24h"], at_190h["incidents_7d"], at_190h["max_severity_7d"]) == (0, 0, 0)


def test_other_machines_are_ignored():
    assert features_at(30, machine="OTHER")["hours_since_last_incident"] is None


def frame(values: list[float | None]) -> pd.DataFrame:
    index = pd.DatetimeIndex([START + i * H for i in range(len(values))], name="timestamp")
    columns = ["temperature_c_scaled", "pressure_bar_scaled", "voltage_mean_v_scaled", "rotation_mean_rpm_scaled"]
    return pd.DataFrame({c: values for c in columns}, index=index, dtype=float)


def test_rolling_statistics_over_the_last_hours():
    result = machine_sensor_features(frame([float(i) for i in range(30)]))
    at = result.iloc[29]  # t = 29 h : 6 dernières heures = 24..29, 24 dernières = 6..29
    assert at.pressure_mean_6h == 26.5
    assert at.pressure_std_6h == pytest.approx(pd.Series(range(24, 30)).std())
    assert at.pressure_mean_24h == 17.5
    assert at.pressure_std_24h == pytest.approx(pd.Series(range(6, 30)).std())
    assert at.pressure_delta_24h == pytest.approx(29 - 16.5)  # 29 moins la moyenne de 5..28
    assert at.pressure_slope_6h == pytest.approx(1.0)


def test_incomplete_history_is_null():
    result = machine_sensor_features(frame([float(i) for i in range(30)]))
    assert math.isnan(result.iloc[4].pressure_mean_6h) and not math.isnan(result.iloc[5].pressure_mean_6h)
    assert math.isnan(result.iloc[22].pressure_mean_24h) and not math.isnan(result.iloc[23].pressure_mean_24h)
    assert math.isnan(result.iloc[23].pressure_delta_24h) and not math.isnan(result.iloc[24].pressure_delta_24h)


def test_missing_measures_are_ignored_and_too_few_values_give_null():
    values = [1.0] * 24 + [None, None, None, None, 2.0, 4.0]
    at = machine_sensor_features(frame(values)).iloc[29]
    assert at.pressure_mean_6h == 3.0 and at.pressure_slope_6h == pytest.approx(2.0)
    only_one = machine_sensor_features(frame([1.0] * 24 + [None] * 5 + [2.0])).iloc[29]
    assert only_one.pressure_mean_6h == 2.0
    assert math.isnan(only_one.pressure_std_6h) and math.isnan(only_one.pressure_slope_6h)
    assert math.isnan(machine_sensor_features(frame([1.0] * 24 + [None] * 6)).iloc[29].pressure_mean_6h)
