# Points d'entrée du projet : `make <cible>` (make help pour la liste).
HORIZON ?= 24
TRIALS ?= 40

.PHONY: help install lint test check pipeline tune predict vision vision-predict mlflow

# photos à contrôler avec vision-predict (défaut : images de test de metal_nut)
IMAGES ?=

help:  ## liste les cibles
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F ':.*## ' '{printf "  %-15s %s\n", $$1, $$2}'

install:  ## installe les dépendances (groupes dev et ml)
	uv sync

lint:  ## vérifie le code (ruff)
	uv run ruff check src scripts tests

test:  ## lance les tests
	uv run pytest -q

check: lint test  ## lint puis tests, comme la CI

pipeline:  ## entraîne, évalue, explique et enregistre le modèle (HORIZON=24)
	uv run python scripts/run_maintenance_pipeline.py --horizon $(HORIZON)

tune:  ## idem, avec une étude Optuna de TRIALS essais
	uv run python scripts/run_maintenance_pipeline.py --horizon $(HORIZON) --tune --n-trials $(TRIALS)

predict:  ## alertes expliquées avec le modèle de models/
	uv run python scripts/run_maintenance_predict.py --horizon $(HORIZON)

vision:  ## défauts visuels : entraîne PatchCore et l'auto-encodeur, évalue, enregistre
	uv run --group dl python scripts/run_vision_pipeline.py

vision-predict:  ## contrôle des photos (IMAGES="dossier/ photo.png")
	uv run --group dl python scripts/run_vision_predict.py $(IMAGES)

mlflow:  ## interface MLflow sur http://127.0.0.1:5000 (Ctrl+C pour arrêter)
	uv run mlflow ui --backend-store-uri sqlite:///mlflow.db --host 127.0.0.1 --port 5000
