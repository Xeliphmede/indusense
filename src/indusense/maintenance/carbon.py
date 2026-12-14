"""Énergie et CO₂ d'une étape, mesurés par CodeCarbon (voir `empreinte-carbone.ipynb`).

Tracker hors ligne (pays fixé, aucun appel réseau), limité au processus courant. Sans accès en lecture aux
compteurs RAPL (`/sys/class/powercap`), CodeCarbon estime la puissance CPU par TDP × charge : les valeurs servent
à comparer les étapes et les runs, pas à établir un bilan carbone.
"""

import logging
import time
from collections.abc import Iterator
from contextlib import contextmanager

from indusense import config


@contextmanager
def measure(stage: str, enabled: bool = True) -> Iterator[dict]:
    """Mesure le bloc : le dictionnaire renvoyé est rempli à la sortie avec `duration_s`, et si `enabled`,
    `energy_wh` et `co2_g`."""
    result: dict = {}
    tracker = None
    if enabled:
        from codecarbon import OfflineEmissionsTracker

        logging.getLogger("codecarbon").setLevel(logging.ERROR)  # avertissement RAPL : voir la docstring
        tracker = OfflineEmissionsTracker(project_name="indusense", experiment_name=stage, country_iso_code=config.COUNTRY_ISO_CODE,
                                          tracking_mode="process", measure_power_secs=1, log_level="error",
                                          output_methods=[])
        tracker.start()
    start = time.perf_counter()
    try:
        yield result
    finally:
        result["duration_s"] = time.perf_counter() - start
        if tracker is not None:
            tracker.stop()
            data = tracker.final_emissions_data
            result["energy_wh"] = data.energy_consumed * 1000
            result["co2_g"] = data.emissions * 1000
