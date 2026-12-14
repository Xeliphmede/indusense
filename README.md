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

## Installation

Prérequis : [uv](https://docs.astral.sh/uv/), Python 3.15 (`uv python install 3.15`), Docker ; VS Code avec les
extensions Python et Jupyter pour les notebooks.

```shell
git clone git@github.com:Xeliphmede/indusense.git
cd indusense
uv sync
cp .env.example .env                  # puis remplacer chaque change-me
sudo docker compose up -d db admin    # PostgreSQL, et pgAdmin sur http://localhost:8081
uv run alembic upgrade head           # schémas bronze, silver et gold
```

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
uv run python scripts/run_maintenance_pipeline.py            # données → entraînement → optimisation → évaluation → explicabilité → sauvegarde
uv run python scripts/run_maintenance_pipeline.py --quick    # vérification rapide de la chaîne (2 essais Optuna sur 2 plis)
uv run python scripts/run_maintenance_predict.py          # alertes du dernier modèle enregistré sur le split test, avec leurs raisons
uv run mlflow ui --backend-store-uri sqlite:///mlflow.db   # runs, métriques, figures, modèles : http://localhost:5000
```

`scripts/run_maintenance_pipeline.py` lit le gold publié sur Hugging Face (ou `--gold <parquet>`), entraîne XGBoost sur la cible
« panne dans les 24 h », l'optimise avec Optuna sur des plis temporels du train (le réglage optimisé n'est gardé que
s'il bat celui de départ en validation), fixe le seuil au F2 maximal sur la validation, évalue sur le test, explique
le modèle avec SHAP par famille de features et enregistre tout dans MLflow : paramètres, métriques, figures, raisons
de chaque alerte, durée, énergie et CO₂ de chaque étape (CodeCarbon), et le modèle dans le registre
(`indusense-panne-24h`) avec son seuil. `--help` liste les options (`--model`, `--no-tune`, `--trials`…).
`scripts/run_maintenance_predict.py` écrit ses alertes dans `artifacts/predictions/`.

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

Les notebooks sont versionnés avec leurs sorties : réexécuter avant de committer.

Le skill Claude Code `carte-identite` (`.claude/skills/`) produit et résume une carte d'identité :
`/carte-identite datas/telemetry.csv`.

## Tests

```shell
uv run pytest                         # tout, dont l'intégration PostgreSQL (bases de test créées puis supprimées)
uv run pytest -m "not integration"    # sans base de données
```

## Structure

```text
datas/                  sources : telemetry.csv, releves_incidents.csv, machine.sql.txt
config/bronze/          contrats d'ingestion (un par table) ; config/schema/ : leur JSON Schema
src/indusense/
  reading.py, inference.py, stats.py, sql.py, profile.py, card.py   carte d'identité
  bronze/               contrats, validation, chargement            (docs/bronze.md)
  silver/               typage, dédoublonnage, fidélité, rapports   (docs/silver.md)
  gold/                 cibles, découpage, scaling, variables       (docs/gold.md)
  maintenance/          modélisation : data, model, train, tune, carbon, explain, evaluate
  config.py             chemins, graine, pays CodeCarbon, source du gold, MLflow
  pipeline.py, cli.py, settings.py
scripts/                train.py (chaîne d'entraînement complète), predict.py (alertes d'un modèle enregistré)
migrations/             migrations Alembic des schémas bronze, silver et gold
docs/                   documentation des couches, ADR, supports de cours
tests/                  tests pytest
*.ipynb                 notebooks
artifacts/              cartes, rapports et prédictions générés (non versionnés)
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
| `scikit-learn`, `xgboost` | Modèles |
| `optuna` | Optimisation des hyperparamètres |
| `shap` | Explicabilité des prédictions |
| `codecarbon` | Énergie et CO₂ de l'entraînement |
| `mlflow` | Suivi des runs et registre des modèles |
| `matplotlib` | Graphiques |
| `pytest`, `ipykernel` (dev) | Tests, notebooks |

## Contribution

- Ne jamais travailler sur `main` : une branche par incrément (`feat/...`, `fix/...`, `docs/...`).
- Messages de commit au format [Conventional Commits](https://www.conventionalcommits.org/).
- Fusionner dans `main` (`--no-ff`), puis pousser uniquement `main`.
- Un changement de contrat qui modifie le DDL demande une migration Alembic relue et committée.
