"""Découpage chronologique train / validation / test, adapté aux séries temporelles.

- **Une date de coupure commune à toutes les machines**, jamais de tirage aléatoire : deux heures consécutives
  d'une machine se ressemblent (autocorrélation) ; mélangées au hasard, le modèle verrait pendant l'apprentissage
  les voisines immédiates des heures de test et paraîtrait meilleur qu'il ne l'est.
- `train` avant TRAIN_END, `validation` avant VALIDATION_END, `test` ensuite : le modèle est évalué sur une période
  postérieure à celle où il a appris, comme en production.
- **Zone tampon** (`gap`) : les GAP heures qui précèdent chaque coupure. La cible d'une ligne regarde jusqu'à
  `MEASURE_SPAN + max(HORIZONS)` heures dans le futur (25 h, ADR-005) : juste avant une coupure, elle serait
  calculée avec des incidents de la période suivante. Ces lignes ne servent ni à l'apprentissage, ni à
  l'évaluation, ni à l'ajustement du scaler.

Les variables, elles, regardent le passé : une ligne de validation peut utiliser l'historique de la période train,
comme le ferait le modèle en production. Fonctions pures : aucun accès à la base.
"""

from datetime import UTC, datetime, timedelta

from indusense.gold.labels import HORIZONS, MEASURE_SPAN

TRAIN_END = datetime(2026, 2, 1, tzinfo=UTC)  # train : 2025-06-01 au 2026-01-30 (8 mois, moins la zone tampon)
VALIDATION_END = datetime(2026, 4, 1, tzinfo=UTC)  # validation : février et mars 2026 ; test : à partir d'avril
GAP = MEASURE_SPAN + timedelta(hours=max(HORIZONS))  # 25 h : la fin de la plus longue fenêtre cible
SPLITS = ("train", "gap", "validation", "test")


def split_of(at: datetime) -> str:
    """Partie du découpage chronologique d'un instant."""
    if at < TRAIN_END - GAP:
        return "train"
    if at < TRAIN_END:
        return "gap"
    if at < VALIDATION_END - GAP:
        return "validation"
    return "gap" if at < VALIDATION_END else "test"
