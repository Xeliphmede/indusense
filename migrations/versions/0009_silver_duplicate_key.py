"""silver : clé de doublon (`duplicate_key` du contrat, ADR-004).

Un contrat peut déclarer une `duplicate_key` : les colonnes qui identifient un même fait déclaré sous plusieurs clés
naturelles (un incident déclaré par deux opérateurs). Le silver n'en garde qu'une ligne ; la ligne écartée est
consignée dans `silver._duplicate`, dont la colonne `natural_key` contient désormais la clé appliquée (clé
naturelle ou clé de doublon).

Seul le commentaire de colonne change. Les batches déjà typés gardent leurs doublons de clé de doublon jusqu'à leur
retypage (`uv run indusense silver cast <batch_id>`), qui applique la règle depuis le bronze.

Revision ID: 0009
Revises: 0008
Create Date: 2026-11-30
"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op


revision: str = '0009'
down_revision: str | Sequence[str] | None = '0008'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.alter_column('_duplicate', 'natural_key',
               existing_type=sa.TEXT(),
               comment='Clé qui a écarté la ligne, clé naturelle ou clé de doublon : colonnes et valeurs typées (JSON)',
               existing_comment='Valeurs typées de la clé naturelle (JSON)',
               existing_nullable=False,
               schema='silver')


def downgrade() -> None:
    op.alter_column('_duplicate', 'natural_key',
               existing_type=sa.TEXT(),
               comment='Valeurs typées de la clé naturelle (JSON)',
               existing_comment='Clé qui a écarté la ligne, clé naturelle ou clé de doublon : colonnes et valeurs typées (JSON)',
               existing_nullable=False,
               schema='silver')
