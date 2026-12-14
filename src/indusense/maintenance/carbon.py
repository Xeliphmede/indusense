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
STAGE_COLUMNS = ["duration_s", "energy_kwh", "co2_g"]


@contextmanager
def measure(stage: str, enabled: bool = True, output_dir: Path | None = None) -> Iterator[dict]:
    """Mesure le bloc : le dictionnaire renvoyé est rempli à la sortie avec `duration_s`, et si `enabled`,
    `energy_kwh`, `co2_g` et le détail `cpu_energy_kwh`, `ram_energy_kwh`, `cpu_power_w`. Avec `output_dir`,
    CodeCarbon ajoute une ligne à `output_dir/emissions.csv`."""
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
            result["cpu_energy_kwh"] = data.cpu_energy
            result["ram_energy_kwh"] = data.ram_energy
            result["cpu_power_w"] = data.cpu_power


def detail(measure: dict) -> dict:
    """Une mesure de `measure` dans des unités lisibles pour un bloc court : secondes, Wh, g et W."""
    return {"durée (s)": measure["duration_s"], "énergie (Wh)": measure["energy_kwh"] * 1000,
            "dont CPU (Wh)": measure["cpu_energy_kwh"] * 1000, "dont RAM (Wh)": measure["ram_energy_kwh"] * 1000,
            "CO₂ (g)": measure["co2_g"], "puissance CPU (W)": measure["cpu_power_w"]}


def stage_table(stages: dict[str, dict], perf: dict[str, float] | None = None) -> pd.DataFrame:
    """Une ligne par étape : durée, énergie, CO₂ et, si connue, la performance obtenue (PR-AUC de validation)."""
    table = pd.DataFrame(stages).T.reindex(columns=[c for c in STAGE_COLUMNS if any(c in s for s in stages.values())])
    table = table.rename(columns={"duration_s": "durée (s)", "energy_kwh": "énergie (kWh)",
                                                   "co2_g": "CO₂ (gCO₂eq)"})
    table.index.name = "étape"
    if perf:
        table["PR-AUC validation"] = pd.Series(perf)
    return table
