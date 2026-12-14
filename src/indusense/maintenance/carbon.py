"""Énergie et CO₂ d'une étape, mesurés par CodeCarbon (voir `empreinte-carbone.ipynb`).

Tracker hors ligne (pays `config.COUNTRY_ISO_CODE`, aucun appel réseau), limité au processus courant. Sans accès en
lecture aux compteurs RAPL (`/sys/class/powercap`), CodeCarbon estime la puissance CPU par TDP × charge : les valeurs
servent à comparer les étapes et les runs, pas à établir un bilan carbone.
"""

import logging
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import pandas as pd

from indusense import config

EMISSIONS_FILE = "emissions.csv"


@contextmanager
def measure(stage: str, enabled: bool = True, output_dir: Path | None = None) -> Iterator[dict]:
    """Mesure le bloc : le dictionnaire renvoyé est rempli à la sortie avec `duration_s`, et si `enabled`,
    `energy_kwh` et `co2_g`. Avec `output_dir`, CodeCarbon ajoute une ligne à `output_dir/emissions.csv`."""
    result: dict = {}
    tracker = None
    if enabled:
        from codecarbon import OfflineEmissionsTracker, OutputMethod

        logging.getLogger("codecarbon").setLevel(logging.ERROR)  # avertissement RAPL : voir la docstring
        outputs = {"output_methods": [OutputMethod.CSV], "output_dir": str(output_dir),
                   "output_file": EMISSIONS_FILE} if output_dir else {"output_methods": []}
        tracker = OfflineEmissionsTracker(project_name="indusense", experiment_name=stage,
                                          country_iso_code=config.COUNTRY_ISO_CODE, tracking_mode="process",
                                          measure_power_secs=1, log_level="error", **outputs)
        tracker.start()
    start = time.perf_counter()
    try:
        yield result
    finally:
        result["duration_s"] = time.perf_counter() - start
        if tracker is not None:
            tracker.stop()
            data = tracker.final_emissions_data
            result["energy_kwh"] = data.energy_consumed
            result["co2_g"] = data.emissions * 1000


def stage_table(stages: dict[str, dict], perf: dict[str, float] | None = None) -> pd.DataFrame:
    """Une ligne par étape : durée, énergie, CO₂ et, si connue, la performance obtenue (PR-AUC de validation)."""
    table = pd.DataFrame(stages).T.rename(columns={"duration_s": "durée (s)", "energy_kwh": "énergie (kWh)",
                                                   "co2_g": "CO₂ (gCO₂eq)"})
    table.index.name = "étape"
    if perf:
        table["PR-AUC validation"] = pd.Series(perf)
    return table
