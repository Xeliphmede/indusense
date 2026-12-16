---
tags: [sprint-2, bases]
---
# Comment un modèle apprend

- **Feature** (X) ::: Une variable d'entrée du modèle.
- **Target** (y) ::: La réponse que le modèle doit prédire.
- **Loss** ::: La mesure de l'erreur que l'entraînement cherche à réduire.
- **Époque** ::: Un passage complet sur toutes les données d'entraînement.
- **Learning rate** ::: La taille de chaque correction des paramètres.
- **Surapprentissage** (*overfitting*) ::: Le modèle apprend le bruit par cœur : excellent sur le train, mauvais sur du neuf.
- **Sous-apprentissage** (*underfitting*) ::: Le modèle est trop simple : il se trompe partout, même sur le train.
- À quoi sert le jeu de **validation** ? :: À régler et à comparer les modèles.
- Combien de fois utilise-t-on le jeu de **test** ? :: Une seule fois, à la fin.
- Que se passe-t-il si on **mélange** une série temporelle avant de la découper ? :: Le modèle « voit » le futur : c'est une fuite de données.

***

Comment fonctionne la **validation croisée** (K-fold) ?
::
On entraîne K fois : chaque bloc sert **une fois** de validation.

- Moyenne → score plus fiable
- Écart-type → sa marge

Mais cela coûte K entraînements.

***

Quelles sont les **six étapes** du cycle de vie d'un projet ML ?
::
Cadrer → Préparer → Entraîner → Évaluer → Déployer → Surveiller

Puis on recommence : c'est un processus **itératif**.
