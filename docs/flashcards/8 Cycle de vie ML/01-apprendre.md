---
tags: [sprint-2, bases]
---
# Comment un modèle apprend

- **Feature** (X) ::: Une variable d'entrée du modèle. ^azs93t9tq
- **Target** (y) ::: La réponse que le modèle doit prédire. ^vk6m4scbd
- **Loss** ::: La fonction qui mesure l'écart entre les prédictions et les réponses attendues, et que l'entraînement cherche à minimiser. ^hbetm4y8y
- **Époque** ::: Un passage complet sur toutes les données d'entraînement. ^e6eg4krbm
- **Learning rate** ::: Le facteur qui règle la taille de chaque mise à jour des paramètres. ^aycukxp7z
- **Surapprentissage** (*overfitting*) ::: Le modèle apprend le bruit par cœur : excellent sur le train, mauvais sur du neuf. ^uwa9scce3
- **Sous-apprentissage** (*underfitting*) ::: Le modèle est trop simple : il se trompe partout, même sur le train. ^bxvaxnqtq
- À quoi sert le jeu de **validation** ? :: À régler et à comparer les modèles. ^ixr8j7i4p
- Combien de fois utilise-t-on le jeu de **test** ? :: Une seule fois, à la fin. ^mtghybpqv
- Que se passe-t-il si on **mélange** une série temporelle avant de la découper ? :: Le modèle « voit » le futur : c'est une fuite de données. ^dmgvky4bk

***

Comment fonctionne la **validation croisée** (K-fold) ?
::
On découpe les données en K blocs et on entraîne K fois : chaque bloc sert **une fois** de validation.

- Moyenne des scores → estimation plus fiable
- Écart-type → variabilité du score

Mais cela coûte K entraînements.
^uddzvgnca

***

Quelles sont les **six étapes** du cycle de vie d'un projet ML ?
::
Cadrer → Préparer → Entraîner → Évaluer → Déployer → Surveiller

Puis on recommence : c'est un processus **itératif**.
^f6nb5rx2a
