"""gold : fenêtre cible après l'heure mesurée (ADR-005).

La mesure d'une ligne couvre `[timestamp, timestamp + 1 h[` : la cible regarde désormais
`]timestamp + 1 h, timestamp + 1 h + h]`, et la zone tampon passe de 24 h à 25 h. Seuls les commentaires des
colonnes changent ; les valeurs sont recalculées en reconstruisant le gold (`uv run indusense gold build`).

Revision ID: 0012
Revises: 0011
Create Date: 2026-12-08
"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op


revision: str = '0012'
down_revision: str | Sequence[str] | None = '0011'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.alter_column('ml_classification_features', 'split', existing_type=sa.Text(), existing_nullable=False,
                    comment='Découpage chronologique : train, validation à partir du 2026-02-01, test à partir du 2026-04-01 ; gap : les 25 h avant chaque coupure, à exclure (leur cible regarde dans la période suivante)',
                    existing_comment='Découpage chronologique : train, validation à partir du 2026-02-01, test à partir du 2026-04-01 ; gap : les 24 h avant chaque coupure, à exclure (leur cible regarde dans la période suivante)', schema='gold')
    op.alter_column('ml_classification_features', 'target_failure_6h', existing_type=sa.Integer(), existing_nullable=True,
                    comment="1 si un incident est déclaré sur la machine dans les 6 h qui suivent l'heure mesurée (]timestamp + 1 h, timestamp + 7 h], ADR-005), 0 sinon ; NULL si la fenêtre dépasse la fin des données",
                    existing_comment='1 si un incident est déclaré sur la machine dans les 6 h qui suivent (]timestamp, timestamp + 6 h]), 0 sinon ; NULL si la fenêtre dépasse la fin des données', schema='gold')
    op.alter_column('ml_classification_features', 'target_failure_12h', existing_type=sa.Integer(), existing_nullable=True,
                    comment="1 si un incident est déclaré sur la machine dans les 12 h qui suivent l'heure mesurée (]timestamp + 1 h, timestamp + 13 h], ADR-005), 0 sinon ; NULL si la fenêtre dépasse la fin des données",
                    existing_comment='1 si un incident est déclaré sur la machine dans les 12 h qui suivent (]timestamp, timestamp + 12 h]), 0 sinon ; NULL si la fenêtre dépasse la fin des données', schema='gold')
    op.alter_column('ml_classification_features', 'target_failure_18h', existing_type=sa.Integer(), existing_nullable=True,
                    comment="1 si un incident est déclaré sur la machine dans les 18 h qui suivent l'heure mesurée (]timestamp + 1 h, timestamp + 19 h], ADR-005), 0 sinon ; NULL si la fenêtre dépasse la fin des données",
                    existing_comment='1 si un incident est déclaré sur la machine dans les 18 h qui suivent (]timestamp, timestamp + 18 h]), 0 sinon ; NULL si la fenêtre dépasse la fin des données', schema='gold')
    op.alter_column('ml_classification_features', 'target_failure_24h', existing_type=sa.Integer(), existing_nullable=True,
                    comment="1 si un incident est déclaré sur la machine dans les 24 h qui suivent l'heure mesurée (]timestamp + 1 h, timestamp + 25 h], ADR-005), 0 sinon ; NULL si la fenêtre dépasse la fin des données",
                    existing_comment='1 si un incident est déclaré sur la machine dans les 24 h qui suivent (]timestamp, timestamp + 24 h]), 0 sinon ; NULL si la fenêtre dépasse la fin des données', schema='gold')


def downgrade() -> None:
    op.alter_column('ml_classification_features', 'split', existing_type=sa.Text(), existing_nullable=False,
                    comment='Découpage chronologique : train, validation à partir du 2026-02-01, test à partir du 2026-04-01 ; gap : les 24 h avant chaque coupure, à exclure (leur cible regarde dans la période suivante)',
                    existing_comment='Découpage chronologique : train, validation à partir du 2026-02-01, test à partir du 2026-04-01 ; gap : les 25 h avant chaque coupure, à exclure (leur cible regarde dans la période suivante)', schema='gold')
    op.alter_column('ml_classification_features', 'target_failure_6h', existing_type=sa.Integer(), existing_nullable=True,
                    comment='1 si un incident est déclaré sur la machine dans les 6 h qui suivent (]timestamp, timestamp + 6 h]), 0 sinon ; NULL si la fenêtre dépasse la fin des données',
                    existing_comment="1 si un incident est déclaré sur la machine dans les 6 h qui suivent l'heure mesurée (]timestamp + 1 h, timestamp + 7 h], ADR-005), 0 sinon ; NULL si la fenêtre dépasse la fin des données", schema='gold')
    op.alter_column('ml_classification_features', 'target_failure_12h', existing_type=sa.Integer(), existing_nullable=True,
                    comment='1 si un incident est déclaré sur la machine dans les 12 h qui suivent (]timestamp, timestamp + 12 h]), 0 sinon ; NULL si la fenêtre dépasse la fin des données',
                    existing_comment="1 si un incident est déclaré sur la machine dans les 12 h qui suivent l'heure mesurée (]timestamp + 1 h, timestamp + 13 h], ADR-005), 0 sinon ; NULL si la fenêtre dépasse la fin des données", schema='gold')
    op.alter_column('ml_classification_features', 'target_failure_18h', existing_type=sa.Integer(), existing_nullable=True,
                    comment='1 si un incident est déclaré sur la machine dans les 18 h qui suivent (]timestamp, timestamp + 18 h]), 0 sinon ; NULL si la fenêtre dépasse la fin des données',
                    existing_comment="1 si un incident est déclaré sur la machine dans les 18 h qui suivent l'heure mesurée (]timestamp + 1 h, timestamp + 19 h], ADR-005), 0 sinon ; NULL si la fenêtre dépasse la fin des données", schema='gold')
    op.alter_column('ml_classification_features', 'target_failure_24h', existing_type=sa.Integer(), existing_nullable=True,
                    comment='1 si un incident est déclaré sur la machine dans les 24 h qui suivent (]timestamp, timestamp + 24 h]), 0 sinon ; NULL si la fenêtre dépasse la fin des données',
                    existing_comment="1 si un incident est déclaré sur la machine dans les 24 h qui suivent l'heure mesurée (]timestamp + 1 h, timestamp + 25 h], ADR-005), 0 sinon ; NULL si la fenêtre dépasse la fin des données", schema='gold')
