"""Calcul des lignes gold d'un batch, sans accès à la base : cibles, découpage, standardisation, valeurs
aberrantes, variables.

`gold_records` prend les lignes de silver.telemetry et les incidents du batch et retourne les enregistrements à
écrire. Pure, elle est aussi utilisée par le test anti-fuite (`tests/test_gold_leakage.py`) : recalculée sur des
données coupées à une date, elle doit donner les mêmes variables pour toutes les lignes antérieures.
"""

import math
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime

import pandas as pd

from indusense.gold.features import incident_features, incident_history, machine_sensor_features, outlier_column
from indusense.gold.labels import HORIZONS, failure_labels, incidents_by_machine
from indusense.gold.scaling import SCALED_COLUMNS, Scaler, fit_scaler, scaled_column
from indusense.gold.schema import target_column
from indusense.gold.split import split_of


@dataclass
class GoldData:
    records: list[dict]  # une ligne gold par ligne de télémétrie, triées par machine puis timestamp
    scalers: list[Scaler]  # z-score et bornes des valeurs aberrantes de chaque mesure, ajustés sur les lignes train
    end: datetime  # fin des données : dernier timestamp de télémétrie


def add_features(records: list[dict], history: dict) -> None:
    """Ajoute à chaque enregistrement (trié par machine puis timestamp) ses variables calculées sur le passé."""
    frame = pd.DataFrame({"machine_id": [r["machine_id"] for r in records],
                          "timestamp": pd.to_datetime([r["timestamp"] for r in records], utc=True),
                          **{c: [r[c] for r in records] for c in records[0] if c.endswith("_scaled")}})
    sensors = []
    for _, rows in frame.groupby("machine_id", sort=False):
        features = machine_sensor_features(rows.set_index("timestamp"))
        features.index = rows.index
        sensors.append(features)
    sensors = pd.concat(sensors).sort_index()
    starts = {}
    for record, values in zip(records, sensors.to_dict("records"), strict=True):
        start = starts.setdefault(record["machine_id"], record["timestamp"])  # première heure de la machine
        record |= incident_features(record["machine_id"], record["timestamp"], start, history)
        record |= {name: None if math.isnan(value) else value for name, value in values.items()}


def gold_records(rows: Iterable[dict], declared: list[tuple[str, datetime, int]],
                 scalers: list[Scaler] | None = None) -> GoldData:
    """Lignes gold à partir des lignes de silver.telemetry (mappings avec `_bronze_id`, `_batch_id` et les colonnes
    du contrat) et des incidents déclarés `(machine, instant, gravité)`. Les scalers sont ajustés sur les lignes
    train, sauf s'ils sont fournis."""
    rows = sorted(rows, key=lambda r: (r["machine_id"], r["timestamp"]))
    if not rows:
        raise ValueError("no telemetry row")
    end = max(row["timestamp"] for row in rows)
    incidents = incidents_by_machine((machine, at) for machine, at, _ in declared)
    records = []
    for row in rows:
        labels = failure_labels(row["machine_id"], row["timestamp"], incidents, end, HORIZONS)
        records.append({c: v for c, v in row.items() if not c.startswith("_")}
                       | {"split": split_of(row["timestamp"])}
                       | {target_column(h): v for h, v in labels.items()}
                       | {"_silver_id": row["_bronze_id"], "_batch_id": row["_batch_id"]})
    if scalers is None:
        scalers = [fit_scaler(c, (r[c] for r in records if r["split"] == "train")) for c in SCALED_COLUMNS]
    for record in records:
        for scaler in scalers:
            value = record.pop(scaler.column)
            record[scaled_column(scaler.column)] = scaler.transform(value)
            if scaler.low is not None:
                record[outlier_column(scaler.column)] = scaler.is_outlier(value)
    add_features(records, incident_history(declared))
    return GoldData(records, scalers, end)
