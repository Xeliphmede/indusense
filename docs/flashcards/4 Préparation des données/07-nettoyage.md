---
tags: [sprint-1, nettoyage, outliers]
---
# Manquants et valeurs aberrantes

- **Valeur aberrante** (*outlier*) ::: Une observation très éloignée du reste de la distribution.
- Quelle question poser avant d'**écarter** une valeur aberrante ? :: Est-ce une erreur de mesure ou un cas rare mais réel ? Un cas réel doit être gardé.
- **Imputation** ::: Remplacer une valeur manquante par une valeur estimée.
- Quand préférer la **médiane** à la moyenne pour imputer ? :: Quand la distribution est asymétrique ou contient des valeurs extrêmes : la médiane y est peu sensible.
- Comment fonctionne l'imputation **KNN** ? :: Elle remplace la valeur manquante par la moyenne de cette variable chez les k lignes les plus proches.
- Que fait un **forward fill** ? :: Il reporte la dernière valeur connue sur les valeurs manquantes qui suivent.
- Pourquoi ne pas combler une **longue interruption** dans une série temporelle ? :: On inventerait des valeurs sans rien savoir de ce qui s'est passé pendant ce temps.
- Quel graphique montre vite les **valeurs aberrantes** ? :: La boîte à moustaches (*boxplot*).
- Qu'est-ce que le **clipping** ? :: Ramener les valeurs situées au-delà d'une borne à cette borne, par exemple au 1er et au 99ᵉ percentile.
- Pourquoi écrire **NULL plutôt que 0** pour une valeur inconnue ? :: 0 est une vraie valeur : il fausserait les statistiques et le modèle croirait la valeur connue.

***

Comment repérer un outlier avec le **Z-score** et avec l'**IQR** ?
::
- **Z-score** : $\left|\dfrac{x - \mu}{\sigma}\right| > 3$ (seuil courant)
- **IQR** : $x < Q_1 - 1{,}5 \times IQR$ ou $x > Q_3 + 1{,}5 \times IQR$, avec $IQR = Q_3 - Q_1$

L'IQR est plus robuste : les valeurs extrêmes faussent la moyenne et l'écart-type, pas les quartiles.

***

Quelle différence entre un **doublon exact** et un **doublon de clé** ?
::
- **Doublon exact** : toutes les colonnes sont identiques → on garde une ligne, sans perte d'information
- **Doublon de clé** : même clé, valeurs différentes → il faut une règle de choix écrite
