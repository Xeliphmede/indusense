"""Regroupement des contributions SHAP par famille de `indusense.maintenance.explain`."""

import pandas as pd
import pytest

from indusense.maintenance.explain import by_family, concentration, feature_family, reasons, top_features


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
    assert top["valeur haute"].tolist() == ["pousse vers la panne", "éloigne de la panne"]
    assert top["part de l'impact"].sum() == pytest.approx(1.9 / 1.91)


def test_concentration_counts_features_needed_for_80_percent():
    contrib = pd.DataFrame({f"temp_mean_{i}h": [v] for i, v in enumerate([70, 10, 10, 5, 3, 2])})
    assert concentration(contrib, top=2) == {"top2_share": pytest.approx(0.8), "features_for_80pct": 2,
                                             "n_features": 6}
