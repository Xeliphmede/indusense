"""Test anti-fuite du gold : aucune variable ne dépend du futur.

Principe : on recalcule le gold sur les données coupées à une date C (télémétrie et incidents d'instant <= C), avec
les mêmes scalers. Pour toute ligne d'instant <= C :

- chaque variable (mesures standardisées, historique des incidents, tendances) doit être identique : si elle
  changeait, c'est qu'elle utilisait des données postérieures à C ;
- chaque cible connue doit être identique, et une cible dont la fenêtre dépasse C doit être NULL (jamais un 0
  inventé).

Le scaler, lui, est ajusté sur les seules lignes train : modifier la validation et le test ne doit pas le changer.
"""

import math
import random
from datetime import timedelta

import pytest

from indusense.gold.dataset import gold_records
from indusense.gold.features import FEATURE_COLUMNS
from indusense.gold.labels import HORIZONS, MEASURE_SPAN
from indusense.gold.schema import target_column
from indusense.gold.split import TRAIN_END, VALIDATION_END

H = timedelta(hours=1)
START = TRAIN_END - timedelta(days=20)
HOURS = int((VALIDATION_END + timedelta(days=10) - START) / H)  # traverse les deux coupures
MEASURES = {"temperature_c": (48, 5), "pressure_bar": (200, 2), "voltage_mean_v": (227, 2),
            "rotation_mean_rpm": (1590, 45), "pieces_produced": (50, 25)}
TARGETS = [target_column(h) for h in HORIZONS]
VARIABLES = ([f"{c}_scaled" for c in MEASURES] + ["temperature_outlier", "pressure_outlier", "voltage_outlier",
             "rotation_outlier"] + FEATURE_COLUMNS + ["split", "_silver_id"])


def synthetic_batch(seed: int = 7) -> tuple[list[dict], list[tuple]]:
    """3 machines, une mesure par heure (avec des NULL), des incidents en séries, sur 50 jours."""
    rng = random.Random(seed)
    rows, incidents = [], []
    for m, machine in enumerate(("M-01", "M-02", "M-03")):
        for i in range(HOURS):
            at = START + i * H
            row = {"_bronze_id": m * HOURS + i, "_batch_id": None, "machine_id": machine, "timestamp": at}
            for column, (mean, std) in MEASURES.items():
                row[column] = None if rng.random() < 0.03 else rng.gauss(mean, std)
            row["pieces_produced"] = row["pieces_produced"] and max(0, round(row["pieces_produced"]))
            rows.append(row)
            if rng.random() < 0.02:
                incidents.append((machine, at + timedelta(minutes=rng.randrange(60)), rng.randint(1, 5)))
    return rows, incidents


def same(a, b) -> bool:
    if isinstance(a, float) and isinstance(b, float):
        return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-9)
    return a == b


ROWS, INCIDENTS = synthetic_batch()
# coupures : autour des deux dates de découpage, et une minute avant des incidents (une variable qui lirait ne
# serait-ce qu'une heure d'avance changerait alors pour les dernières lignes avant la coupure)
CUTS = [TRAIN_END - timedelta(days=3, hours=5), TRAIN_END - H, TRAIN_END + timedelta(days=9),
        VALIDATION_END - timedelta(hours=13), VALIDATION_END + timedelta(days=4, minutes=30)]
CUTS += [at - timedelta(minutes=1) for _, at, _ in sorted(INCIDENTS, key=lambda i: i[1])[5::12]]


@pytest.fixture(scope="module")
def batch():
    return ROWS, INCIDENTS, gold_records(ROWS, INCIDENTS)


@pytest.mark.parametrize("cut", CUTS, ids=lambda cut: f"{cut:%Y-%m-%d_%H:%M}")
def test_nothing_before_a_cut_depends_on_what_follows_it(batch, cut):
    rows, incidents, full = batch
    past = gold_records([r for r in rows if r["timestamp"] <= cut], [i for i in incidents if i[1] <= cut],
                        scalers=full.scalers)
    by_id = {r["_silver_id"]: r for r in full.records}
    assert past.records
    for record in past.records:
        reference = by_id[record["_silver_id"]]
        leaks = [c for c in VARIABLES if not same(record[c], reference[c])]
        assert not leaks, f"{record['machine_id']} {record['timestamp']} : {leaks} dépendent de l'après {cut}"
        for hours, column in zip(HORIZONS, TARGETS):
            if record["timestamp"] + MEASURE_SPAN + hours * H > cut:
                assert record[column] is None  # fenêtre non observée : inconnue, pas 0
            else:
                assert record[column] == reference[column]


def test_scaler_ignores_validation_and_test(batch):
    rows, incidents, full = batch
    shifted = [r | {c: r[c] * 3 + 100 if r[c] is not None and r["timestamp"] >= TRAIN_END else r[c]
                    for c in MEASURES} for r in rows]
    assert gold_records(shifted, incidents).scalers == full.scalers


def test_gap_rows_are_never_fitted(batch):
    rows, incidents, full = batch
    gap = [r for r, g in zip(sorted(rows, key=lambda r: (r["machine_id"], r["timestamp"])), full.records)
           if g["split"] == "gap"]
    assert gap and len(gap) == 3 * 2 * 25  # 3 machines, 2 coupures, 25 h
    changed = {id(r) for r in gap}
    shifted = [r | {c: r[c] * 3 + 100 for c in MEASURES if r[c] is not None} if id(r) in changed else r for r in rows]
    assert gold_records(shifted, incidents).scalers == full.scalers
