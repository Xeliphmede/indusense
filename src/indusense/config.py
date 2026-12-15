"""Configuration centrale de la modélisation : chemins, graine, pays de CodeCarbon, source du gold, MLflow.

Aucun chemin n'est codé en dur ailleurs : tout part de la racine du projet, quel que soit le dossier de lancement.
Les modules lisent ces valeurs à l'appel (`config.MODELS_DIR`…), ce qui permet de les surcharger en test.
"""

from indusense.settings import PROJECT_ROOT

ROOT = PROJECT_ROOT
RAW_DIR = ROOT / "datas"  # fichiers sources (CSV, script SQL)
MODELS_DIR = ROOT / "models"  # modèles sauvegardés par les pipelines (non versionné)
REPORTS_DIR = ROOT / "reports"  # tableaux et rapports des pipelines (non versionné)
FIGURES_DIR = REPORTS_DIR / "figures"
MVTEC_DIR = RAW_DIR / "mvtec"  # images MVTec AD, une catégorie par sous-dossier (non versionné)

RANDOM_SEED = 42
COUNTRY_ISO_CODE = "FRA"  # mix électrique utilisé par CodeCarbon (France : bas carbone)

GOLD_URL = "hf://datasets/dacodemaniak/indusense/gold_dataset_20260622-080603.parquet"

MLFLOW_TRACKING_URI = f"sqlite:///{ROOT / 'mlflow.db'}"
MLFLOW_ARTIFACTS = ROOT / "mlruns"
MLFLOW_EXPERIMENT = "indusense"

SHAP_SAMPLE = 5000  # lignes de validation expliquées par SHAP (échantillon tiré avec RANDOM_SEED)
