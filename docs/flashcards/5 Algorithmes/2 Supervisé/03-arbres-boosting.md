---
tags: [algorithmes, arbres]
---
# Arbres, forêts et boosting

- **Decision tree** ::: Une suite de tests sur les variables, qui mène à une feuille contenant la prédiction.
- **Random forest** ::: De nombreux arbres de décision entraînés indépendamment, dont on agrège les prédictions par vote ou moyenne.
- **Gradient boosting** ::: Des petits arbres ajoutés l'un après l'autre : chacun corrige les erreurs des précédents.
- Comment un **arbre de décision** choisit-il une question ? :: Il teste les séparations possibles et garde celle qui **réduit le plus l'impureté**.
- Quel est le principal défaut d'un **arbre seul** ? :: Sa **variance** élevée : de petits changements dans les données donnent un arbre différent, et il surapprend s'il est trop profond.
- Que veut dire **bagging** ? :: *Bootstrap aggregating* : chaque modèle apprend sur un tirage des lignes avec remise, puis on agrège par vote ou moyenne.
- Qu'ajoute la **random forest** au bagging ? :: À chaque nœud, seule une partie des variables, tirée au hasard, est candidate : les arbres sont moins corrélés.
- Pourquoi une forêt fait-elle **mieux qu'un arbre seul** ? :: Moyenner des arbres peu corrélés compense leurs erreurs : la **variance** baisse.
- Quel est le rôle du **`learning_rate`** dans le boosting ? :: Réduire la contribution de chaque arbre : il faut plus d'arbres, mais le modèle généralise souvent mieux.
- Comment éviter qu'un **boosting** surapprenne ? :: Par l'**early stopping** : arrêter d'ajouter des arbres quand l'erreur de validation ne baisse plus.
- Citer trois bibliothèques de **gradient boosting**. :: XGBoost, LightGBM, CatBoost.
- Que mesure l'**impureté de Gini** ? :: Le mélange des classes dans un nœud : $1 - \sum p_k^2$. Elle vaut 0 si le nœud est pur et est maximale si les classes sont à parts égales (0,5 pour deux classes).
- Quel critère remplace l'impureté dans un arbre de **régression** ? :: La **variance** de la cible dans le nœud, c'est-à-dire l'erreur quadratique moyenne.
- Que prédit une **feuille** d'un arbre de décision ? :: La classe majoritaire (classification) ou la moyenne de la cible (régression) de ses exemples d'entraînement.
- Pourquoi une feuille avec **très peu d'éléments** pose-t-elle problème ? :: Sa prédiction repose sur trop peu d'exemples : elle apprend le bruit et généralise mal.
- Que fait **AdaBoost** entre deux modèles ? :: Il augmente le poids des exemples mal classés, pour que le modèle suivant s'y concentre.
- Qu'apprend chaque nouvel arbre dans le **gradient boosting** ? :: Le **gradient négatif** de la fonction de coût. Avec l'erreur quadratique, ce sont les **résidus** (réalité − prédiction). XGBoost utilise aussi la dérivée seconde.
- Que fait **DART** ? :: À chaque itération, il ignore au hasard une partie des arbres déjà construits : c'est un dropout appliqué au boosting.

***

Comparer **bagging** et **boosting**.
::
| | Bagging | Boosting |
|---|---|---|
| Arbres | profonds, indépendants | peu profonds, en série |
| Réduit surtout | la **variance** | le **biais** |
| Réglages | peu | nombreux |
| Ajouter des arbres | ne fait pas surapprendre | peut faire surapprendre |

***

Citer trois **critères d'arrêt** d'un arbre de décision.
::
- Profondeur maximale
- Nombre minimum d'exemples par feuille
- Réduction minimale de l'impureté

(aussi : nombre maximum de feuilles)

***

Comment un arbre évalue-t-il un **split** ?
::
1. Mesurer l'impureté de chacun des deux sous-ensembles
2. Faire la **moyenne pondérée** par leur taille
3. Garder le split où elle est la plus basse
