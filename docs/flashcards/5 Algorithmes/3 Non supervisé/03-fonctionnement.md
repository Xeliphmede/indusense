---
tags: [algorithmes, non supervisé, fonctionnement]
---
# À quoi ils servent, comment ils fonctionnent

- À quoi sert le **clustering** ? :: À découvrir des groupes d'exemples semblables sans étiquette, par exemple des profils de clients.
- À quoi sert **K-means++** ? :: À choisir des centres de départ éloignés les uns des autres : K-means converge plus vite et vers une meilleure solution.
- Qu'est-ce que l'**inertie** dans K-means ? :: La somme des distances au carré entre chaque point et le centre de son groupe. K-means cherche à la minimiser.
- À quoi sert la **PCA** ? :: À réduire le nombre de variables, visualiser les données et supprimer les redondances avant un autre modèle.
- À quoi sert la **méthode du coude** ? :: À choisir K : on trace l'inertie selon K et on garde le point où elle cesse de baisser nettement.
- Comment la **CAH** mesure-t-elle la distance entre deux groupes ? :: Par un critère de liaison : *single* (points les plus proches), *complete* (les plus éloignés), *average* (moyenne) ou *Ward* (plus faible hausse de variance interne).

***

Comment se calcule le **score de silhouette**, et à quoi sert-il ?
::
$$s = \frac{b - a}{\max(a, b)}$$

- $a$ : distance moyenne aux points de **son** groupe
- $b$ : distance moyenne aux points du groupe voisin **le plus proche**

Il juge la qualité des groupes : proche de 1, bien séparés ; 0, à la frontière ; négatif, point sans doute mal placé.

***

Comment **DBSCAN** construit-il ses groupes ?
::
1. Compter les points dans un rayon `eps` autour de chaque point
2. Au moins `min_samples` → **point cœur**
3. Relier les points cœurs voisins en un même groupe
4. Y rattacher les points voisins d'un cœur (points **frontière**)
5. Le reste est du **bruit**

***

Comment un **Gaussian mixture** est-il ajusté ?
::
Par l'algorithme **EM**, qui alterne deux étapes jusqu'à stabilité :

- **E** : calculer la probabilité que chaque point vienne de chaque loi normale
- **M** : recalculer la moyenne, la covariance et le poids de chaque loi avec ces probabilités

***

Comment la **PCA** trouve-t-elle ses axes ?
::
1. Centrer les variables (et souvent les standardiser)
2. Calculer leur matrice de covariance
3. En extraire les **vecteurs propres** (les axes) et les **valeurs propres** (la variance portée par chacun)
4. Garder les axes de plus forte variance et y projeter les données

***

Comment **t-SNE** construit-il sa carte ?
::
1. Transformer les distances d'origine en **probabilités de voisinage**
2. Placer les points en 2D et y calculer les mêmes probabilités
3. Déplacer les points pour réduire l'écart entre les deux (divergence KL)

La **perplexité** règle à peu près le nombre de voisins pris en compte.

***

Comment **Isolation Forest** note-t-elle un point ?
::
1. Construire de nombreux arbres : variable au hasard, coupe au hasard
2. Compter les coupes nécessaires pour **isoler** le point
3. Faire la moyenne sur tous les arbres

Chemin court → point facile à isoler → **anomalie** probable.

***

Comment **LOF** repère-t-il une anomalie locale ?
::
1. Estimer la densité autour du point, avec ses k voisins
2. Estimer celle autour de chacun de ces voisins
3. Calculer le rapport : densité des voisins ÷ densité du point

Environ 1 → normal. Nettement supérieur à 1 → anomalie.

***

Que mesurent **support**, **confiance** et **lift** d'une règle « si A alors B » ?
::
- **Support** : part des cas qui contiennent A et B
- **Confiance** : part des cas avec A qui contiennent aussi B
- **Lift** : confiance ÷ fréquence de B

Apriori va vite grâce à une règle simple : si un ensemble est rare, tous ceux qui le contiennent le sont aussi.
