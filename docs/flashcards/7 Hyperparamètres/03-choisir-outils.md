---
tags: [hyperparamètres, optuna]
---
# Choisir, et utiliser les outils

- Quelle méthode pour un entraînement de **quelques secondes** et 3 réglages au plus ? :: Grid search. ^pvcacsnjk
- Quelle méthode pour un entraînement **rapide** et plus de 3 réglages ? :: Random search. ^cssmatrfh
- Quelle méthode pour un entraînement de **plusieurs minutes** ? :: TPE ou optimisation bayésienne, avec pruning si le modèle donne des scores intermédiaires. ^rztbm8aja
- Quelle méthode pour optimiser **plusieurs objectifs** à la fois ? :: Un algorithme multi-objectif comme **NSGA-II** : il donne un ensemble de compromis, le *front de Pareto*. ^a8b9j9a2w
- Optuna : qu'est-ce qu'une **study** ? :: Une campagne d'optimisation : l'ensemble des essais menés pour un même objectif. ^z7ijqqnmm
- Optuna : qu'est-ce qu'un **trial** ? :: Un essai, c'est-à-dire un jeu de réglages entraîné et noté. ^uayk38jc2
- Optuna : à quoi sert le **sampler** ? :: À proposer les réglages de l'essai suivant (TPE par défaut). ^qdb6eu4fc
- Optuna : à quoi sert le **pruner** ? :: À interrompre tôt les essais peu prometteurs (`MedianPruner` par défaut). ^qtw87z5yq
- Que règle **`n_iter`** dans `RandomizedSearchCV` ? :: Le nombre de combinaisons tirées au hasard. ^jddxtjujh

***

Quelle stratégie **par défaut** pour optimiser un modèle ?
::
1. **Random search** pour une première passe
2. **Optuna (TPE + pruning)** dès que l'entraînement dépasse quelques secondes
^y5zz7nwrk
