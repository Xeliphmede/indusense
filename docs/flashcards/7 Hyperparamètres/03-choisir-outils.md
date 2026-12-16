---
tags: [hyperparamètres, optuna]
---
# Choisir, et utiliser les outils

- Quelle méthode pour un entraînement de **quelques secondes** et 3 réglages au plus ? :: Grid search.
- Quelle méthode pour un entraînement **rapide** et plus de 3 réglages ? :: Random search.
- Quelle méthode pour un entraînement de **plusieurs minutes** ? :: TPE ou optimisation bayésienne, avec pruning si le modèle donne des scores intermédiaires.
- Quelle méthode pour optimiser **plusieurs objectifs** à la fois ? :: Un algorithme multi-objectif comme **NSGA-II** : il donne un ensemble de compromis, le *front de Pareto*.
- Optuna : qu'est-ce qu'une **study** ? :: Une campagne d'optimisation : l'ensemble des essais menés pour un même objectif.
- Optuna : qu'est-ce qu'un **trial** ? :: Un essai, c'est-à-dire un jeu de réglages entraîné et noté.
- Optuna : à quoi sert le **sampler** ? :: À proposer les réglages de l'essai suivant (TPE par défaut).
- Optuna : à quoi sert le **pruner** ? :: À interrompre tôt les essais peu prometteurs (`MedianPruner` par défaut).
- Que règle **`n_iter`** dans `RandomizedSearchCV` ? :: Le nombre de combinaisons tirées au hasard.

***

Quelle stratégie **par défaut** pour optimiser un modèle ?
::
1. **Random search** pour une première passe
2. **Optuna (TPE + pruning)** dès que l'entraînement dépasse quelques secondes
