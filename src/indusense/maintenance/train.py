"""Entraînement (`fit`), sauvegarde locale des modèles et suivi MLflow (runs, registre, rechargement).

Par défaut, base SQLite `mlflow.db` et artefacts dans `mlruns/`, à la racine du projet (`config`, non versionnés).
Interface : `uv run mlflow ui --backend-store-uri sqlite:///mlflow.db`.
"""

import json
import subprocess
import warnings
from pathlib import Path

import joblib
import mlflow
import pandas as pd
from mlflow.models import infer_signature
from xgboost import XGBClassifier

from indusense import config
from indusense.maintenance.model import make_model, scale_pos_weight

# Sérialisation skops des modèles scikit-learn par MLflow : types déclarés sûrs, le fichier est produit ici même
SKOPS_TRUSTED_TYPES = {"logreg": ["numpy.dtype"],  # SimpleImputer
                       "random_forest": ["sklearn.tree._tree.Tree"]}


def fit(kind: str, X_train: pd.DataFrame, y_train: pd.Series, X_valid: pd.DataFrame | None = None,
        y_valid: pd.Series | None = None, seed: int = 42, callbacks: list | None = None, **params):
    """Entraîne `kind` sur le train. XGBoost compense le déséquilibre par `scale_pos_weight` (par défaut
    négatifs / positifs du train) et s'arrête quand la PR-AUC ne progresse plus sur (`X_valid`, `y_valid`),
    obligatoires pour lui."""
    if kind != "xgboost":
        return make_model(kind, seed, **params).fit(X_train, y_train)
    if X_valid is None or y_valid is None:
        raise ValueError("XGBoost a besoin d'une validation pour l'arrêt précoce")
    params = {"scale_pos_weight": scale_pos_weight(y_train)} | params
    model = make_model(kind, seed, callbacks=callbacks, **params)
    return model.fit(X_train, y_train, eval_set=[(X_valid, y_valid)], verbose=False)


# --- Sauvegarde locale --------------------------------------------------------------------------------------------

def model_path(kind: str, horizon: int) -> Path:
    """Chemin, sans extension, du modèle sauvegardé : `models/maintenance_<modèle>_<h>h`."""
    return config.MODELS_DIR / f"maintenance_{kind}_{horizon}h"


def save_model(model, kind: str, metadata: dict, path: Path) -> list[Path]:
    """Écrit le modèle (XGBoost : `.json` natif ; sinon `.joblib`) et ses métadonnées (`.meta.json` : seuil,
    features, horizon, réglages…). Écrase une sauvegarde précédente. Renvoie les fichiers écrits."""
    path.parent.mkdir(parents=True, exist_ok=True)
    model_file = path.with_suffix(".json" if kind == "xgboost" else ".joblib")
    if kind == "xgboost":
        model.save_model(model_file)
    else:
        joblib.dump(model, model_file)
    meta_file = path.with_suffix(".meta.json")
    meta_file.write_text(json.dumps({"kind": kind} | metadata, ensure_ascii=False, indent=2, default=str))
    return [model_file, meta_file]


def load_local_model(path: Path):
    """Recharge un modèle écrit par `save_model` et ses métadonnées."""
    if not path.with_suffix(".meta.json").is_file():
        raise FileNotFoundError(f"modèle introuvable : {path}")
    metadata = json.loads(path.with_suffix(".meta.json").read_text())
    if metadata["kind"] == "xgboost":
        model = XGBClassifier()
        model.load_model(path.with_suffix(".json"))
    else:
        model = joblib.load(path.with_suffix(".joblib"))
    return model, metadata


# --- MLflow ------------------------------------------------------------------------------------------------------

def use_experiment(tracking_uri: str | None = None, experiment: str | None = None) -> str:
    """Pointe MLflow sur `tracking_uri` (défaut : `config`) et renvoie l'id de l'expérience, créée au besoin avec ses
    artefacts dans `config.MLFLOW_ARTIFACTS`."""
    mlflow.set_tracking_uri(tracking_uri or config.MLFLOW_TRACKING_URI)
    name = experiment or config.MLFLOW_EXPERIMENT
    found = mlflow.get_experiment_by_name(name)
    return found.experiment_id if found else mlflow.create_experiment(
        name, artifact_location=config.MLFLOW_ARTIFACTS.as_uri())


def git_revision() -> str:
    """Commit courant, suffixé de `-dirty` si l'arbre de travail a des modifications ; `unknown` hors git."""
    try:
        commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=config.ROOT, capture_output=True, text=True,
                                check=True).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=config.ROOT,
                               capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"
    return commit + ("-dirty" if dirty else "")


def registered_version(name: str, fingerprint: str) -> str | None:
    """Version du modèle `name` déjà enregistrée avec cette empreinte, s'il y en a une."""
    for version in mlflow.MlflowClient().search_model_versions(f"name='{name}'"):
        if version.tags.get("fingerprint") == fingerprint:
            return version.version
    return None


def log_run(experiment_id: str, run_name: str, params: dict, metrics: dict, tags: dict,
            artifact_dirs: dict[str, Path], model, kind: str, metadata: dict, X_example: pd.DataFrame, scores,
            registered_name: str, data: pd.DataFrame | None = None, fingerprint: str | None = None):
    """Un run MLflow complet : réglages, métriques, tags, contenu de chaque dossier de `artifact_dirs` (nom du
    dossier d'artefacts → dossier local), jeu de données, puis le modèle (flavor natif, signature, exemple d'entrée,
    métadonnées). Le modèle est enregistré dans le registre sous `registered_name`, sauf si une version porte déjà
    la même `fingerprint` (empreinte du fichier du modèle) : un réentraînement identique ne crée pas de version.
    Renvoie l'id du run, la version du registre et un booléen vrai si elle vient d'être créée."""
    X_example = X_example.astype("float64")  # entiers en float : une valeur manquante reste admise
    if kind == "xgboost":
        flavor, options = mlflow.xgboost, {}
    else:
        flavor, options = mlflow.sklearn, {"skops_trusted_types": SKOPS_TRUSTED_TYPES[kind]}
    existing = registered_version(registered_name, fingerprint) if fingerprint else None
    with mlflow.start_run(experiment_id=experiment_id, run_name=run_name) as run:
        mlflow.set_tags(tags | {"git_revision": git_revision()} | ({"fingerprint": fingerprint} if fingerprint else {}))
        mlflow.log_params(params)
        mlflow.log_metrics({k: float(v) for k, v in metrics.items() if v is not None and pd.notna(v)})
        for name, folder in artifact_dirs.items():
            mlflow.log_artifacts(str(folder), artifact_path=name)
        if data is not None:
            with warnings.catch_warnings():  # schéma descriptif : l'avertissement sur les entiers vise la signature
                warnings.simplefilter("ignore", UserWarning)
                mlflow.log_input(mlflow.data.from_pandas(data, name="gold"), context="training")
        info = flavor.log_model(model, name="model", registered_model_name=None if existing else registered_name,
                                signature=infer_signature(X_example, scores), input_example=X_example.head(5),
                                metadata=metadata, **options)
        if existing:
            mlflow.set_tag("registered_version", existing)
    if existing:
        return run.info.run_id, existing, False
    version = str(info.registered_model_version)
    if fingerprint:
        mlflow.MlflowClient().set_model_version_tag(registered_name, version, "fingerprint", fingerprint)
    return run.info.run_id, version, True


def load_model(model_uri: str):
    """Recharge un modèle du registre avec son flavor natif (XGBoost ou scikit-learn) et ses métadonnées."""
    info = mlflow.models.get_model_info(model_uri)
    flavor = mlflow.xgboost if "xgboost" in info.flavors else mlflow.sklearn
    return flavor.load_model(model_uri), info.metadata or {}
