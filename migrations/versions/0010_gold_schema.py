"""gold : schéma, table `gold.ml_classification_features` et paramètres de standardisation `gold._scaler`.

`gold.ml_classification_features` : une ligne par ligne de `silver.telemetry` : `machine_id`, `timestamp`, `split`
(train, gap, validation, test : découpage chronologique), les mesures standardisées `<mesure>_scaled` (z-score
ajusté sur la période train, à la place des valeurs d'origine), les indicateurs de valeur aberrante
`<capteur>_outlier` (bornes de Tukey de la période train), les variables calculées sur le passé (historique des
incidents, tendances des capteurs), les cibles `target_failure_{6,12,18,24}h` (1 si un incident est déclaré sur la
machine dans les h heures qui suivent, 0 sinon, NULL si la fenêtre dépasse la fin des données), `_silver_id` (clé
primaire, clé étrangère vers `silver.telemetry._bronze_id`, ON DELETE CASCADE), `_batch_id` et `_built_at`.

`gold._scaler` : paramètres ajustés sur la période train, par batch et par colonne : moyenne et écart-type du
z-score, bornes des valeurs aberrantes.

Aucune donnée n'est reprise : le gold se remplit par `indusense pipeline` ou `indusense gold build`.

Revision ID: 0010
Revises: 0009
Create Date: 2026-11-30
"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op


revision: str = '0010'
down_revision: str | Sequence[str] | None = '0009'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("CREATE SCHEMA IF NOT EXISTS gold")
    op.create_table('_scaler',
    sa.Column('batch_id', sa.Uuid(), nullable=False, comment="Exécution d'ingestion bronze dont le gold est standardisé"),
    sa.Column('column_name', sa.Text(), nullable=False, comment='Colonne standardisée (gold.<colonne>_scaled)'),
    sa.Column('mean', sa.Double(), nullable=False, comment='Moyenne des valeurs train'),
    sa.Column('std', sa.Double(), nullable=False, comment='Écart-type de population des valeurs train'),
    sa.Column('train_rows', sa.BigInteger(), nullable=False, comment="Valeurs train non NULL ayant servi à l'ajustement"),
    sa.Column('train_end', sa.DateTime(timezone=True), nullable=False, comment='Fin (exclue) de la période train'),
    sa.Column('outlier_low', sa.Double(), nullable=True, comment="Borne basse des valeurs aberrantes : Q1 - 3 IQR (train) ; NULL si la colonne n'est pas contrôlée"),
    sa.Column('outlier_high', sa.Double(), nullable=True, comment="Borne haute des valeurs aberrantes : Q3 + 3 IQR (train) ; NULL si la colonne n'est pas contrôlée"),
    sa.Column('fitted_at', sa.DateTime(timezone=True), nullable=False, comment="Instant UTC de l'ajustement"),
    sa.PrimaryKeyConstraint('batch_id', 'column_name', name=op.f('pk__scaler')),
    schema='gold',
    comment='Paramètres ajustés sur la période train, par colonne standardisée : z-score et bornes des valeurs aberrantes'
    )
    op.create_table('ml_classification_features',
    sa.Column('machine_id', sa.Text(), nullable=False, comment='Code machine (MACH-01...), référence machine.machine_code'),
    sa.Column('timestamp', sa.DateTime(timezone=True), nullable=False, comment='Heure de la mesure, horloge UTC déclarée (ADR-003)'),
    sa.Column('split', sa.Text(), nullable=False, comment='Découpage chronologique : train, validation à partir du 2026-02-01, test à partir du 2026-04-01 ; gap : les 24 h avant chaque coupure, à exclure (leur cible regarde dans la période suivante)'),
    sa.Column('temperature_c_scaled', sa.Double(), nullable=True, comment="Température moyenne de la machine sur l'heure (unité : °C), standardisée : (valeur - moyenne train) / écart-type train, sans unité (paramètres : gold._scaler)"),
    sa.Column('pressure_bar_scaled', sa.Double(), nullable=True, comment="Pression hydraulique moyenne de la machine sur l'heure (unité : bar), standardisée : (valeur - moyenne train) / écart-type train, sans unité (paramètres : gold._scaler)"),
    sa.Column('voltage_mean_v_scaled', sa.Double(), nullable=True, comment="Tension d'alimentation moyenne de la machine sur l'heure (unité : V), standardisée : (valeur - moyenne train) / écart-type train, sans unité (paramètres : gold._scaler)"),
    sa.Column('rotation_mean_rpm_scaled', sa.Double(), nullable=True, comment="Vitesse de rotation moyenne de la machine sur l'heure (unité : tr/min), standardisée : (valeur - moyenne train) / écart-type train, sans unité (paramètres : gold._scaler)"),
    sa.Column('pieces_produced_scaled', sa.Double(), nullable=True, comment="Pièces produites sur l'heure (unité : pièces/h), standardisée : (valeur - moyenne train) / écart-type train, sans unité (paramètres : gold._scaler)"),
    sa.Column('temperature_outlier', sa.Integer(), nullable=True, comment='1 si temperature_c est une valeur aberrante : hors de [Q1 - 3 IQR, Q3 + 3 IQR], quartiles de la période train (bornes : gold._scaler) ; 0 sinon ; NULL si la mesure est absente'),
    sa.Column('pressure_outlier', sa.Integer(), nullable=True, comment='1 si pressure_bar est une valeur aberrante : hors de [Q1 - 3 IQR, Q3 + 3 IQR], quartiles de la période train (bornes : gold._scaler) ; 0 sinon ; NULL si la mesure est absente'),
    sa.Column('voltage_outlier', sa.Integer(), nullable=True, comment='1 si voltage_mean_v est une valeur aberrante : hors de [Q1 - 3 IQR, Q3 + 3 IQR], quartiles de la période train (bornes : gold._scaler) ; 0 sinon ; NULL si la mesure est absente'),
    sa.Column('rotation_outlier', sa.Integer(), nullable=True, comment='1 si rotation_mean_rpm est une valeur aberrante : hors de [Q1 - 3 IQR, Q3 + 3 IQR], quartiles de la période train (bornes : gold._scaler) ; 0 sinon ; NULL si la mesure est absente'),
    sa.Column('hours_since_last_incident', sa.Double(), nullable=True, comment='Heures depuis le dernier incident déclaré sur la machine (instant <= timestamp) ; NULL si aucun depuis le début des données'),
    sa.Column('incidents_24h', sa.Integer(), nullable=True, comment="Nombre d'incidents déclarés sur la machine dans ]timestamp - 24 h, timestamp] ; NULL si la fenêtre commence avant le début des données"),
    sa.Column('incidents_7d', sa.Integer(), nullable=True, comment="Nombre d'incidents déclarés sur la machine dans ]timestamp - 7 j, timestamp] ; NULL si la fenêtre commence avant le début des données"),
    sa.Column('last_incident_severity', sa.Integer(), nullable=True, comment='Gravité (1 à 5) du dernier incident déclaré sur la machine ; NULL si aucun depuis le début des données'),
    sa.Column('max_severity_7d', sa.Integer(), nullable=True, comment='Gravité maximale des incidents de ]timestamp - 7 j, timestamp], 0 si aucun ; NULL si la fenêtre commence avant le début des données'),
    sa.Column('temperature_mean_6h', sa.Double(), nullable=True, comment='Moyenne de temperature_c_scaled sur les 6 dernières heures (]timestamp - 6 h, timestamp]), en écarts-types'),
    sa.Column('temperature_std_6h', sa.Double(), nullable=True, comment='Écart-type (échantillon) de temperature_c_scaled sur les 6 dernières heures (]timestamp - 6 h, timestamp]), en écarts-types'),
    sa.Column('temperature_min_6h', sa.Double(), nullable=True, comment='Minimum de temperature_c_scaled sur les 6 dernières heures (]timestamp - 6 h, timestamp]), en écarts-types'),
    sa.Column('temperature_max_6h', sa.Double(), nullable=True, comment='Maximum de temperature_c_scaled sur les 6 dernières heures (]timestamp - 6 h, timestamp]), en écarts-types'),
    sa.Column('temperature_mean_24h', sa.Double(), nullable=True, comment='Moyenne de temperature_c_scaled sur les 24 dernières heures (]timestamp - 24 h, timestamp]), en écarts-types'),
    sa.Column('temperature_std_24h', sa.Double(), nullable=True, comment='Écart-type (échantillon) de temperature_c_scaled sur les 24 dernières heures (]timestamp - 24 h, timestamp]), en écarts-types'),
    sa.Column('temperature_min_24h', sa.Double(), nullable=True, comment='Minimum de temperature_c_scaled sur les 24 dernières heures (]timestamp - 24 h, timestamp]), en écarts-types'),
    sa.Column('temperature_max_24h', sa.Double(), nullable=True, comment='Maximum de temperature_c_scaled sur les 24 dernières heures (]timestamp - 24 h, timestamp]), en écarts-types'),
    sa.Column('temperature_delta_24h', sa.Double(), nullable=True, comment='temperature_c_scaled moins sa moyenne des 24 heures précédentes ([timestamp - 24 h, timestamp[), en écarts-types'),
    sa.Column('temperature_slope_6h', sa.Double(), nullable=True, comment='Pente (moindres carrés) de temperature_c_scaled sur les 6 dernières heures, en écarts-types par heure'),
    sa.Column('pressure_mean_6h', sa.Double(), nullable=True, comment='Moyenne de pressure_bar_scaled sur les 6 dernières heures (]timestamp - 6 h, timestamp]), en écarts-types'),
    sa.Column('pressure_std_6h', sa.Double(), nullable=True, comment='Écart-type (échantillon) de pressure_bar_scaled sur les 6 dernières heures (]timestamp - 6 h, timestamp]), en écarts-types'),
    sa.Column('pressure_min_6h', sa.Double(), nullable=True, comment='Minimum de pressure_bar_scaled sur les 6 dernières heures (]timestamp - 6 h, timestamp]), en écarts-types'),
    sa.Column('pressure_max_6h', sa.Double(), nullable=True, comment='Maximum de pressure_bar_scaled sur les 6 dernières heures (]timestamp - 6 h, timestamp]), en écarts-types'),
    sa.Column('pressure_mean_24h', sa.Double(), nullable=True, comment='Moyenne de pressure_bar_scaled sur les 24 dernières heures (]timestamp - 24 h, timestamp]), en écarts-types'),
    sa.Column('pressure_std_24h', sa.Double(), nullable=True, comment='Écart-type (échantillon) de pressure_bar_scaled sur les 24 dernières heures (]timestamp - 24 h, timestamp]), en écarts-types'),
    sa.Column('pressure_min_24h', sa.Double(), nullable=True, comment='Minimum de pressure_bar_scaled sur les 24 dernières heures (]timestamp - 24 h, timestamp]), en écarts-types'),
    sa.Column('pressure_max_24h', sa.Double(), nullable=True, comment='Maximum de pressure_bar_scaled sur les 24 dernières heures (]timestamp - 24 h, timestamp]), en écarts-types'),
    sa.Column('pressure_delta_24h', sa.Double(), nullable=True, comment='pressure_bar_scaled moins sa moyenne des 24 heures précédentes ([timestamp - 24 h, timestamp[), en écarts-types'),
    sa.Column('pressure_slope_6h', sa.Double(), nullable=True, comment='Pente (moindres carrés) de pressure_bar_scaled sur les 6 dernières heures, en écarts-types par heure'),
    sa.Column('voltage_mean_6h', sa.Double(), nullable=True, comment='Moyenne de voltage_mean_v_scaled sur les 6 dernières heures (]timestamp - 6 h, timestamp]), en écarts-types'),
    sa.Column('voltage_std_6h', sa.Double(), nullable=True, comment='Écart-type (échantillon) de voltage_mean_v_scaled sur les 6 dernières heures (]timestamp - 6 h, timestamp]), en écarts-types'),
    sa.Column('voltage_min_6h', sa.Double(), nullable=True, comment='Minimum de voltage_mean_v_scaled sur les 6 dernières heures (]timestamp - 6 h, timestamp]), en écarts-types'),
    sa.Column('voltage_max_6h', sa.Double(), nullable=True, comment='Maximum de voltage_mean_v_scaled sur les 6 dernières heures (]timestamp - 6 h, timestamp]), en écarts-types'),
    sa.Column('voltage_mean_24h', sa.Double(), nullable=True, comment='Moyenne de voltage_mean_v_scaled sur les 24 dernières heures (]timestamp - 24 h, timestamp]), en écarts-types'),
    sa.Column('voltage_std_24h', sa.Double(), nullable=True, comment='Écart-type (échantillon) de voltage_mean_v_scaled sur les 24 dernières heures (]timestamp - 24 h, timestamp]), en écarts-types'),
    sa.Column('voltage_min_24h', sa.Double(), nullable=True, comment='Minimum de voltage_mean_v_scaled sur les 24 dernières heures (]timestamp - 24 h, timestamp]), en écarts-types'),
    sa.Column('voltage_max_24h', sa.Double(), nullable=True, comment='Maximum de voltage_mean_v_scaled sur les 24 dernières heures (]timestamp - 24 h, timestamp]), en écarts-types'),
    sa.Column('voltage_delta_24h', sa.Double(), nullable=True, comment='voltage_mean_v_scaled moins sa moyenne des 24 heures précédentes ([timestamp - 24 h, timestamp[), en écarts-types'),
    sa.Column('voltage_slope_6h', sa.Double(), nullable=True, comment='Pente (moindres carrés) de voltage_mean_v_scaled sur les 6 dernières heures, en écarts-types par heure'),
    sa.Column('rotation_mean_6h', sa.Double(), nullable=True, comment='Moyenne de rotation_mean_rpm_scaled sur les 6 dernières heures (]timestamp - 6 h, timestamp]), en écarts-types'),
    sa.Column('rotation_std_6h', sa.Double(), nullable=True, comment='Écart-type (échantillon) de rotation_mean_rpm_scaled sur les 6 dernières heures (]timestamp - 6 h, timestamp]), en écarts-types'),
    sa.Column('rotation_min_6h', sa.Double(), nullable=True, comment='Minimum de rotation_mean_rpm_scaled sur les 6 dernières heures (]timestamp - 6 h, timestamp]), en écarts-types'),
    sa.Column('rotation_max_6h', sa.Double(), nullable=True, comment='Maximum de rotation_mean_rpm_scaled sur les 6 dernières heures (]timestamp - 6 h, timestamp]), en écarts-types'),
    sa.Column('rotation_mean_24h', sa.Double(), nullable=True, comment='Moyenne de rotation_mean_rpm_scaled sur les 24 dernières heures (]timestamp - 24 h, timestamp]), en écarts-types'),
    sa.Column('rotation_std_24h', sa.Double(), nullable=True, comment='Écart-type (échantillon) de rotation_mean_rpm_scaled sur les 24 dernières heures (]timestamp - 24 h, timestamp]), en écarts-types'),
    sa.Column('rotation_min_24h', sa.Double(), nullable=True, comment='Minimum de rotation_mean_rpm_scaled sur les 24 dernières heures (]timestamp - 24 h, timestamp]), en écarts-types'),
    sa.Column('rotation_max_24h', sa.Double(), nullable=True, comment='Maximum de rotation_mean_rpm_scaled sur les 24 dernières heures (]timestamp - 24 h, timestamp]), en écarts-types'),
    sa.Column('rotation_delta_24h', sa.Double(), nullable=True, comment='rotation_mean_rpm_scaled moins sa moyenne des 24 heures précédentes ([timestamp - 24 h, timestamp[), en écarts-types'),
    sa.Column('rotation_slope_6h', sa.Double(), nullable=True, comment='Pente (moindres carrés) de rotation_mean_rpm_scaled sur les 6 dernières heures, en écarts-types par heure'),
    sa.Column('target_failure_6h', sa.Integer(), nullable=True, comment='1 si un incident est déclaré sur la machine dans les 6 h qui suivent (]timestamp, timestamp + 6 h]), 0 sinon ; NULL si la fenêtre dépasse la fin des données'),
    sa.Column('target_failure_12h', sa.Integer(), nullable=True, comment='1 si un incident est déclaré sur la machine dans les 12 h qui suivent (]timestamp, timestamp + 12 h]), 0 sinon ; NULL si la fenêtre dépasse la fin des données'),
    sa.Column('target_failure_18h', sa.Integer(), nullable=True, comment='1 si un incident est déclaré sur la machine dans les 18 h qui suivent (]timestamp, timestamp + 18 h]), 0 sinon ; NULL si la fenêtre dépasse la fin des données'),
    sa.Column('target_failure_24h', sa.Integer(), nullable=True, comment='1 si un incident est déclaré sur la machine dans les 24 h qui suivent (]timestamp, timestamp + 24 h]), 0 sinon ; NULL si la fenêtre dépasse la fin des données'),
    sa.Column('_silver_id', sa.BigInteger(), nullable=False, comment="Ligne d'origine : silver.telemetry._bronze_id"),
    sa.Column('_batch_id', sa.Uuid(), nullable=False, comment="Exécution d'ingestion bronze dont vient la ligne (voir bronze._ingestion_batch)"),
    sa.Column('_built_at', sa.DateTime(timezone=True), nullable=False, comment='Instant UTC de la construction gold'),
    sa.CheckConstraint('temperature_outlier IN (0, 1)', name='ml_classification_features_temperature_outlier_binary'),
    sa.CheckConstraint('pressure_outlier IN (0, 1)', name='ml_classification_features_pressure_outlier_binary'),
    sa.CheckConstraint('voltage_outlier IN (0, 1)', name='ml_classification_features_voltage_outlier_binary'),
    sa.CheckConstraint('rotation_outlier IN (0, 1)', name='ml_classification_features_rotation_outlier_binary'),
    sa.CheckConstraint("split IN ('train', 'gap', 'validation', 'test')", name='ml_classification_features_split_values'),
    sa.CheckConstraint('target_failure_12h IN (0, 1)', name='ml_classification_features_target_failure_12h_binary'),
    sa.CheckConstraint('target_failure_18h IN (0, 1)', name='ml_classification_features_target_failure_18h_binary'),
    sa.CheckConstraint('target_failure_24h IN (0, 1)', name='ml_classification_features_target_failure_24h_binary'),
    sa.CheckConstraint('target_failure_6h IN (0, 1)', name='ml_classification_features_target_failure_6h_binary'),
    sa.ForeignKeyConstraint(['_silver_id'], ['silver.telemetry._bronze_id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('_silver_id', name=op.f('pk_ml_classification_features')),
    sa.UniqueConstraint('machine_id', 'timestamp', '_batch_id', name='uq_gold_ml_classification_features_natural_key'),
    schema='gold',
    comment='Gold : silver.telemetry standardisée, découpage chronologique, variables calculées sur le passé et cibles de panne à 6 h, 12 h, 18 h, 24 h (incidents de silver.releves_incidents)'
    )
    op.create_index('ix_gold_ml_classification_features_batch_id', 'ml_classification_features', ['_batch_id'], unique=False, schema='gold')


def downgrade() -> None:
    op.drop_index('ix_gold_ml_classification_features_batch_id', table_name='ml_classification_features', schema='gold')
    op.drop_table('ml_classification_features', schema='gold')
    op.drop_table('_scaler', schema='gold')
    op.execute("DROP SCHEMA IF EXISTS gold")
