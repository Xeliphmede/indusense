"""Enveloppe du détecteur pour le registre MLflow (`detector.register`, `detector.load_registered`)."""

from pathlib import Path

import numpy as np
from mlflow.pyfunc import PythonModel

from indusense.vision.detector import load


class ScoringModel(PythonModel):
    """Images (N, taille, taille, 3) en float32 dans [0, 1] → score d'anomalie de chaque image."""

    def load_context(self, context) -> None:
        self.detector = load(Path(context.artifacts["network"]).with_suffix(""))

    def predict(self, context, model_input, params=None):
        return self.detector.predict(np.asarray(model_input, dtype=np.float32))[0]
