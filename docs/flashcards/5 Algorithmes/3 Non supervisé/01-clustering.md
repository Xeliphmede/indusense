---
tags: [algorithmes, clustering]
---
# Clustering

- **K-means** ::: Répartit les points en K groupes, en minimisant la distance au carré entre chaque point et le centre (la moyenne) de son groupe. ^t2tpx5n6n
- **Hierarchical clustering** (CAH) ::: Part d'un groupe par point, puis fusionne pas à pas les deux groupes les plus proches. ^x38rfr76p
- **DBSCAN** ::: Forme des groupes en reliant les points des zones denses, et classe les points isolés comme bruit. ^eswzjgvjq
- **Gaussian mixture** (GMM) ::: Modélise les données comme un mélange de lois normales et donne à chaque point une probabilité d'appartenir à chacune. ^rkmr6hp7h
- Comment choisir **K** dans K-means ? :: Avec la méthode du coude ou le score de silhouette. ^e3w5xyuy2
- Quelles sont les limites de **K-means** ? :: Il faut fixer K, il suppose des groupes à peu près sphériques et de taille comparable, et il est sensible aux valeurs aberrantes. ^dqgigcuvh
- Qu'est-ce qu'un **dendrogramme** ? :: L'arbre des fusions du clustering hiérarchique, que l'on coupe à la hauteur voulue pour obtenir les groupes. ^e5xgc7nhq
- Quels sont les deux paramètres de **DBSCAN** ? :: `eps`, le rayon du voisinage, et `min_samples`, le nombre minimal de points dans ce voisinage pour être un point cœur. ^kyvves93z
- Que représente le **bruit** dans DBSCAN ? :: Les points qui ne sont ni des points cœurs, ni dans le voisinage d'un point cœur : des anomalies potentielles. ^tkmpn65qu

***

Quel clustering choisir pour des groupes de **forme irrégulière**, en nombre **inconnu** ?
::
**DBSCAN** : il accepte des formes quelconques, déduit le nombre de groupes et isole le bruit.

Sa limite : des groupes de densités très différentes (**HDBSCAN** les gère mieux).
^f3dxbrgay

***

Que fait **K-means** à chaque itération ?
::
1. Affecter chaque point au centre le plus proche
2. Déplacer chaque centre à la moyenne de ses points

Et ainsi de suite jusqu'à stabilité.
^sjg245nrm
