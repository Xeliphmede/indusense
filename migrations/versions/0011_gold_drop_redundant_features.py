"""gold : retrait des variables redondantes (docs/feature_selection.md).

Corrélées à plus de 0,9 sur le train : le minimum et le maximum de chaque fenêtre de 6 h et 24 h, redondants avec
la moyenne (16 colonnes), et `voltage_mean_6h` (0,93 avec `voltage_mean_v_scaled`). Il reste 37 variables
explicatives.

Le downgrade recrée les colonnes vides : reconstruire le gold (`uv run indusense gold build`) pour les remplir.

Revision ID: 0011
Revises: 0010
Create Date: 2026-11-30
"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op


revision: str = '0011'
down_revision: str | Sequence[str] | None = '0010'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.drop_column('ml_classification_features', 'pressure_max_24h', schema='gold')
    op.drop_column('ml_classification_features', 'pressure_max_6h', schema='gold')
    op.drop_column('ml_classification_features', 'pressure_min_24h', schema='gold')
    op.drop_column('ml_classification_features', 'pressure_min_6h', schema='gold')
    op.drop_column('ml_classification_features', 'rotation_max_24h', schema='gold')
    op.drop_column('ml_classification_features', 'rotation_max_6h', schema='gold')
    op.drop_column('ml_classification_features', 'rotation_min_24h', schema='gold')
    op.drop_column('ml_classification_features', 'rotation_min_6h', schema='gold')
    op.drop_column('ml_classification_features', 'temperature_max_24h', schema='gold')
    op.drop_column('ml_classification_features', 'temperature_max_6h', schema='gold')
    op.drop_column('ml_classification_features', 'temperature_min_24h', schema='gold')
    op.drop_column('ml_classification_features', 'temperature_min_6h', schema='gold')
    op.drop_column('ml_classification_features', 'voltage_max_24h', schema='gold')
    op.drop_column('ml_classification_features', 'voltage_max_6h', schema='gold')
    op.drop_column('ml_classification_features', 'voltage_mean_6h', schema='gold')
    op.drop_column('ml_classification_features', 'voltage_min_24h', schema='gold')
    op.drop_column('ml_classification_features', 'voltage_min_6h', schema='gold')


def downgrade() -> None:
    op.add_column('ml_classification_features', sa.Column('pressure_max_24h', sa.DOUBLE_PRECISION(precision=53), autoincrement=False, nullable=True, comment='Maximum de pressure_bar_scaled sur les 24 dernières heures (]timestamp - 24 h, timestamp]), en écarts-types'), schema='gold')
    op.add_column('ml_classification_features', sa.Column('pressure_max_6h', sa.DOUBLE_PRECISION(precision=53), autoincrement=False, nullable=True, comment='Maximum de pressure_bar_scaled sur les 6 dernières heures (]timestamp - 6 h, timestamp]), en écarts-types'), schema='gold')
    op.add_column('ml_classification_features', sa.Column('pressure_min_24h', sa.DOUBLE_PRECISION(precision=53), autoincrement=False, nullable=True, comment='Minimum de pressure_bar_scaled sur les 24 dernières heures (]timestamp - 24 h, timestamp]), en écarts-types'), schema='gold')
    op.add_column('ml_classification_features', sa.Column('pressure_min_6h', sa.DOUBLE_PRECISION(precision=53), autoincrement=False, nullable=True, comment='Minimum de pressure_bar_scaled sur les 6 dernières heures (]timestamp - 6 h, timestamp]), en écarts-types'), schema='gold')
    op.add_column('ml_classification_features', sa.Column('rotation_max_24h', sa.DOUBLE_PRECISION(precision=53), autoincrement=False, nullable=True, comment='Maximum de rotation_mean_rpm_scaled sur les 24 dernières heures (]timestamp - 24 h, timestamp]), en écarts-types'), schema='gold')
    op.add_column('ml_classification_features', sa.Column('rotation_max_6h', sa.DOUBLE_PRECISION(precision=53), autoincrement=False, nullable=True, comment='Maximum de rotation_mean_rpm_scaled sur les 6 dernières heures (]timestamp - 6 h, timestamp]), en écarts-types'), schema='gold')
    op.add_column('ml_classification_features', sa.Column('rotation_min_24h', sa.DOUBLE_PRECISION(precision=53), autoincrement=False, nullable=True, comment='Minimum de rotation_mean_rpm_scaled sur les 24 dernières heures (]timestamp - 24 h, timestamp]), en écarts-types'), schema='gold')
    op.add_column('ml_classification_features', sa.Column('rotation_min_6h', sa.DOUBLE_PRECISION(precision=53), autoincrement=False, nullable=True, comment='Minimum de rotation_mean_rpm_scaled sur les 6 dernières heures (]timestamp - 6 h, timestamp]), en écarts-types'), schema='gold')
    op.add_column('ml_classification_features', sa.Column('temperature_max_24h', sa.DOUBLE_PRECISION(precision=53), autoincrement=False, nullable=True, comment='Maximum de temperature_c_scaled sur les 24 dernières heures (]timestamp - 24 h, timestamp]), en écarts-types'), schema='gold')
    op.add_column('ml_classification_features', sa.Column('temperature_max_6h', sa.DOUBLE_PRECISION(precision=53), autoincrement=False, nullable=True, comment='Maximum de temperature_c_scaled sur les 6 dernières heures (]timestamp - 6 h, timestamp]), en écarts-types'), schema='gold')
    op.add_column('ml_classification_features', sa.Column('temperature_min_24h', sa.DOUBLE_PRECISION(precision=53), autoincrement=False, nullable=True, comment='Minimum de temperature_c_scaled sur les 24 dernières heures (]timestamp - 24 h, timestamp]), en écarts-types'), schema='gold')
    op.add_column('ml_classification_features', sa.Column('temperature_min_6h', sa.DOUBLE_PRECISION(precision=53), autoincrement=False, nullable=True, comment='Minimum de temperature_c_scaled sur les 6 dernières heures (]timestamp - 6 h, timestamp]), en écarts-types'), schema='gold')
    op.add_column('ml_classification_features', sa.Column('voltage_max_24h', sa.DOUBLE_PRECISION(precision=53), autoincrement=False, nullable=True, comment='Maximum de voltage_mean_v_scaled sur les 24 dernières heures (]timestamp - 24 h, timestamp]), en écarts-types'), schema='gold')
    op.add_column('ml_classification_features', sa.Column('voltage_max_6h', sa.DOUBLE_PRECISION(precision=53), autoincrement=False, nullable=True, comment='Maximum de voltage_mean_v_scaled sur les 6 dernières heures (]timestamp - 6 h, timestamp]), en écarts-types'), schema='gold')
    op.add_column('ml_classification_features', sa.Column('voltage_mean_6h', sa.DOUBLE_PRECISION(precision=53), autoincrement=False, nullable=True, comment='Moyenne de voltage_mean_v_scaled sur les 6 dernières heures (]timestamp - 6 h, timestamp]), en écarts-types'), schema='gold')
    op.add_column('ml_classification_features', sa.Column('voltage_min_24h', sa.DOUBLE_PRECISION(precision=53), autoincrement=False, nullable=True, comment='Minimum de voltage_mean_v_scaled sur les 24 dernières heures (]timestamp - 24 h, timestamp]), en écarts-types'), schema='gold')
    op.add_column('ml_classification_features', sa.Column('voltage_min_6h', sa.DOUBLE_PRECISION(precision=53), autoincrement=False, nullable=True, comment='Minimum de voltage_mean_v_scaled sur les 6 dernières heures (]timestamp - 6 h, timestamp]), en écarts-types'), schema='gold')
