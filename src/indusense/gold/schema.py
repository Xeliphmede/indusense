"""Schéma gold : `gold.ml_classification_features`, une ligne par ligne de `silver.telemetry`.

- `machine_id` et `timestamp`, typés comme en silver (contrat `telemetry`) ;
- `split` : train, gap (zone tampon), validation ou test (découpage chronologique, split.py) ;
- `<mesure>_scaled` : température, pression, tension, rotation et pièces produites standardisées (z-score ajusté
  sur train, scaling.py) ; les valeurs d'origine ne sont pas gardées (elles restent en silver) ;
- `<capteur>_outlier` : 1 si la mesure est une valeur aberrante (bornes de Tukey de la période train), 0 sinon ;
- les variables explicatives calculées sur le passé : historique des incidents et tendances des capteurs
  (features.py) ;
- une cible par horizon de `HORIZONS` : `target_failure_<h>h` = 1 si un incident est déclaré sur la machine dans
  `]timestamp + 1 h, timestamp + 1 h + h]` (après l'heure mesurée, ADR-005), 0 sinon, NULL si la fenêtre dépasse
  la fin des données (labels.py) ;
- la traçabilité : `_silver_id` (clé primaire, clé étrangère vers `silver.telemetry._bronze_id`), `_batch_id`
  (exécution d'ingestion bronze), `_built_at`.

Les paramètres de standardisation de chaque batch sont consignés dans `gold._scaler`.

Retyper un batch en silver supprime ses lignes gold (ON DELETE CASCADE) : il faut reconstruire le gold de ce batch.
"""

from sqlalchemy import (BigInteger, CheckConstraint, Column, DateTime, Double, ForeignKey, Index, Integer, MetaData,
                        PrimaryKeyConstraint, Table, Text, UniqueConstraint, Uuid)

from indusense.gold.features import INCIDENT_FEATURES, outlier_column, sensor_features
from indusense.gold.labels import HORIZONS
from indusense.gold.scaling import OUTLIER_COLUMNS, SCALED_COLUMNS, TUKEY_K, scaled_column
from indusense.gold.split import GAP, SPLITS, TRAIN_END, VALIDATION_END
from indusense.silver import schema as silver

SCHEMA = "gold"
TABLE = "ml_classification_features"
SCALER_TABLE = "_scaler"
SOURCE_CONTRACT = "telemetry.json"  # une ligne gold par ligne de silver.telemetry
TECHNICAL_COLUMNS = ["_silver_id", "_batch_id", "_built_at"]


def target_column(hours: int) -> str:
    return f"target_failure_{hours}h"


def kept_columns(contract: dict) -> list[str]:
    """Colonnes de la télémétrie recopiées telles quelles : toutes, sauf les mesures standardisées (remplacées par
    leur version `_scaled`)."""
    return [e["target_name"] for e in contract["columns"] if e["target_name"] not in SCALED_COLUMNS]


def gold_table(contract: dict, metadata: MetaData) -> Table:
    source = silver.table_name(contract)
    kept = kept_columns(contract)
    columns = [Column(e["target_name"], silver.sql_type(e["silver_type"]), nullable=e.get("nullable", True),
                      comment=silver.column_comment(e)) for e in contract["columns"] if e["target_name"] in kept]
    origins = {e["target_name"]: silver.column_comment(e) for e in contract["columns"]}
    scaled = [Column(scaled_column(c), Double, comment=f"{origins[c]}, standardisée : (valeur - moyenne train) / "
                                                       f"écart-type train, sans unité (paramètres : gold._scaler)")
              for c in SCALED_COLUMNS]
    outliers = [Column(outlier_column(c), Integer,
                       comment=f"1 si {c} est une valeur aberrante : hors de [Q1 - {TUKEY_K:g} IQR, "
                               f"Q3 + {TUKEY_K:g} IQR], quartiles de la période train (bornes : gold._scaler) ; 0 "
                               f"sinon ; NULL si la mesure est absente")
                for c in OUTLIER_COLUMNS]
    split = Column("split", Text, nullable=False,
                   comment=f"Découpage chronologique : train, validation à partir du {TRAIN_END:%Y-%m-%d}, test à "
                           f"partir du {VALIDATION_END:%Y-%m-%d} ; gap : les {GAP.total_seconds() / 3600:.0f} h "
                           f"avant chaque coupure, à exclure (leur cible regarde dans la période suivante)")
    features = [Column(name, Double if kind == "DOUBLE" else Integer, comment=comment)
                for name, (kind, comment) in INCIDENT_FEATURES.items()]
    features += [Column(name, Double, comment=comment) for name, comment in sensor_features().items()]
    targets = [Column(target_column(h), Integer, comment=f"1 si un incident est déclaré sur la machine dans les {h} h "
                                                         f"qui suivent l'heure mesurée (]timestamp + 1 h, timestamp "
                                                         f"+ {h + 1} h], ADR-005), 0 sinon ; NULL si la fenêtre "
                                                         f"dépasse la fin des données")
               for h in HORIZONS]
    return Table(
        TABLE,
        metadata,
        *columns,
        split,
        *scaled,
        *outliers,
        *features,
        *targets,
        Column("_silver_id", BigInteger, ForeignKey(f"{silver.SCHEMA}.{source}._bronze_id", ondelete="CASCADE"),
               primary_key=True, comment=f"Ligne d'origine : {silver.SCHEMA}.{source}._bronze_id"),
        Column("_batch_id", Uuid, nullable=False,
               comment="Exécution d'ingestion bronze dont vient la ligne (voir bronze._ingestion_batch)"),
        Column("_built_at", DateTime(timezone=True), nullable=False, comment="Instant UTC de la construction gold"),
        *[CheckConstraint(f"{target_column(h)} IN (0, 1)", name=f"{TABLE}_{target_column(h)}_binary")
          for h in HORIZONS],
        *[CheckConstraint(f"{outlier_column(c)} IN (0, 1)", name=f"{TABLE}_{outlier_column(c)}_binary")
          for c in OUTLIER_COLUMNS],
        CheckConstraint(f"split IN ({', '.join(repr(s) for s in SPLITS)})", name=f"{TABLE}_split_values"),
        Index(f"ix_gold_{TABLE}_batch_id", "_batch_id"),
        UniqueConstraint(*contract["target"]["natural_key"], "_batch_id", name=f"uq_gold_{TABLE}_natural_key"),
        schema=SCHEMA,
        comment=f"Gold : {silver.SCHEMA}.{source} standardisée, découpage chronologique, variables calculées sur le "
                f"passé et cibles de panne à {', '.join(f'{h} h' for h in HORIZONS)} (incidents de "
                f"silver.releves_incidents)",
    )


def scaler_table(metadata: MetaData) -> Table:
    """Paramètres de standardisation : une ligne par batch et par colonne standardisée."""
    return Table(
        SCALER_TABLE,
        metadata,
        Column("batch_id", Uuid, nullable=False, comment="Exécution d'ingestion bronze dont le gold est standardisé"),
        Column("column_name", Text, nullable=False, comment="Colonne standardisée (gold.<colonne>_scaled)"),
        Column("mean", Double, nullable=False, comment="Moyenne des valeurs train"),
        Column("std", Double, nullable=False, comment="Écart-type de population des valeurs train"),
        Column("train_rows", BigInteger, nullable=False, comment="Valeurs train non NULL ayant servi à l'ajustement"),
        Column("train_end", DateTime(timezone=True), nullable=False, comment="Fin (exclue) de la période train"),
        Column("outlier_low", Double, comment=f"Borne basse des valeurs aberrantes : Q1 - {TUKEY_K:g} IQR (train) ; "
                                              f"NULL si la colonne n'est pas contrôlée"),
        Column("outlier_high", Double, comment=f"Borne haute des valeurs aberrantes : Q3 + {TUKEY_K:g} IQR (train) ; "
                                               f"NULL si la colonne n'est pas contrôlée"),
        Column("fitted_at", DateTime(timezone=True), nullable=False, comment="Instant UTC de l'ajustement"),
        PrimaryKeyConstraint("batch_id", "column_name"),
        schema=SCHEMA,
        comment="Paramètres ajustés sur la période train, par colonne standardisée : z-score et bornes des valeurs "
                "aberrantes",
    )


def build_metadata(contracts: dict[str, dict]) -> MetaData:
    """Métadonnée complète : bronze, silver, puis les tables gold."""
    metadata = silver.build_metadata(contracts)
    gold_table(contracts[SOURCE_CONTRACT], metadata)
    scaler_table(metadata)
    return metadata
