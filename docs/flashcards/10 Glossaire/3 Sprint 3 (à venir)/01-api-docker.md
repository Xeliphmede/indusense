---
tags: [glossaire, sprint-3, api, docker]
---
# API, CI/CD et conteneurs

- **API** ::: Une interface qui définit comment un programme peut utiliser les fonctions d'un autre.
- **Endpoint** ::: Une URL d'une API, associée à une méthode HTTP et à une action, comme `POST /predict`.
- **FastAPI** ::: Le framework Python qui sert à créer une API web.
- **Pydantic** ::: La bibliothèque Python qui valide les données d'entrée et de sortie à partir de types.
- **Intégration continue** (CI) ::: Lancer automatiquement les tests et les vérifications à chaque modification du code.
- **Déploiement continu** (CD) ::: Mettre automatiquement en production chaque version qui passe les vérifications.
- **Linter** ::: Un outil qui repère les erreurs et les problèmes de style dans le code, comme Ruff.
- **Conteneur** ::: Une instance isolée d'une image, qui exécute une application avec ses dépendances en partageant le noyau de la machine hôte.
- **Image Docker** ::: Le modèle en lecture seule (application, dépendances, système de fichiers) à partir duquel on lance un conteneur.
- **Dockerfile** ::: Le fichier qui décrit, étape par étape, comment construire une image Docker.
- **Docker Compose** ::: L'outil qui décrit et lance ensemble plusieurs conteneurs, à partir d'un fichier YAML.
- **Smoke test** ::: Un test rapide qui vérifie que le service démarre et répond.
- **Orchestration** ::: Automatiser l'enchaînement des tâches d'un pipeline : ordre, planification, reprise sur erreur.
