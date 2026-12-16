---
tags: [sprint-1, etl, sql]
---
# ETL et base de données

- **ETL** ::: *Extract, Transform, Load* : extraire les données, les transformer, puis les charger dans leur destination (base, entrepôt de données).
- **ORM** ::: *Object-Relational Mapping* : fait correspondre les tables d'une base à des classes du langage, comme SQLAlchemy en Python.
- **Migration** (base de données) ::: Un script versionné qui fait évoluer le schéma d'une base, en général réversible.
- Quel outil gère les **migrations** avec SQLAlchemy ? :: Alembic.
- **Clé primaire** ::: La ou les colonnes qui identifient chaque ligne de façon unique, sans valeur NULL.
- **Clé étrangère** ::: Une ou plusieurs colonnes dont la valeur doit exister comme clé dans une autre table (intégrité référentielle).
- À quoi sert un **index** en base de données ? :: À accélérer les recherches sur une ou plusieurs colonnes, au prix d'écritures plus lentes et d'espace disque.
- **Idempotent** (pipeline) ::: Que l'on peut relancer plusieurs fois en obtenant le même état final qu'avec une seule exécution.
- Pourquoi charger les données en **une seule transaction** ? :: Pour l'**atomicité** : tout est enregistré, ou rien ne l'est en cas d'échec.

***

Que contient un **rapport d'ingestion** ?
::
- Le nombre de lignes reçues et chargées
- Les doublons
- Les échecs de conversion de type
- Les lignes écartées, avec leur motif
