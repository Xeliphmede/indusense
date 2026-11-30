"""Construction du gold d'un batch : `silver.telemetry` + cibles de panne calculées sur `silver.releves_incidents`.

- Le batch est le dernier typé avec succès en silver (registre `silver._cast_run`), ou celui demandé.
- Une ligne gold par ligne de silver.telemetry du batch, avec `_silver_id` (= `silver.telemetry._bronze_id`) et
  `_batch_id` ; les incidents sont ceux du même batch.
- Fin des données (`end`) : dernier `timestamp` de la télémétrie du batch ; au-delà, la cible est NULL (labels.py).
- Découpage chronologique (`split`), puis standardisation des mesures ajustée sur les seules lignes train
  (scaling.py) ; les paramètres sont consignés dans `gold._scaler`. Seule la version standardisée des mesures est
  écrite : les valeurs d'origine restent en silver.
- Variables explicatives calculées sur le passé de chaque ligne : historique des incidents du batch et tendances des
  mesures standardisées (features.py).
- Le calcul lui-même est fait sans accès à la base (dataset.py) ; ce module lit le silver et écrit le gold.
- Une transaction : les lignes gold et les paramètres déjà issus de ce batch sont remplacés (reconstruire ne crée
  pas de doublon).
"""

import logging
import uuid
from dataclasses import dataclass, field
from datetime import UTC, datetime

from sqlalchemy import Engine, delete, func, insert, select, text

from indusense.gold.dataset import gold_records
from indusense.gold.features import outlier_column
from indusense.gold.labels import HORIZONS, incident_time
from indusense.gold.scaling import OUTLIER_COLUMNS, Scaler
from indusense.gold.schema import SCALER_TABLE, SCHEMA, SOURCE_CONTRACT, TABLE, build_metadata, target_column
from indusense.gold.split import GAP, SPLITS, TRAIN_END
from indusense.silver.schema import REGISTRY_TABLE as SILVER_REGISTRY
from indusense.silver.schema import SCHEMA as SILVER

BATCH_SIZE = 5_000
INCIDENTS_TABLE = f"{SILVER}.releves_incidents"

logger = logging.getLogger("indusense.gold")


class SilverNotReady(Exception):
    """Aucun batch typé avec succès en silver, ou le batch demandé ne l'est pas : rien n'est construit."""


@dataclass
class GoldResult:
    batch_id: uuid.UUID
    target_table: str
    rows_inserted: int = 0
    positives: dict[int, int] = field(default_factory=dict)  # horizon -> lignes à 1
    unknown: dict[int, int] = field(default_factory=dict)  # horizon -> lignes à NULL (fenêtre hors des données)
    end: datetime | None = None  # fin des données : dernier timestamp de télémétrie du batch
    splits: dict[str, int] = field(default_factory=dict)  # train / gap / validation / test -> lignes
    outliers: dict[str, int] = field(default_factory=dict)  # colonne <capteur>_outlier -> lignes à 1
    scalers: list[Scaler] = field(default_factory=list)  # z-score de chaque colonne, ajusté sur train


def silver_batch(conn, metadata, batch_id: uuid.UUID | None) -> uuid.UUID:
    """Le batch demandé s'il est typé avec succès en silver pour tous les contrats, sinon le dernier qui l'est."""
    registry = metadata.tables[f"{SILVER}.{SILVER_REGISTRY}"]
    succeeded = (select(registry.c.batch_id, func.max(registry.c.started_at).label("started_at"))
                 .group_by(registry.c.run_id, registry.c.batch_id)
                 .having(func.bool_and(registry.c.status == "SUCCESS")))
    if batch_id is not None:
        succeeded = succeeded.where(registry.c.batch_id == batch_id)
    found = conn.execute(succeeded.order_by(text("started_at DESC")).limit(1)).scalar()
    if found is None:
        raise SilverNotReady(f"silver batch {batch_id} is not cast successfully" if batch_id
                             else "no batch is cast successfully in silver")
    return found


def build_gold(contracts: dict[str, dict], engine: Engine, batch_id: uuid.UUID | None = None,
               batch_size: int = BATCH_SIZE) -> GoldResult:
    """Construit les lignes gold du batch `batch_id` (défaut : dernier batch silver réussi) et les retourne comptées."""
    metadata = build_metadata(contracts)
    contract = contracts[SOURCE_CONTRACT]
    source = metadata.tables[f"{SILVER}.{contract['target']['table']}"]
    incidents_table = metadata.tables[INCIDENTS_TABLE]
    target = metadata.tables[f"{SCHEMA}.{TABLE}"]
    scaler_table = metadata.tables[f"{SCHEMA}.{SCALER_TABLE}"]
    columns = [e["target_name"] for e in contract["columns"]]

    with engine.connect() as conn:
        batch_id = silver_batch(conn, metadata, uuid.UUID(str(batch_id)) if batch_id else None)
        declared = [(machine, incident_time(day, clock), severity) for machine, day, clock, severity in conn.execute(
            select(incidents_table.c.machine_id, incidents_table.c.date, incidents_table.c.time,
                   incidents_table.c.severity).where(incidents_table.c._batch_id == batch_id))]
        rows = conn.execute(select(source.c._bronze_id, source.c._batch_id, *(source.c[c] for c in columns))
                            .where(source.c._batch_id == batch_id)).mappings().all()
    if not rows:
        raise SilverNotReady(f"silver batch {batch_id} has no telemetry")

    data = gold_records(rows, declared)
    built_at = datetime.now(UTC)
    records = [record | {"_built_at": built_at} for record in data.records]
    result = GoldResult(batch_id=batch_id, target_table=f"{SCHEMA}.{TABLE}", end=data.end, scalers=data.scalers,
                        positives={h: sum(r[target_column(h)] == 1 for r in records) for h in HORIZONS},
                        unknown={h: sum(r[target_column(h)] is None for r in records) for h in HORIZONS},
                        splits={name: sum(r["split"] == name for r in records) for name in SPLITS},
                        outliers={c: sum(r[c] == 1 for r in records) for c in map(outlier_column, OUTLIER_COLUMNS)})

    with engine.begin() as conn:
        conn.execute(delete(target).where(target.c._batch_id == batch_id))
        conn.execute(delete(scaler_table).where(scaler_table.c.batch_id == batch_id))
        conn.execute(insert(scaler_table), [
            {"batch_id": batch_id, "column_name": s.column, "mean": s.mean, "std": s.std, "train_rows": s.rows,
             "train_end": TRAIN_END - GAP, "outlier_low": s.low, "outlier_high": s.high,
             "fitted_at": built_at} for s in result.scalers])
        for start in range(0, len(records), batch_size):
            chunk = records[start:start + batch_size]
            conn.execute(insert(target), chunk)
            result.rows_inserted += len(chunk)
    with engine.begin() as conn:
        conn.execute(text(f"ANALYZE {result.target_table}"))
    logger.info("gold : %s, %d ligne(s) du batch %s, cibles à 1 : %s", result.target_table, result.rows_inserted,
                batch_id, ", ".join(f"{h} h = {n}" for h, n in result.positives.items()))
    return result
