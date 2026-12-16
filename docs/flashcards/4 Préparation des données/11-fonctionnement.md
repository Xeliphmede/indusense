---
tags: [données, fonctionnement]
---
# Comment fonctionnent les transformations

- À quoi sert l'**encodage one-hot** ? :: À donner une catégorie à un modèle qui n'accepte que des nombres, sans créer un ordre artificiel entre les valeurs.
- À quoi sert l'**encodage ordinal** ? :: À remplacer une catégorie **ordonnée** (petit, moyen, grand) par un rang (0, 1, 2).
- Que fait **`fit`**, et que fait **`transform`** ? :: `fit` calcule les statistiques sur le train. `transform` les applique, sans les recalculer, à n'importe quel jeu.
- À quoi sert une **transformation logarithmique** ? :: À resserrer une distribution très étalée vers les grandes valeurs, comme des revenus.

***

Comment **SMOTE** calcule-t-il un nouvel exemple ?
::
1. Prendre un exemple $x$ de la classe rare
2. Choisir un de ses k plus proches voisins $x_v$ de la **même classe**
3. Créer un point entre les deux :

$$x_{new} = x + \lambda\,(x_v - x), \quad \lambda \in [0, 1] \text{ au hasard}$$

***

**Standardisation**, **min-max** ou **robuste** : que calcule chacune, et quand l'utiliser ?
::
- **Standardisation** : $\dfrac{x - \mu}{\sigma}$ → choix courant pour les modèles linéaires, SVM et réseaux
- **Min-max** : $\dfrac{x - \min}{\max - \min}$ → quand il faut des valeurs dans $[0, 1]$, comme des pixels
- **Robuste** : $\dfrac{x - \text{médiane}}{IQR}$ → quand il y a des valeurs extrêmes

***

Comment **`TimeSeriesSplit`** découpe-t-il une série en 3 plis ?
::
| Pli | Entraînement | Validation |
|---|---|---|
| 1 | bloc 1 | bloc 2 |
| 2 | blocs 1-2 | bloc 3 |
| 3 | blocs 1-3 | bloc 4 |

La validation est toujours **après** l'entraînement. Le paramètre `gap` ajoute un écart entre les deux.
