---
tags: [algorithmes, arbres]
---
# Arbres, forêts et boosting

- **Decision tree** ::: Une suite de questions oui / non qui mène à une réponse.
- **Random forest** ::: Des centaines d'arbres différents, entraînés en parallèle, qui votent.
- **Gradient boosting** ::: Des petits arbres ajoutés l'un après l'autre : chacun corrige les erreurs des précédents.
- Comment un **arbre de décision** choisit-il une question ? :: Il garde celle qui sépare le mieux les données, donc celle qui laisse l'impureté la plus basse.
- Quel est le principal défaut d'un **arbre seul** ? :: Il est instable et surapprend s'il est trop profond.
- Que veut dire **bagging** ? :: *Bootstrap aggregating* : chaque modèle apprend sur un tirage des lignes avec remise, puis on agrège par vote ou moyenne.
- Qu'ajoute la **random forest** au bagging ? :: Des variables tirées au hasard à chaque nœud, pour que les arbres soient différents.
- Pourquoi une forêt fait-elle **mieux qu'un arbre seul** ? :: Les arbres se trompent à des endroits différents : leurs erreurs se compensent.
- Quel est le rôle du **`learning_rate`** dans le boosting ? :: Réduire le poids de chaque arbre : plus lent, mais plus robuste.
- Comment éviter qu'un **boosting** surapprenne ? :: Par l'**early stopping** : arrêter d'ajouter des arbres quand l'erreur de validation ne baisse plus.
- Citer trois bibliothèques de **gradient boosting**. :: XGBoost, LightGBM, CatBoost.
- Que mesure l'**impureté de Gini** ? :: Le mélange des classes dans un nœud : 0 si le nœud est pur, maximale à 50/50.
- Quel critère remplace l'impureté dans un arbre de **régression** ? :: La **variance**.
- Que prédit une **feuille** d'arbre ? :: La classe majoritaire (classification) ou la moyenne (régression).
- Pourquoi une feuille avec **très peu d'éléments** pose-t-elle problème ? :: Elle généralise mal : c'est du surapprentissage.
- Que fait **AdaBoost** entre deux modèles ? :: Il donne plus de poids aux exemples mal classés.
- Qu'apprend chaque nouvel arbre dans **XGBoost** ? :: Les **résidus**, c'est-à-dire les erreurs laissées par les arbres précédents.
- Que fait **DART** ? :: Il ignore des arbres au hasard à chaque itération : c'est un dropout appliqué au boosting.

***

Comparer **bagging** et **boosting**.
::
| | Bagging | Boosting |
|---|---|---|
| Arbres | profonds, en parallèle | petits, en série |
| Réduit | la **variance** | le **biais** |
| Réglages | peu | nombreux |
| Surapprentissage | risque faible | à freiner |

***

Citer trois **critères d'arrêt** d'un arbre de décision.
::
- Profondeur maximale
- Nombre minimum d'éléments par feuille
- Gain minimum d'impureté

(aussi : nombre maximum de nœuds)

***

Comment un arbre évalue-t-il un **split** ?
::
1. Mesurer l'impureté de chacun des deux sous-ensembles
2. Faire la **moyenne pondérée** par leur taille
3. Garder le split où elle est la plus basse
