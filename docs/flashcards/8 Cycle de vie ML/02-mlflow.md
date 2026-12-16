---
tags: [sprint-2, mlflow]
---
# MLflow

- À quoi sert **MLflow** ? :: À suivre les expériences (réglages, données, métriques, fichiers) et à gérer les versions des modèles.
- MLflow : qu'est-ce qu'un **run** ? :: Une exécution datée et identifiée, avec ses params, metrics, artifacts et tags.
- MLflow : qu'est-ce qu'un **experiment** ? :: Un groupe de runs qui portent sur un même sujet, pour les comparer.
- MLflow : différence entre **param** et **metric** ? :: Param : une valeur d'entrée fixe pour le run, comme un hyperparamètre. Metric : un nombre mesuré, qui peut être enregistré à chaque étape.
- MLflow : qu'est-ce qu'un **artifact** ? :: Un fichier produit par un run : modèle, figure, CSV…
- À quoi sert le **Model Registry** ? :: À centraliser les versions d'un modèle, avec leurs alias, leurs tags et le run d'origine.
- Que fait **`mlflow.sklearn.autolog()`** ? :: Il enregistre automatiquement réglages, métriques et modèle.
- MLflow : à quoi sert un **tag** ? :: À ajouter du contexte libre à un run : auteur, branche, version du dataset.
- MLflow : quelle fonction pour **comparer des runs** en Python ? :: `mlflow.search_runs()`
- Pourquoi enregistrer le **hash du jeu de données** ? :: Pour savoir si les données ont changé entre deux runs.

***

Dans MLflow, par quoi remplacer les anciens **stages** (Staging, Production, Archived) ?
::
Par des **alias** et des **tags** : les stages sont **dépréciés** depuis MLflow 2.9.

Un alias désigne une version du modèle, par exemple `models:/mon_modele@champion`.

***

Que tester avant de passer un modèle en **production** ?
::
1. Il se charge depuis la registry
2. Il prédit une ligne et un lot, au bon format
3. Sa métrique principale atteint le seuil fixé avec le métier
4. Il fait au moins aussi bien que le modèle en service

***

Que faut-il enregistrer pour qu'un run soit **reproductible** ?
::
- La version du **code** (commit Git)
- L'empreinte (hash) des **données**
- Les **hyperparamètres** et les graines aléatoires
- Les versions des **librairies**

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
