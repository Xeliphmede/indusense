"""Détecteur complet : un modèle (PatchCore ou auto-encodeur) et son seuil, prêts à juger de nouvelles photos.

Les deux modèles ont la même interface (`error_maps`), donc le pipeline et la prédiction les traitent de la même façon :
entraîner (`train_detector`), sauvegarder (`save`), recharger (`load`), enregistrer dans MLflow (`register`).
"""

import hashlib
import json
import warnings
from dataclasses import dataclass
from pathlib import Path

import mlflow
import numpy as np
from tensorflow import keras

from indusense import config
from indusense.maintenance.train import registered_version
from indusense.vision import anomaly, patchcore, train
from indusense.vision.dataset import CATEGORY, MVTecData
from indusense.vision.model import build_autoencoder

LABELS = {"patchcore": "PatchCore", "autoencoder": "auto-encodeur"}
KINDS = tuple(LABELS)
TIGHT = {"strides": (4, 4, 4), "latent_channels": 8}  # goulot serré, retenu dans tp_deep_learning.ipynb
REGISTERED_NAME = "indusense-defauts-visuels"


class Autoencoder:
    """Auto-encodeur vu comme un détecteur : sa carte d'anomalie est l'erreur de reconstruction."""

    def __init__(self, model: keras.Model):
        self.model = model

    def error_maps(self, images: np.ndarray) -> np.ndarray:
        return anomaly.error_maps(images, train.reconstruct(self.model, images))


@dataclass
class Detector:
    """Un modèle et sa règle de décision : alerte si le score (pire zone de la carte d'anomalie) dépasse `threshold`."""
    kind: str
    backend: Autoencoder | patchcore.PatchCore
    threshold: float
    size: int
    percentile: float = anomaly.PERCENTILE
    category: str = CATEGORY

    def predict(self, images: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Score de chaque image (N,) et cartes d'anomalie (N, H, W)."""
        maps = self.backend.error_maps(images)
        return anomaly.image_scores(maps), maps

    def arrays(self) -> list[np.ndarray]:
        """Tout ce que le modèle a appris : poids du réseau et, pour PatchCore, mémoire."""
        if self.kind == "autoencoder":
            return self.backend.model.get_weights()
        return [*self.backend.extractor.get_weights(), self.backend.memory]

    def fingerprint(self) -> str:
        """Empreinte du contenu (poids, mémoire, seuil) : le fichier `.keras`, daté, change à chaque sauvegarde."""
        digest = hashlib.sha256(json.dumps(self.metadata(), sort_keys=True).encode())
        for array in self.arrays():
            digest.update(np.ascontiguousarray(array).tobytes())
        return digest.hexdigest()

    def metadata(self) -> dict:
        return {"kind": self.kind, "category": self.category, "size": self.size, "score": "max",
                "window": anomaly.WINDOW, "percentile": self.percentile, "threshold": self.threshold}


def train_detector(kind: str, data: MVTecData, percentile: float = anomaly.PERCENTILE, epochs: int = train.EPOCHS,
                   seed: int | None = None) -> tuple[Detector, dict[str, list[float]] | None]:
    """Entraîne `kind` sur les saines, puis fixe son seuil sur les saines de validation. Renvoie le détecteur et, pour
    l'auto-encodeur, l'historique des pertes. Ni les défauts ni le test n'interviennent."""
    size, history = data.x_train.shape[1], None
    train.seed_everything(seed)  # même résultat quel que soit l'ordre des modèles
    if kind == "autoencoder":
        model = build_autoencoder(size, **TIGHT)
        history = train.fit(model, data, epochs=epochs, seed=seed)
        backend = Autoencoder(model)
    elif kind == "patchcore":
        backend = patchcore.PatchCore(patchcore.build_extractor(size), seed=seed).fit(data.x_train)
    else:
        raise ValueError(f"modèle inconnu : {kind}")
    detector = Detector(kind, backend, float("nan"), size, percentile, data.category)
    detector.threshold = anomaly.calibrate_threshold(detector.predict(data.x_val)[0], percentile)
    return detector, history


# --- Sauvegarde --------------------------------------------------------------------------------------------------

def save(detector: Detector, path: Path | None = None) -> list[Path]:
    """Écrit le réseau (`.keras`), les métadonnées (`.meta.json`) et, pour PatchCore, la mémoire (`.npz`). Les fichiers
    suffisent pour prédire, sans retélécharger les poids ImageNet. Renvoie les fichiers écrits."""
    path = path or train.model_path(detector.category, detector.kind)
    is_patchcore = detector.kind == "patchcore"
    files = train.save_model(detector.backend.extractor if is_patchcore else detector.backend.model,
                             detector.metadata(), path)
    if is_patchcore:
        files.append(path.with_suffix(".npz"))
        np.savez_compressed(files[-1], memory=detector.backend.memory)
    return files


def load(path: Path) -> Detector:
    """Recharge un détecteur écrit par `save` (`path` sans extension)."""
    if not path.with_suffix(".meta.json").is_file():
        raise FileNotFoundError(f"modèle introuvable : {path} ; lancer scripts/run_vision_pipeline.py")
    network, metadata = train.load_model(path)
    if metadata.get("kind", "autoencoder") == "patchcore":
        backend = patchcore.PatchCore(network)
        backend.memory = np.load(path.with_suffix(".npz"))["memory"]
    else:
        backend = Autoencoder(network)
    return Detector(metadata.get("kind", "autoencoder"), backend, metadata["threshold"], metadata["size"],
                    metadata["percentile"], metadata["category"])


# --- Registre MLflow ---------------------------------------------------------------------------------------------

def register(run_id: str, detector: Detector, files: list[Path]) -> tuple[str, bool]:
    """Ajoute le détecteur au run `run_id` et au registre, sauf si une version a déjà la même empreinte. Renvoie la
    version et un booléen vrai si elle vient d'être créée."""
    from indusense.vision.serving import ScoringModel  # à la demande : MLflow affiche un avertissement au chargement

    fingerprint = detector.fingerprint()
    existing = registered_version(REGISTERED_NAME, fingerprint)
    with mlflow.start_run(run_id=run_id):
        mlflow.set_tag("fingerprint", fingerprint)
        if existing:
            mlflow.set_tag("registered_version", existing)
            return existing, False
        example = np.zeros((1, detector.size, detector.size, 3), np.float32)
        signature = mlflow.models.infer_signature(example, np.zeros(1, np.float32))
        names = {".keras": "network", ".json": "metadata", ".npz": "memory"}
        with warnings.catch_warnings():  # signature fournie : pas besoin d'enregistrer une image d'exemple
            warnings.simplefilter("ignore", UserWarning)
            info = mlflow.pyfunc.log_model(name="model", python_model=ScoringModel(), signature=signature,
                                           artifacts={names[f.suffix]: str(f) for f in files},
                                           registered_model_name=REGISTERED_NAME, metadata=detector.metadata(),
                                           pip_requirements=["tensorflow", "scikit-image", "scikit-learn", "scipy"])
    version = str(info.registered_model_version)
    mlflow.MlflowClient().set_model_version_tag(REGISTERED_NAME, version, "fingerprint", fingerprint)
    return version, True


def load_registered(model_uri: str, tracking_uri: str | None = None) -> Detector:
    """Recharge un détecteur du registre, par exemple `models:/indusense-defauts-visuels/latest`."""
    mlflow.set_tracking_uri(tracking_uri or config.MLFLOW_TRACKING_URI)
    return mlflow.pyfunc.load_model(model_uri).unwrap_python_model().detector
