---
tags: [sprint-1, etl, sql]
---
# ETL et base de données

- **ETL** ::: *Extract, Transform, Load* : extraire les données, les transformer, puis les charger dans une base.
- **ORM** ::: Un outil qui permet de manipuler une base de données avec des objets du langage, comme SQLAlchemy en Python.
- **Migration** (base de données) ::: Un script versionné qui fait évoluer le schéma et permet de revenir en arrière.
- Quel outil gère les **migrations** avec SQLAlchemy ? :: Alembic.
- **Clé primaire** ::: La ou les colonnes qui identifient une ligne de façon unique.
- **Clé étrangère** ::: Une colonne qui référence la clé d'une autre table et garantit la cohérence entre les deux.
- À quoi sert un **index** en base de données ? :: À accélérer les recherches sur une colonne.
- **Idempotent** (pipeline) ::: Que l'on peut rejouer sans créer de doublon ni changer le résultat.
- Pourquoi charger les données en **une seule transaction** ? :: Au moindre échec, tout est annulé : pas de chargement à moitié fait.

***

Que contient un **rapport d'ingestion** ?
::
- Le ratio de doublons
- Les échecs de conversion de type
- Les lignes écartées, avec leur motif
- Le dictionnaire de données
