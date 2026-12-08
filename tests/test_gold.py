"""Gold : cibles de panne à h heures (incidents de releves_incidents), découpage chronologique, standardisation et
schéma de gold.ml_classification_features."""

from datetime import UTC, date, datetime, time, timedelta

import pytest
from sqlalchemy import Integer

from indusense.gold.labels import failure_labels, incident_time, incidents_by_machine
from indusense.gold.features import FEATURE_COLUMNS, outlier_column
from indusense.gold.scaling import OUTLIER_COLUMNS, SCALED_COLUMNS, fit_scaler, scaled_column
from indusense.gold.labels import HORIZONS, MEASURE_SPAN
from indusense.gold.schema import TECHNICAL_COLUMNS, build_metadata, target_column
from indusense.gold.split import GAP, TRAIN_END, VALIDATION_END, split_of

T = datetime(2025, 6, 1, 10, tzinfo=UTC)
END = datetime(2025, 6, 30, tzinfo=UTC)


def labels(*hours_after, machine="M", at=T, end=END):
    incidents = incidents_by_machine((machine, at + timedelta(hours=h)) for h in hours_after)
    return failure_labels("M", at, incidents, end, HORIZONS)


def test_incident_time_is_labelled_utc_without_conversion():
    assert incident_time(date(2025, 6, 1), time(5, 42)) == datetime(2025, 6, 1, 5, 42, tzinfo=UTC)


def test_no_incident_gives_zero_everywhere():
    assert labels() == {6: 0, 12: 0, 18: 0, 24: 0}


def test_incident_counts_for_every_horizon_that_reaches_it():
    assert labels(8) == {6: 0, 12: 1, 18: 1, 24: 1}
    assert labels(1.5) == {6: 1, 12: 1, 18: 1, 24: 1}


def test_incident_during_the_measured_hour_is_not_a_target():
    """ADR-005 : la mesure de t couvre [t, t + 1 h[ ; un incident pendant cette heure y est déjà visible."""
    assert MEASURE_SPAN == timedelta(hours=1)
    assert labels(0) == {6: 0, 12: 0, 18: 0, 24: 0}  # incident à t
    assert labels(0.5) == {6: 0, 12: 0, 18: 0, 24: 0}  # pendant l'heure mesurée
    assert labels(1) == {6: 0, 12: 0, 18: 0, 24: 0}  # à la fin de l'heure mesurée : borne exclue


def test_window_starts_after_the_measured_hour_and_includes_its_end():
    assert labels(7) == {6: 1, 12: 1, 18: 1, 24: 1}  # t + 1 h + 6 h : compris
    assert labels(25) == {6: 0, 12: 0, 18: 0, 24: 1}  # t + 1 h + 24 h : compris
    assert labels(-1, 25.5) == {6: 0, 12: 0, 18: 0, 24: 0}  # avant t, après t + 25 h


def test_other_machines_are_ignored():
    assert labels(1, machine="OTHER") == {6: 0, 12: 0, 18: 0, 24: 0}


def test_window_beyond_the_end_of_data_is_unknown():
    assert labels(end=T + timedelta(hours=13)) == {6: 0, 12: 0, 18: None, 24: None}
    assert labels(3, end=T + timedelta(hours=13)) == {6: 1, 12: 1, 18: None, 24: None}
    assert labels(end=T + timedelta(hours=12)) == {6: 0, 12: None, 18: None, 24: None}  # t + 13 h non observé


def test_gold_table_keeps_telemetry_targets_and_lineage(contracts):
    metadata = build_metadata(contracts)
    table = metadata.tables["gold.ml_classification_features"]
    assert table.c.keys() == (["machine_id", "timestamp", "split"]
                              + [scaled_column(c) for c in SCALED_COLUMNS]
                              + ["temperature_outlier", "pressure_outlier", "voltage_outlier", "rotation_outlier"]
                              + FEATURE_COLUMNS
                              + [target_column(h) for h in HORIZONS] + TECHNICAL_COLUMNS)
    assert [scaled_column(c) for c in SCALED_COLUMNS] == ["temperature_c_scaled", "pressure_bar_scaled",
                                                          "voltage_mean_v_scaled", "rotation_mean_rpm_scaled",
                                                          "pieces_produced_scaled"]
    assert [target_column(h) for h in HORIZONS] == ["target_failure_6h", "target_failure_12h", "target_failure_18h",
                                                    "target_failure_24h"]
    assert all(type(table.c[target_column(h)].type) is Integer for h in HORIZONS)
    assert [c.name for c in table.primary_key] == ["_silver_id"]
    [fk] = table.c._silver_id.foreign_keys
    assert fk.column is metadata.tables["silver.telemetry"].c._bronze_id
    assert table.c._batch_id.nullable is False
    assert "gold._scaler" in metadata.tables


def test_scaler_is_a_z_score_fitted_on_the_given_values():
    scaler = fit_scaler("x", [1.0, None, 3.0])  # NULL ignoré : moyenne 2, écart-type de population 1
    assert (scaler.mean, scaler.std, scaler.rows) == (2.0, 1.0, 2)
    assert [scaler.transform(v) for v in (1.0, 2.0, 5.0, None)] == [-1.0, 0.0, 3.0, None]


def test_constant_or_empty_column_cannot_be_scaled():
    with pytest.raises(ValueError, match="constant"):
        fit_scaler("x", [4.0, 4.0])
    with pytest.raises(ValueError, match="no train value"):
        fit_scaler("x", [None])


def test_split_is_chronological_with_a_gap_before_each_cut():
    second = timedelta(seconds=1)
    assert GAP == timedelta(hours=25)  # fin de la plus longue fenêtre cible : 1 h mesurée + 24 h
    assert split_of(TRAIN_END - GAP - second) == "train"
    assert split_of(TRAIN_END - GAP) == split_of(TRAIN_END - second) == "gap"
    assert split_of(TRAIN_END) == split_of(VALIDATION_END - GAP - second) == "validation"
    assert split_of(VALIDATION_END - GAP) == split_of(VALIDATION_END - second) == "gap"
    assert split_of(VALIDATION_END) == "test"


def test_no_train_target_looks_past_the_cut():
    last_train = TRAIN_END - GAP - timedelta(hours=1)  # dernière heure train (télémétrie horaire)
    assert split_of(last_train) == "train"
    assert last_train + MEASURE_SPAN + timedelta(hours=max(HORIZONS)) < TRAIN_END


def test_outlier_bounds_are_tukey_extremes_of_the_train_values():
    scaler = fit_scaler("pressure_bar", [1.0, 2.0, 3.0, 4.0, 5.0, None])  # Q1 = 2, Q3 = 4, IQR = 2
    assert (scaler.low, scaler.high) == (2.0 - 3 * 2, 4.0 + 3 * 2)
    assert [scaler.is_outlier(v) for v in (-4.0, -4.1, 10.0, 10.1, None)] == [0, 1, 0, 1, None]


def test_only_sensor_measures_get_outlier_bounds():
    assert [outlier_column(c) for c in OUTLIER_COLUMNS] == ["temperature_outlier", "pressure_outlier",
                                                            "voltage_outlier", "rotation_outlier"]
    assert fit_scaler("pieces_produced", [1, 2, 3]).low is None
