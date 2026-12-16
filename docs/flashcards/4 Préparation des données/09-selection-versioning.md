---
tags: [sprint-1, gold, versioning]
---
# Sélection, équilibrage et versions

- Comment **SMOTE** crée-t-il de nouveaux exemples ? :: Par interpolation entre des exemples voisins de la classe rare, au lieu de les copier. ^jmxz3wcux
- Quelle est la particularité d'**ADASYN** par rapport à SMOTE ? :: Il crée plus d'exemples autour des cas rares entourés de voisins de la classe majoritaire, les plus difficiles à apprendre. ^jt8embwgz
- Pourquoi retirer des variables **très corrélées** entre elles ? :: Elles sont redondantes : sans elles, le modèle est plus simple et les coefficients d'un modèle linéaire sont plus stables. ^ahb8mtpbt
- **Gold Dataset** ::: Le jeu de référence, nettoyé, documenté et versionné, qui sert de base à la modélisation. ^fc2ipi2z2
- **DVC** ::: L'outil qui versionne les gros fichiers de données à côté de Git. ^i8bg3pjct
- Avec DVC, que stocke **Git** ? :: Un petit fichier pointeur `.dvc` avec l'empreinte des données, pas les données elles-mêmes. ^p9khr4spk
- **Reproductibilité** ::: Obtenir le même résultat en relançant le même code sur les mêmes données, dans le même environnement. ^q48mfb856

***

Quelle différence entre sélection de variables **filter** et **wrapper** ?
::
- **Filter** : on note chaque variable avec une statistique, sans entraîner le modèle final
- **Wrapper** : on entraîne le modèle avec plusieurs sous-ensembles de variables et on garde celui qui a le meilleur score
^yvvbat3fn

***

Dans quel **ordre** construire un jeu Gold ?
::
1. Jointures
2. Feature engineering (sur le passé seulement)
3. **Split**
4. Imputation et encodage, appris sur le train
5. Rééquilibrage du train si besoin
6. Versionnement
^fxbmyzueu

***

Quelles commandes pour **versionner** un jeu de données avec DVC ?
::
```bash
dvc add data/gold_v1.0.parquet
dvc push
git add data/gold_v1.0.parquet.dvc data/.gitignore
git commit -m "data(gold): snapshot v1.0"
```
^winhw32qp
