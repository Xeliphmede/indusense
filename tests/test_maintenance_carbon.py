"""Mesures CodeCarbon de `indusense.maintenance.carbon`, sans lancer de tracker."""

import pytest

from indusense.maintenance.carbon import detail, measure, stage_table

RUN = {"duration_s": 2.0, "energy_kwh": 0.003, "co2_g": 0.15, "cpu_energy_kwh": 0.002, "ram_energy_kwh": 0.001,
       "cpu_power_w": 40.0}


def test_detail_converts_to_readable_units():
    row = detail(RUN)
    assert row["énergie (Wh)"] == pytest.approx(3.0)
    assert row["dont CPU (Wh)"] + row["dont RAM (Wh)"] == pytest.approx(row["énergie (Wh)"])
    assert (row["durée (s)"], row["CO₂ (g)"], row["puissance CPU (W)"]) == (2.0, 0.15, 40.0)


def test_stage_table_keeps_duration_energy_and_co2():
    table = stage_table({"entraînement": RUN}, perf={"entraînement": 0.58})
    assert list(table.columns) == ["durée (s)", "énergie (kWh)", "CO₂ (gCO₂eq)", "PR-AUC validation"]


def test_disabled_measure_only_times_the_block():
    with measure("bloc", enabled=False) as result:
        pass
    assert set(result) == {"duration_s"}
    assert list(stage_table({"bloc": result}).columns) == ["durée (s)"]
