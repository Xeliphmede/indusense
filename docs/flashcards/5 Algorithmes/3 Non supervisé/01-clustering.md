---
tags: [algorithmes, clustering]
---
# Clustering

- **K-means** ::: Répartit les points en K groupes autour de K centres.
- **Hierarchical clustering** (CAH) ::: Fusionne pas à pas les groupes les plus proches et construit un arbre de groupes.
- **DBSCAN** ::: Relie les points des zones denses en groupes et met les points isolés de côté.
- **Gaussian mixture** (GMM) ::: Voit les données comme des cloches superposées et donne à chaque point une probabilité d'appartenir à chacune.
- Comment choisir **K** dans K-means ? :: Avec la méthode du coude ou le score de silhouette.
- Quelles sont les limites de **K-means** ? :: Il faut fixer K, les groupes doivent être ronds, et il est sensible aux valeurs aberrantes.
- Qu'est-ce qu'un **dendrogramme** ? :: L'arbre des fusions du clustering hiérarchique, que l'on coupe à la hauteur voulue pour obtenir les groupes.
- Quels sont les deux paramètres de **DBSCAN** ? :: `eps`, le rayon du voisinage, et `min_samples`, le nombre de voisins pour être un point cœur.
- Que représente le **bruit** dans DBSCAN ? :: Un point isolé, dans aucun groupe : une anomalie potentielle.

***

Quel clustering choisir pour des groupes de **forme irrégulière**, en nombre **inconnu** ?
::
**DBSCAN** : il accepte des formes quelconques, trouve seul le nombre de groupes et isole le bruit.

***

Que fait **K-means** à chaque itération ?
::
1. Affecter chaque point au centre le plus proche
2. Déplacer chaque centre à la moyenne de ses points

Et ainsi de suite jusqu'à stabilité.
