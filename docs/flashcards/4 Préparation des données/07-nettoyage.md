---
tags: [sprint-1, nettoyage, outliers]
---
# Manquants et valeurs aberrantes

- **Valeur aberrante** (*outlier*) ::: Une observation très éloignée des autres.
- Quelle question poser avant d'**écarter** une valeur aberrante ? :: Est-elle plausible ? Rare mais réelle, elle peut annoncer une panne.
- **Imputation** ::: Remplacer une valeur manquante par une valeur estimée.
- Quand préférer la **médiane** à la moyenne pour imputer ? :: Quand il y a des valeurs extrêmes : la médiane y est peu sensible.
- Comment fonctionne l'imputation **KNN** ? :: Elle estime la valeur manquante à partir des lignes les plus ressemblantes.
- Que fait un **forward fill** ? :: Il reprend la dernière valeur connue.
- Pourquoi ne pas combler une **longue coupure** de capteur ? :: On inventerait de l'activité pendant que la machine est peut-être à l'arrêt.
- Quel graphique montre vite les **valeurs aberrantes** ? :: La boîte à moustaches (*boxplot*).
- Qu'est-ce que le **clipping** ? :: Ramener les valeurs extrêmes à une borne, par exemple au 1er et au 99ᵉ percentile.
- Pourquoi écrire **NULL plutôt que 0** pour une valeur inconnue ? :: 0 est une vraie mesure : le modèle croirait que la valeur est connue.

***

Comment repérer un outlier avec le **Z-score** et avec l'**IQR** ?
::
- **Z-score** : la valeur est à plus de 3 écarts-types de la moyenne (seuil courant)
- **IQR** : elle est à plus de 1,5 × IQR sous Q1 ou au-dessus de Q3

L'IQR résiste mieux aux valeurs extrêmes.

***

Deux lignes ont la même machine et la même heure, avec des mesures presque égales. Quelle est la **règle InduSense** ?
::
Garder la ligne la **plus complète**, puis la première du fichier.

On ne fusionne rien, et la ligne écartée est consignée.
