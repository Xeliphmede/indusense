from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "datas"


@pytest.fixture
def data_dir() -> Path:
    return DATA_DIR


@pytest.fixture
def contracts() -> dict[str, dict]:
    """Copie des contrats du dépôt, modifiable par le test."""
    from indusense.bronze.contract import load_contracts

    return load_contracts()


@pytest.fixture
def machines():
    """Fabrique de séries horaires : une ligne par heure et par machine, `incidents` donnant les heures où chaque
    machine tombe en panne."""
    def build(incidents: dict[str, list[int]], hours: int = 100) -> pd.DataFrame:
        """Une ligne par heure et par machine ; `incidents` : heures où la machine tombe en panne."""
        frames = []
        for machine, at in incidents.items():
            count = np.zeros(hours)
            count[at] = 1
            frames.append(pd.DataFrame({"machine_id_std": machine, "window_start": range(hours),
                                        "incident_count_1h": count}))
        return pd.concat(frames, ignore_index=True)

    return build
