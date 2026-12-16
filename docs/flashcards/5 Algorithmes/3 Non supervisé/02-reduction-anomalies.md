---
tags: [algorithmes, non supervisé]
---
# Réduction, anomalies, associations

- **PCA** (ACP) ::: Projette les données sur quelques axes orthogonaux, combinaisons linéaires des variables, qui conservent le maximum de variance.
- **t-SNE / UMAP** ::: Projettent les données en 2D ou 3D en préservant surtout les voisinages : les points proches restent proches.
- **Isolation Forest** ::: Détecte les anomalies avec des arbres aux coupes aléatoires : une anomalie est isolée en moins de coupes qu'un point normal.
- **Apriori** ::: Trouve les ensembles d'éléments souvent présents ensemble et en tire des règles « si A alors B ».
- Que mesure la **variance expliquée** d'une PCA ? :: La part de la variance totale des données conservée par les axes gardés.
- Que ne faut-il **pas interpréter** sur une carte t-SNE ? :: Les distances entre groupes et leurs tailles : la carte sert seulement à visualiser.
- Que règle le paramètre **`contamination`** d'Isolation Forest ? :: La proportion d'anomalies attendue, qui fixe le seuil de décision.
- Que signifie un **lift** supérieur à 1 dans une règle d'association ? :: A et B apparaissent ensemble plus souvent que s'ils étaient indépendants.
- **Local Outlier Factor** (LOF) ::: Repère les points dont la densité locale est nettement plus faible que celle de leurs voisins.
- **Isolation Forest** ou **LOF** pour une anomalie *locale* ? :: LOF : il compare la densité d'un point à celle de ses voisins.
