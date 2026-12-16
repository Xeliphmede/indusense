# InduSense

Projet de formation IA : prédire les pannes de machines industrielles 6, 12, 18 ou 24 heures à l'avance, à partir
de la télémétrie horaire, des incidents déclarés par les opérateurs et de la maintenance.

Les données suivent une architecture **medallion** dans PostgreSQL, sous un même `batch_id` d'une couche à l'autre :

| Étape | Rôle | Documentation |
| --- | --- | --- |
| Carte d'identité | Profil Markdown et JSON de chaque fichier source (taille, charset, types, statistiques) | ci-dessous |
| Bronze | Fichiers chargés tels quels, en texte, pilotés par un contrat JSON | [`docs/bronze.md`](docs/bronze.md) |
| Silver | Typage sans perte, dédoublonnage, contrôle de fidélité au bronze | [`docs/silver.md`](docs/silver.md), [dictionnaire](docs/silver_dictionary.md) |
| Gold | Jeu d'apprentissage : découpage chronologique, mesures standardisées, valeurs aberrantes, variables sur le passé, cibles | [`docs/gold.md`](docs/gold.md), [sélection des variables](docs/feature_selection.md) |

La démarche d'ensemble, de la définition de la cible au modèle, est résumée dans
[`docs/procedure.md`](docs/procedure.md). Les décisions d'architecture sont dans [`docs/adr/`](docs/adr/) :
définition de la cible (001), doctrine bronze (002), fuseau horaire (003), dédoublonnage silver (004).

Le modèle retenu, ses usages, ses résultats et ses limites sont décrits dans sa
[model card](docs/model_cards/xgboost_24h.md), au format Hugging Face.

## Installation

Prérequis : [uv](https://docs.astral.sh/uv/), Python 3.14 (`uv python install 3.14`), Docker ; VS Code avec les
extensions Python et Jupyter pour les notebooks.

```shell
git clone git@github.com:Xeliphmede/indusense.git
cd indusense
uv sync                               # dépendances du projet, de dev et du groupe ml (maintenance prédictive)
cp .env.example .env                  # puis remplacer chaque change-me
sudo docker compose up -d db admin    # PostgreSQL, et pgAdmin sur http://localhost:8081
uv run alembic upgrade head           # schémas bronze, silver et gold
```

Les bibliothèques de modélisation (scikit-learn, XGBoost, Optuna, SHAP, CodeCarbon, MLflow, matplotlib) forment le
groupe `ml`, installé par défaut ; `uv sync --group ml` le réinstalle après un `uv sync --no-default-groups`.

Le Deep Learning (TensorFlow, Albumentations, OpenCV, scikit-image, Pillow) forme le groupe `dl`, non installé par
défaut car volumineux : `uv sync --group dl`. Un `uv sync` sans `--group dl` le désinstalle. Le projet reste en
Python 3.14 tant que TensorFlow ne publie pas de version pour 3.15.

## Utilisation

```shell
uv run indusense datas/telemetry.csv           # carte d'identité d'un ou plusieurs fichiers (CSV, TSV, SQL)
uv run indusense bronze validate               # valider les contrats config/bronze/*.json
uv run indusense pipeline                      # nouveau batch : bronze, puis silver, puis gold
uv run indusense silver cast <batch_id>        # retyper un batch bronze existant
uv run indusense silver dictionary             # régénérer docs/silver_dictionary.md
uv run indusense gold build [--batch-id <id>]  # reconstruire le gold d'un batch (défaut : le dernier typé)
```

### Entraîner et prédire

```shell
uv run python scripts/run_maintenance_pipeline.py --horizon 24                    # réglages de départ
uv run python scripts/run_maintenance_pipeline.py --horizon 24 --tune --n-trials 40   # avec optimisation Optuna
uv run python scripts/run_maintenance_pipeline.py --no-mlflow                     # sans run MLflow
uv run python scripts/run_maintenance_pipeline.py --quick --no-carbon             # vérification rapide
uv run python scripts/run_maintenance_predict.py                                  # alertes du modèle de models/ sur le split test
```

Raccourcis : `make pipeline`, `make tune` (`TRIALS=40`), `make predict`, `make mlflow`, avec `HORIZON=24` par
défaut ; `make help` les liste.

`scripts/run_maintenance_pipeline.py` lit le gold publié sur Hugging Face (ou `--gold <parquet>`), puis :

1. entraîne XGBoost et ses deux baselines (régression logistique, Random Forest) sur la cible « panne dans les
   24 h », chacun mesuré par CodeCarbon ;
2. avec `--tune`, optimise le modèle retenu avec Optuna (TPE, élagage des essais sans avenir, `--n-trials`,
   `--timeout`, `--space large|narrow`) sur des plis temporels du train ; le réglage optimisé n'est gardé que s'il
   bat celui de départ en PR-AUC de validation ;
3. fixe le seuil au F2 maximal sur la validation, évalue sur le test (métriques par heure et Recall par panne avec
   12 h d'avance) et dresse le tableau d'arbitrage performance / CO₂ / interprétabilité ;
4. explique le modèle avec SHAP sur un échantillon de validation (top 10, beeswarm, waterfall, dependence) ; donne
   à chaque alerte un type (**rechute** : incidents récents, **capteur**, **contexte** : maintenance, production),
   la fiabilité de ce type mesurée en validation (part des alertes suivies d'une panne) et les features décisives
   avec leur valeur ;
5. sauvegarde le modèle dans `models/`, les rapports dans `reports/maintenance/<h>h/` (`baseline.csv`,
   `arbitrage.csv`, `stages.csv`, `emissions.csv`, `top_features.csv`, `alert_types.csv`, `alert_reasons.csv`,
   `metrics.json`…) et les
   figures dans `reports/figures/maintenance/<h>h/`, en écrasant l'exécution précédente : deux exécutions donnent
   les mêmes résultats ;
6. sauf `--no-mlflow`, enregistre tout dans un run MLflow et le modèle dans le registre (`indusense-panne-24h`) ;
   un modèle identique au dernier enregistré (même empreinte SHA-256) ne crée pas de nouvelle version.

`--help` liste les options. `scripts/run_maintenance_predict.py` écrit ses alertes dans `reports/predictions/` ;
`--model-uri models:/indusense-panne-24h/latest` prend le modèle du registre MLflow au lieu de `models/`.

### Consulter les runs (MLflow)

```shell
uv run mlflow ui --backend-store-uri sqlite:///mlflow.db    # puis ouvrir http://127.0.0.1:5000
```

- Arrêter : `Ctrl+C` dans le terminal qui l'a lancé. Port déjà pris : ajouter `--port 5001`.
- `--backend-store-uri` est nécessaire : les runs sont dans la base SQLite `mlflow.db` à la racine du projet ; sans
  cette option, l'interface lit un dossier `mlruns/` vide et n'affiche aucun run. Les fichiers (figures, rapports,
  modèles) sont dans `mlruns/`.
- Dans l'interface : expérience `indusense` → un run par exécution (`xgboost-24h`), avec ses paramètres, ses
  métriques (`val_*`, `test_*`, `stage_*` pour la durée, l'énergie et le CO₂), ses artefacts (`reports/`,
  `figures/`, `model/`) ; onglet *Models* → `indusense-panne-24h` et ses versions.

### Vision : images MVTec AD (B6)

```shell
uv sync --group dl                                  # TensorFlow, Albumentations, OpenCV, scikit-image, Pillow
uv run python scripts/download_data.py --mvtec      # catégorie metal_nut dans datas/mvtec/ (~165 Mo, non versionné)
```

`tp_deep_learning.ipynb` charge les images en 256×256, les normalise dans `[0, 1]` et réserve 20 % des saines pour la
validation (`src/indusense/vision/dataset.py`), puis augmente les saines d'entraînement avec Albumentations
(`src/indusense/vision/augment.py`) : rotation légère, translation, échelle, éclairage ; pas de retournement, de
changement de teinte, de déformation ni de flou, qui imiteraient les défauts. Figures dans `reports/figures/vision/`.

Un auto-encodeur (3 convolutions, 3 déconvolutions) apprend ensuite à reconstruire les seules saines ; une erreur de
reconstruction supérieure au 99ᵉ centile de la validation déclenche une alerte. Avec un goulot serré (÷ 1 536), l'AUROC
image est de 0,64 : les pièces retournées sont détectées (19 sur 23), les taches et les rayures presque jamais. Avec un
goulot large (÷ 1,5), le modèle recopie les défauts (AUROC 0,31). C'est une référence pédagogique, pas un contrôle
qualité utilisable.

À titre de comparaison, PatchCore (`src/indusense/vision/patchcore.py`, version simplifiée) compare chaque zone de la
pièce à une mémoire de zones saines décrites par un ResNet50 pré-entraîné. Sur les mêmes images et avec la même règle de
seuil : AUROC image de 0,996, 91 défauts trouvés sur 93 (26 pour l'auto-encodeur), 2 fausses alertes sur 22 saines (0 pour
l'auto-encodeur). Les poids ImageNet (95 Mo) sont téléchargés au premier appel, dans `~/.keras/models/`.

Le notebook complet s'exécute en 18 minutes environ sur CPU (24 cœurs). Auto-encodeur et seuil dans
`models/vision_autoencoder_metal_nut.*`, runs MLflow dans l'expérience `indusense-vision`.

#### Pipeline en une commande

```shell
uv run --group dl python scripts/run_vision_pipeline.py                      # PatchCore retenu, auto-encodeur comparé (~4 min)
uv run --group dl python scripts/run_vision_pipeline.py --only               # PatchCore seul (~1 min)
uv run --group dl python scripts/run_vision_pipeline.py --quick --no-mlflow  # vérification rapide, sorties à part
uv run --group dl python scripts/run_vision_predict.py dossier/ photo.png    # contrôle de nouvelles photos
```

Raccourcis : `make vision` et `make vision-predict IMAGES="dossier/"`. `scripts/run_vision_pipeline.py` :

1. télécharge les images si besoin et les contrôle : un masque par défaut, aucune image de test déjà vue à
   l'entraînement. Au moindre problème, il s'arrête sans toucher aux résultats précédents ;
2. entraîne PatchCore et l'auto-encodeur sur les seules saines, et fixe le seuil de chacun sur la validation
   (`--percentile 99`) ;
3. les évalue sur le test et écrit les tableaux dans `reports/vision/` (`comparison.csv`, `by_defect.csv`,
   `thresholds.csv`, `test_scores.csv`, `stages.csv`, `metrics.json`) et les figures dans
   `reports/figures/vision/pipeline/` ;
4. sauvegarde le modèle retenu (`--model`, PatchCore par défaut) dans `models/vision_<modèle>_metal_nut.*`, le relit et
   vérifie qu'il redonne les mêmes scores ;
5. sauf `--no-mlflow`, crée un run dans l'expérience `indusense-vision` et enregistre le modèle
   (`indusense-defauts-visuels`) ; un modèle identique ne crée pas de nouvelle version.

Le modèle retenu est un choix explicite, pas le meilleur score du test : la validation ne contient aucun défaut, et choisir
sur le test fausserait son résultat.

`scripts/run_vision_predict.py` écrit dans `reports/predictions/vision_<horodatage>/` un fichier `alertes.csv` (statut,
score, zone la plus suspecte en pixels) et une heatmap par alerte. Une photo illisible est signalée sans arrêter les autres.
Les photos doivent ressembler à celles de l'entraînement : même pièce, même cadrage, même éclairage.

Chaque commande a un code de sortie 1 en cas d'erreur. Le pipeline ne migre jamais la base : si les contrats ne
correspondent plus au schéma, il le signale et s'arrête.

Les cartes d'identité sont écrites dans `artifacts/ingestion/identities/<AAAAMMJJ>/`, avec le profil JSON qui sert
de base aux contrats bronze. Les rapports d'exécution sont dans `artifacts/ingestion/bronze/` et
`artifacts/ingestion/silver/` (dossier non versionné).

| Notebook | Contenu |
| --- | --- |
| `indusense.ipynb` | Démarche et cartes d'identité des trois fichiers de `datas/` |
| `bronze.ipynb` | Ingestion bronze pas à pas : profils, décisions métier, contrats, validation, chargement, contrôles |
| `silver.ipynb` | Pipeline complet, contrôles du typage et état des lieux des anomalies |
| `gold.ipynb` | Gold du dernier batch : découpage, classes, valeurs aberrantes, NULL, corrélations, pouvoir séparateur, anti-fuite |
| `machine-learning.ipynb` | B5 : cible sans fuite, déséquilibre, régression logistique, XGBoost, Random Forest, métriques, Recall par panne |
| `tuning-grid-search.ipynb`, `tuning-random-search.ipynb`, `tuning-optuna.ipynb` | Trois méthodes d'optimisation des hyperparamètres, sur validation croisée temporelle |
| `feature-importance.ipynb` | Importance interne et par permutation des trois modèles, par famille de capteurs |
| `empreinte-carbone.ipynb` | Énergie et CO₂ de l'entraînement et de l'inférence (CodeCarbon) |
| `explicabilite-shap.ipynb` | Historique : SHAP sur la régression logistique 12-36 h, modèle abandonné |
| `tp_deep_learning.ipynb` | B6 : images MVTec AD `metal_nut` chargées, normalisées, validation réservée ; augmentation Albumentations retenue et écartée ; auto-encodeur, seuil, heatmaps, évaluation ; comparaison avec PatchCore et analyse critique |
| `02_optimisation_explicabilite.ipynb` | B7 : Optuna avec élagage, étude lourde contre frugale, SHAP et types d'alerte, cartographie vers `src/`, arbitrage et recommandation |

Les notebooks de modélisation importent leurs calculs de `src/indusense/maintenance/` et ne gardent que
l'orchestration, les figures et le commentaire. Leurs tableaux vont dans `reports/tuning/` (comparatif des trois
méthodes) et `reports/carbon/` (`emissions.csv`).

Les notebooks sont versionnés avec leurs sorties : réexécuter avant de committer.

Le skill Claude Code `carte-identite` (`.claude/skills/`) produit et résume une carte d'identité :
`/carte-identite datas/telemetry.csv`.

## Tests

```shell
uv run pytest                         # tout, dont l'intégration PostgreSQL (bases de test créées puis supprimées)
uv run pytest -m "not integration"    # sans base de données
make check                            # ruff puis pytest, comme la CI
```

La CI GitHub Actions (`.github/workflows/ci.yml`) lance `ruff` et `pytest` à chaque push sur `main` et sur chaque pull
request ; sans PostgreSQL, les tests d'intégration y sont ignorés. Le pipeline de maintenance y est testé de bout en
bout sur un petit gold synthétique.

## Structure

```text
datas/                  sources : telemetry.csv, releves_incidents.csv, machine.sql.txt ; mvtec/ : images (non versionnées)
config/bronze/          contrats d'ingestion (un par table) ; config/schema/ : leur JSON Schema
src/indusense/
  reading.py, inference.py, stats.py, sql.py, profile.py, card.py   carte d'identité
  bronze/               contrats, validation, chargement            (docs/bronze.md)
  silver/               typage, dédoublonnage, fidélité, rapports   (docs/silver.md)
  gold/                 cibles, découpage, scaling, variables       (docs/gold.md)
  maintenance/          maintenance prédictive : data, model, train, tune, carbon, explain, evaluate, predict
  vision/               défauts visuels MVTec AD : dataset (chargement, normalisation, split, masques), augment,
                        model (auto-encodeur), train (entraînement, MLflow), anomaly (score, seuil, métriques, heatmaps),
                        patchcore (mémoire de zones saines, ResNet50), detector (modèle + seuil : entraîner, sauver, prédire),
                        serving (enveloppe MLflow du détecteur)
  config.py             chemins (models/, reports/), graine, pays CodeCarbon, source du gold, MLflow
  pipeline.py, cli.py, settings.py
scripts/                run_maintenance_pipeline.py (chaîne complète), run_maintenance_predict.py (alertes),
                        run_vision_pipeline.py (défauts visuels, chaîne complète), run_vision_predict.py (photos),
                        download_data.py (images MVTec AD)
migrations/             migrations Alembic des schémas bronze, silver et gold
docs/                   documentation des couches, ADR, supports de cours
tests/                  tests pytest
Makefile                raccourcis : install, lint, test, check, pipeline, tune, predict, vision, vision-predict, mlflow
.github/workflows/      CI : ruff et pytest
*.ipynb                 notebooks
artifacts/              cartes et rapports d'ingestion générés (non versionnés)
models/, reports/       modèles de maintenance et de vision, rapports, figures et prédictions (non versionnés)
mlflow.db, mlruns/      suivi MLflow : runs et modèles enregistrés (non versionnés)
```

## Dépendances

| Paquet | Rôle |
| --- | --- |
| `pandas`, `sqlglot` | Lecture et analyse des données ; analyse du script SQL sans base |
| `sqlalchemy`, `psycopg[binary]`, `alembic` | Accès PostgreSQL et migrations |
| `pydantic-settings` | Configuration lue dans `.env` |
| `jsonschema` | Validation des contrats |
| `pandera` | Contrôle de fidélité du silver au bronze |
| `scikit-learn`, `xgboost` (ml) | Modèles |
| `optuna` (ml) | Optimisation des hyperparamètres |
| `shap` (ml) | Explicabilité des prédictions |
| `codecarbon` (ml) | Énergie et CO₂ de l'entraînement |
| `mlflow` (ml) | Suivi des runs et registre des modèles |
| `matplotlib` (ml) | Graphiques |
| `tensorflow`, `albumentations`, `opencv-python-headless`, `scikit-image`, `pillow` (dl) | Deep Learning sur images |
| `pytest`, `ruff`, `ipykernel` (dev) | Tests, lint, notebooks |

(ml) : groupe de dépendances `ml`, (dev) : groupe `dev`, tous deux installés par `uv sync` ; (dl) : groupe `dl`,
installé par `uv sync --group dl`.

## Contribution

- Ne jamais travailler sur `main` : une branche par incrément (`feat/...`, `fix/...`, `docs/...`).
- Messages de commit au format [Conventional Commits](https://www.conventionalcommits.org/).
- Fusionner dans `main` (`--no-ff`), puis pousser uniquement `main`.
- Un changement de contrat qui modifie le DDL demande une migration Alembic relue et committée.
