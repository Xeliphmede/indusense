---
tags: [sprint-1, gold, versioning]
---
# Sélection, équilibrage et versions

- Comment **SMOTE** crée-t-il de nouveaux exemples ? :: Par interpolation entre des exemples voisins de la classe rare, au lieu de les copier.
- Quelle est la particularité d'**ADASYN** par rapport à SMOTE ? :: Il crée plus d'exemples là où la classe rare est difficile à apprendre.
- Pourquoi retirer des variables **très corrélées** entre elles ? :: Elles apportent la même information : le modèle est plus simple sans elles.
- **Gold Dataset** ::: Le jeu de référence, nettoyé, documenté et versionné, qui sert de base à la modélisation.
- **DVC** ::: L'outil qui versionne les gros fichiers de données à côté de Git.
- Avec DVC, que stocke **Git** ? :: Un petit fichier pointeur `.dvc` avec l'empreinte des données, pas les données elles-mêmes.
- **Reproductibilité** ::: Obtenir le même résultat en relançant le même traitement.

***

Quelle différence entre sélection de variables **filter** et **wrapper** ?
::
- **Filter** : on note chaque variable avec une statistique, sans entraîner le modèle
- **Wrapper** : on entraîne le modèle avec plusieurs jeux de variables et on garde le meilleur

***

Dans quel **ordre** construire un jeu Gold ?
::
1. Jointures
2. Feature engineering (sur le passé seulement)
3. **Split**
4. Imputation et encodage, appris sur le train
5. Rééquilibrage du train si besoin
6. Versionnement

***

Quelles commandes pour **versionner** un jeu de données avec DVC ?
::
```bash
dvc add data/gold_v1.0.parquet
dvc push
git add data/gold_v1.0.parquet.dvc data/.gitignore
git commit -m "data(gold): snapshot v1.0"
```
