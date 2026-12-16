"""Entraînement de l'auto-encodeur sur les seules saines, sauvegarde locale et suivi MLflow.

La cible est l'entrée : le modèle reçoit une image (augmentée à la volée) et doit rendre la même.
"""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import mlflow
import numpy as np
import tensorflow as tf
from tensorflow import keras

from indusense import config
from indusense.maintenance.train import git_revision, use_experiment
from indusense.vision.augment import augment, make_pipeline
from indusense.vision.dataset import CATEGORY, MVTecData
from indusense.vision.model import bottleneck, compile_model

EXPERIMENT = "indusense-vision"
BATCH_SIZE = 16
EPOCHS = 300  # plafond : l'arrêt précoce décide
PATIENCE = 20  # époques sans progrès sur la validation avant d'arrêter


def seed_everything(seed: int | None = None) -> None:
    """Fixe les tirages (poids de départ, ordre des lots) et les calculs de TensorFlow : mêmes résultats à chaque fois."""
    keras.utils.set_random_seed(config.RANDOM_SEED if seed is None else seed)
    tf.config.experimental.enable_op_determinism()


class AugmentedImages(keras.utils.PyDataset):
    """Lots (image, image) : à chaque époque, nouvel ordre et nouvelles variantes augmentées des saines."""

    def __init__(self, images: np.ndarray, batch_size: int = BATCH_SIZE, seed: int | None = None):
        super().__init__()
        self.images, self.batch_size = images, batch_size
        seed = config.RANDOM_SEED if seed is None else seed
        self.pipeline, self.rng = make_pipeline(seed), np.random.default_rng(seed)
        self.order = self.rng.permutation(len(images))

    def __len__(self) -> int:
        return int(np.ceil(len(self.images) / self.batch_size))

    def __getitem__(self, index: int) -> tuple[np.ndarray, np.ndarray]:
        chosen = self.order[index * self.batch_size:(index + 1) * self.batch_size]
        batch = augment(self.images[chosen], self.pipeline)
        return batch, batch

    def on_epoch_end(self) -> None:
        self.order = self.rng.permutation(len(self.images))


def fit(model: keras.Model, data: MVTecData, loss: str = "mse", epochs: int = EPOCHS, patience: int = PATIENCE,
        batch_size: int = BATCH_SIZE, seed: int | None = None) -> dict[str, list[float]]:
    """Entraîne `model` sur les saines augmentées et renvoie l'historique des pertes. S'arrête quand la perte de
    validation (saines non augmentées) ne progresse plus, et garde les poids de la meilleure époque."""
    compile_model(model, loss)
    stop = keras.callbacks.EarlyStopping(monitor="val_loss", patience=patience, restore_best_weights=True)
    history = model.fit(AugmentedImages(data.x_train, batch_size, seed), validation_data=(data.x_val, data.x_val),
                        validation_batch_size=batch_size, epochs=epochs, callbacks=[stop], verbose=0)
    return {name: [float(v) for v in values] for name, values in history.history.items()}


def reconstruct(model: keras.Model, images: np.ndarray, batch_size: int = BATCH_SIZE) -> np.ndarray:
    return model.predict(images, batch_size=batch_size, verbose=0)


def history_figure(histories: dict[str, dict[str, list[float]]]) -> plt.Figure:
    """Une courbe d'apprentissage par modèle, échelle logarithmique ; trait vertical = époque conservée."""
    fig, axes = plt.subplots(1, len(histories), figsize=(4.6 * len(histories), 3.6), squeeze=False)
    for ax, (name, history) in zip(axes[0], histories.items(), strict=True):
        epochs = np.arange(1, len(history["loss"]) + 1)
        best = int(np.argmin(history["val_loss"])) + 1
        ax.plot(epochs, history["loss"], color="#2e86c1", lw=2, label="entraînement (augmenté)")
        ax.plot(epochs, history["val_loss"], color="#e67e22", lw=2, label="validation")
        ax.axvline(best, color="#777777", lw=1, ls="--", label=f"époque conservée : {best}")
        ax.set(title=name, xlabel="époque", ylabel="perte (échelle log)", yscale="log")
        ax.grid(alpha=0.25)
        ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    return fig


# --- Sauvegarde et MLflow ----------------------------------------------------------------------------------------

def model_path(category: str = CATEGORY, kind: str = "autoencoder") -> Path:
    """Chemin, sans extension, du modèle sauvegardé : `models/vision_<modèle>_<catégorie>`."""
    return config.MODELS_DIR / f"vision_{kind}_{category}"


def save_model(model: keras.Model, metadata: dict, path: Path | None = None) -> list[Path]:
    """Écrit le modèle (`.keras`) et ses métadonnées (`.meta.json` : seuil, score…). Renvoie les fichiers écrits."""
    path = path or model_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    files = [path.with_suffix(".keras"), path.with_suffix(".meta.json")]
    model.save(files[0])
    files[1].write_text(json.dumps(metadata, indent=2, ensure_ascii=False))
    return files


def load_model(path: Path | None = None) -> tuple[keras.Model, dict]:
    """Recharge un modèle écrit par `save_model` et ses métadonnées ; non compilé : il ne sert qu'à reconstruire."""
    path = path or model_path()
    return (keras.models.load_model(path.with_suffix(".keras"), compile=False),
            json.loads(path.with_suffix(".meta.json").read_text()))


def log_run(run_name: str, params: dict, metrics: dict, model: keras.Model | None = None,
            history: dict[str, list[float]] | None = None, files: list[Path] = (),
            tracking_uri: str | None = None, artifact_dirs: dict[str, Path] | None = None) -> str:
    """Un run MLflow : réglages, métriques finales, fichiers, contenu de chaque dossier de `artifact_dirs` (nom dans
    MLflow → dossier local) ; pour un auto-encodeur, aussi son architecture (`model`) et ses pertes par époque
    (`history`). Renvoie l'id du run."""
    if model is not None:
        neck = bottleneck(model)
        params = params | {"n_params": model.count_params(), "latent_shape": str(neck["shape"]),
                           "compression_ratio": round(neck["ratio"], 2)}
    experiment_id = use_experiment(tracking_uri, EXPERIMENT)
    with mlflow.start_run(experiment_id=experiment_id, run_name=run_name) as run:
        mlflow.set_tags({"git_revision": git_revision(), "category": CATEGORY})
        mlflow.log_params(params)
        for name, values in (history or {}).items():
            for epoch, value in enumerate(values, start=1):
                mlflow.log_metric(name, value, step=epoch)
        mlflow.log_metrics({k: float(v) for k, v in metrics.items()})
        for file in files:
            mlflow.log_artifact(str(file))
        for name, folder in (artifact_dirs or {}).items():
            mlflow.log_artifacts(str(folder), artifact_path=name)
    return run.info.run_id
