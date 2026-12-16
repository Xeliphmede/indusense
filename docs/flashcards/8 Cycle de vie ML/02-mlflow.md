---
tags: [sprint-2, mlflow]
---
# MLflow

- À quoi sert **MLflow** ? :: À retrouver quel modèle a été entraîné, avec quels réglages, sur quelles données et avec quels résultats.
- MLflow : qu'est-ce qu'un **run** ? :: Une exécution datée et identifiée, avec ses params, metrics, artifacts et tags.
- MLflow : qu'est-ce qu'un **experiment** ? :: Un groupe de runs.
- MLflow : différence entre **param** et **metric** ? :: Param : un hyperparamètre fixe, loggé avant l'entraînement. Metric : un nombre mesuré, qui peut évoluer.
- MLflow : qu'est-ce qu'un **artifact** ? :: Un fichier produit par un run : modèle, figure, CSV…
- À quoi sert le **Model Registry** ? :: À gérer les versions du modèle et leur statut.
- Que fait **`mlflow.sklearn.autolog()`** ? :: Il enregistre automatiquement réglages, métriques et modèle.
- MLflow : à quoi sert un **tag** ? :: À ajouter du contexte libre à un run : auteur, branche, version du dataset.
- MLflow : quelle fonction pour **comparer des runs** en Python ? :: `mlflow.search_runs()`
- Pourquoi enregistrer le **hash du dataset** ? :: Pour savoir si les données ont changé entre deux runs.

***

Citer les **quatre statuts** d'un modèle dans la registry.
::
None → **Staging** (en test) → **Production** (en service) → **Archived** (retraité)

***

Que tester avant de passer un modèle en **production** ?
::
1. Il se charge depuis la registry
2. Il prédit une ligne et un lot, au bon format
3. Son recall dépasse le seuil fixé avec le métier

***

Que faut-il enregistrer pour qu'un run soit **reproductible** ?
::
- Les graines aléatoires
- L'empreinte (hash) du dataset
- Les versions des librairies

***

Compléter ce code pour enregistrer un **réglage**, une **métrique** et un **fichier** :

```python
with mlflow.start_run():
    mlflow.???("max_depth", 10)
    mlflow.???("recall", 0.82)
    mlflow.???("shap.png")
```
::
```python
with mlflow.start_run():
    mlflow.log_param("max_depth", 10)
    mlflow.log_metric("recall", 0.82)
    mlflow.log_artifact("shap.png")
```

***

Quelle différence entre modèle **champion** et **challenger** ?
::
- **Champion** : le modèle en production
- **Challenger** : le nouveau candidat

Le challenger remplace le champion seulement si l'évaluation montre qu'il fait **mieux**.
