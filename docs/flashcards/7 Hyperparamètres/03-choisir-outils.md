---
tags: [hyperparamètres, optuna]
---
# Choisir, et utiliser les outils

- Quelle méthode pour un entraînement de **quelques secondes** et 3 réglages au plus ? :: Grid search.
- Quelle méthode pour un entraînement **rapide** et plus de 3 réglages ? :: Random search.
- Quelle méthode pour un entraînement de **plusieurs minutes** ? :: TPE ou optimisation bayésienne, avec pruning si le modèle progresse par étapes.
- Quelle méthode pour optimiser **plusieurs objectifs** à la fois ? :: NSGA-II.
- Optuna : qu'est-ce qu'une **study** ? :: La campagne complète de recherche.
- Optuna : qu'est-ce qu'un **trial** ? :: Un essai, c'est-à-dire un jeu de réglages entraîné et noté.
- Optuna : à quoi sert le **sampler** ? :: À proposer les réglages de l'essai suivant (TPE par défaut).
- Optuna : à quoi sert le **pruner** ? :: À couper tôt les essais sans avenir.
- Que règle **`n_iter`** dans `RandomizedSearchCV` ? :: Le nombre de combinaisons tirées au hasard.

***

Quelle stratégie **par défaut** pour optimiser un modèle ?
::
1. **Random search** pour une première passe
2. **Optuna (TPE + pruning)** dès que l'entraînement dépasse quelques secondes
