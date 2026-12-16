---
tags: [algorithmes, non supervisé]
---
# Réduction, anomalies, associations

- **PCA** (ACP) ::: Résume beaucoup de variables en quelques axes qui gardent le maximum de variance.
- **t-SNE / UMAP** ::: Dessine une carte en 2D où les points proches dans les données restent proches.
- **Isolation Forest** ::: Repère les anomalies : quelques coupes au hasard suffisent à les isoler.
- **Apriori** ::: Trouve les articles souvent achetés ensemble et en tire des règles « si A alors B ».
- Que mesure la **variance expliquée** d'une PCA ? :: La part d'information conservée par les axes gardés.
- Que ne faut-il **pas interpréter** sur une carte t-SNE ? :: Les distances entre groupes et leurs tailles : la carte sert seulement à visualiser.
- Que règle le paramètre **`contamination`** d'Isolation Forest ? :: La part d'anomalies attendue.
- Que signifie un **lift** supérieur à 1 dans une règle d'association ? :: Que A et B sont vraiment associés, plus que par hasard.
- **Local Outlier Factor** (LOF) ::: Repère les points nettement moins entourés que leurs voisins.
- **Isolation Forest** ou **LOF** pour une anomalie *locale* ? :: LOF : il compare la densité d'un point à celle de ses voisins.
