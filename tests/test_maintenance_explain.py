"""Regroupement des contributions SHAP par famille de `indusense.maintenance.explain`."""

import numpy as np
import pandas as pd
import pytest

from indusense.maintenance.explain import (alert_type, by_family, concentration, explain_alerts, feature_family,
                                           feature_reasons, permutation_by_family, reasons, top_features)


@pytest.mark.parametrize("feature, family", [
    ("temp_mean_12h", "température"),
    ("voltage_max_24h", "tension"),
    ("capacity_utilization_pct", "production"),
    ("type_surchauffe", "incidents passés"),  # un type d'incident, pas la température
    ("hours_since_last_incident", "incidents passés"),
    ("days_since_last_maintenance", "maintenance"),
])
def test_feature_family(feature, family):
    assert feature_family(feature) == family


def test_unknown_feature_is_an_error():
    with pytest.raises(ValueError, match="humidity_mean_1h"):
        feature_family("humidity_mean_1h")


def test_by_family_sums_twins_and_keeps_rows():
    contributions = pd.DataFrame({"voltage_mean_1h": [0.1, 0.0], "temp_mean_6h": [0.5, -0.2],
                                  "temp_mean_12h": [-0.3, 0.4]}, index=["a", "b"])
    summed = by_family(contributions)
    assert list(summed.columns) == ["température", "tension"]  # ordre de FAMILIES, pas celui des colonnes
    assert summed.loc["a", "température"] == pytest.approx(0.2)
    assert summed.loc["b", "température"] == pytest.approx(0.2)
    assert list(summed.index) == ["a", "b"]


def test_reasons_keep_only_what_pushes_towards_the_alert():
    contributions = pd.Series({"température": 0.8, "tension": -0.5, "pression": 0.1, "rotation": 0.3})
    assert reasons(contributions, n=2) == "température (+0.80), rotation (+0.30)"
    assert reasons(-contributions.abs()) == "aucune"


def test_top_features_rank_by_mean_impact_and_give_direction():
    X = pd.DataFrame({"temp_mean_1h": [1.0, 2.0, 3.0, 4.0], "voltage_mean_1h": [4.0, 3.0, 2.0, 1.0],
                      "pressure_mean_1h": [0.0, 1.0, 0.0, 1.0]})
    contrib = pd.DataFrame({"temp_mean_1h": [-2.0, -1.0, 1.0, 2.0], "voltage_mean_1h": [-0.6, -0.2, 0.2, 0.6],
                            "pressure_mean_1h": [0.01, -0.01, 0.01, -0.01]})
    top = top_features(contrib, X, n=2)
    assert list(top.index) == ["temp_mean_1h", "voltage_mean_1h"]
    assert top["impact moyen"].tolist() == pytest.approx([1.5, 0.4])
    assert top["effet d'une hausse"].tolist() == ["augmente le risque", "diminue le risque"]
    assert top["part de l'impact"].sum() == pytest.approx(1.9 / 1.91)


def test_direction_ignores_missing_values_and_reports_them_apart():
    """Gravité du dernier incident : absente sans incident (contribution négative), et parmi les heures avec
    incident, une gravité haute fait baisser le score."""
    X = pd.DataFrame({"incident_max_severity_prev_24h": [None, None, 2.0, 3.0, 4.0, 5.0]})
    contrib = pd.DataFrame({"incident_max_severity_prev_24h": [-0.3, -0.3, 1.6, 1.0, -0.5, -0.4]})
    row = top_features(contrib, X, n=1).iloc[0]
    assert row["effet d'une hausse"] == "diminue le risque"
    assert row["part absente"] == pytest.approx(1 / 3)
    assert row["contribution si absente"] == pytest.approx(-0.3)


def test_alert_type_and_readable_reasons():
    contrib = pd.DataFrame({"incident_count_prev_24h": [2.1, 0.1], "pressure_mean_1h": [0.4, 0.6],
                            "temp_mean_24h": [-0.2, 0.3], "days_since_last_maintenance": [-0.1, 0.0]},
                           index=["a", "b"])
    X = pd.DataFrame({"incident_count_prev_24h": [2.0, 0.0], "pressure_mean_1h": [183.28, None],
                      "temp_mean_24h": [52.3, 49.0], "days_since_last_maintenance": [0.08, 3.0]}, index=["a", "b"])
    assert alert_type(by_family(contrib).loc["a"]) == "rechute"
    assert alert_type(by_family(contrib).loc["b"]) == "capteur"
    assert feature_reasons(contrib.loc["a"], X.loc["a"], n=2) == "incident_count_prev_24h = 2 ; pressure_mean_1h = 183.3"
    assert feature_reasons(contrib.loc["b"], X.loc["b"], n=1) == "pressure_mean_1h = absente"

    alerts = explain_alerts(pd.Series([0.9, 0.2], index=["a", "b"]), contrib, X, threshold=0.5)
    assert list(alerts.index) == ["a"]
    assert alerts.loc["a", "type"] == "rechute"
    assert alerts.loc["a", "familles"] == "incidents passés, pression"


def test_concentration_counts_features_needed_for_80_percent():
    contrib = pd.DataFrame({f"temp_mean_{i}h": [v] for i, v in enumerate([70, 10, 10, 5, 3, 2])})
    assert concentration(contrib, top=2) == {"top2_share": pytest.approx(0.8), "features_for_80pct": 2,
                                             "n_features": 6}


class OnlyA:
    """Modèle factice dont le score ne dépend que de la colonne `a`."""

    def predict_proba(self, X):
        p = 1 / (1 + np.exp(-X["a"].to_numpy()))
        return np.c_[1 - p, p]


def test_permutation_by_family_only_hurts_the_family_the_model_uses():
    rng = np.random.default_rng(0)
    X = pd.DataFrame({"a": rng.normal(size=500), "b": rng.normal(size=500), "c": rng.normal(size=500)})
    y = (X["a"] > 0).astype(int)
    drops = permutation_by_family(OnlyA(), X, y, {"famille a": ["a", "b"], "famille c": ["c"]}, n_repeats=3)
    assert list(drops.columns) == ["mean", "std"]
    assert drops.loc["famille a", "mean"] > 0.3
    assert drops.loc["famille c", "mean"] == 0
