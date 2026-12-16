---
tags: [algorithmes, supervise, diagnostic, quiz]
---
# Régler et diagnostiquer

- Un arbre est **parfait sur le train**, mauvais sur le test : quels réglages changer ? :: Réduire `max_depth` ou augmenter `min_samples_leaf` : l'arbre ne peut plus isoler chaque exemple par cœur.
- Pourquoi la standardisation ne change-t-elle **rien à un arbre** ? :: Elle conserve l'ordre des valeurs : « température > 25 » devient un autre seuil, qui sépare exactement les mêmes exemples.
- Pourquoi **standardiser** avant une régression Ridge ou Lasso ? :: La pénalité porte sur la taille des coefficients, qui dépend de l'unité : une distance en km a un coefficient 1 000 fois plus grand qu'en mètres, donc plus pénalisé.
- Pourquoi une **random forest** s'entraîne-t-elle facilement en parallèle, et pas la suite d'arbres d'un **boosting** ? :: Les arbres d'une forêt sont indépendants. Ceux d'un boosting ont besoin des erreurs des précédents ; seule la construction de chaque arbre se parallélise.

***

On **divise par 10** le `learning_rate` d'un boosting sans toucher au nombre d'arbres. Que se passe-t-il, et que faire ?
::
Chaque arbre corrige 10 fois moins : le modèle risque de **sous-apprendre**.

Il faut augmenter le nombre d'arbres, et laisser l'**early stopping** choisir quand s'arrêter. Le résultat est plus lent, mais souvent plus robuste.

***

Pourquoi l'early stopping surveille-t-il la perte de **validation**, et non celle d'entraînement ?
::
- La perte d'**entraînement** continue en général de baisser, même quand le modèle apprend le bruit
- La perte de **validation** remonte quand il commence à surapprendre

On garde le modèle au **minimum** de la perte de validation.

***

À quoi sert **`class_weight="balanced"`**, et comment les poids sont-ils calculés ?
::
À rendre les erreurs sur la classe rare plus coûteuses **pendant l'entraînement**, sans ajouter ni retirer de lignes.

$$\text{poids}_c = \frac{n}{\text{nombre de classes} \times n_c}$$

1 000 lignes, dont 20 positives :
- Positifs : $1000 \div (2 \times 20) = \mathbf{25}$
- Négatifs : $1000 \div (2 \times 980) \approx \mathbf{0{,}51}$

***

Quelle valeur donner à **`scale_pos_weight`** dans XGBoost, et quel effet secondaire attendre ?
::
Point de départ courant : nombre de négatifs ÷ nombre de positifs. Avec 980 négatifs et 20 positifs : **49**.

Effet secondaire : les probabilités des positifs sont **gonflées**. Il faut les recalibrer si on les utilise telles quelles.

***

**Paramètre** ou **hyperparamètre** ? Coefficients d'une régression, `max_depth`, seuils de coupure d'un arbre, taux de dropout, poids d'un réseau, learning rate.
::
- **Paramètres** (appris) : coefficients, seuils de coupure, poids du réseau
- **Hyperparamètres** (choisis avant) : `max_depth`, taux de dropout, learning rate
