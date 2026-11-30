"""Cibles de panne : un incident est-il déclaré sur la machine dans les h heures qui suivent ?

Pour une ligne de télémétrie (machine, t) et un horizon h :
- 1 si un incident de cette machine a lieu dans `]t, t + h]` ;
- 0 sinon ;
- None si `t + h` dépasse `end` (fin des données) : faute d'observer toute la fenêtre, un 0 pourrait être faux.

L'heure d'un incident est `date` + `time` de silver.releves_incidents, horloge UTC (ADR-003). Fonctions pures :
aucun accès à la base.
"""

from bisect import bisect_right
from collections import defaultdict
from collections.abc import Iterable
from datetime import UTC, date, datetime, time, timedelta

HORIZONS = (6, 12, 18, 24)  # heures


def incident_time(day: date, clock: time) -> datetime:
    """Instant d'un incident : date + heure de déclaration, étiquetées UTC sans conversion (ADR-003)."""
    return datetime.combine(day, clock, tzinfo=UTC)


def incidents_by_machine(incidents: Iterable[tuple[str, datetime]]) -> dict[str, list[datetime]]:
    """Instants des incidents de chaque machine, triés."""
    times = defaultdict(list)
    for machine, at in incidents:
        times[machine].append(at)
    return {machine: sorted(values) for machine, values in times.items()}


def failure_labels(machine: str, at: datetime, incidents: dict[str, list[datetime]], end: datetime,
                   horizons: Iterable[int]) -> dict[int, int | None]:
    """Cible de chaque horizon (heures) pour la ligne (machine, at)."""
    times = incidents.get(machine, [])
    i = bisect_right(times, at)  # premier incident strictement après `at`
    following = times[i] if i < len(times) else None
    labels = {}
    for hours in horizons:
        limit = at + timedelta(hours=hours)
        if limit > end:
            labels[hours] = None
        else:
            labels[hours] = int(following is not None and following <= limit)
    return labels
