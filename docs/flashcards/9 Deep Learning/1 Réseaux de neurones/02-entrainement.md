---
tags: [deep-learning, entraînement]
---
# Entraînement

- Qu'est-ce qu'**entraîner** un réseau de neurones ? :: Trouver les **poids** qui minimisent la fonction de coût.
- **Feedforward** ::: La propagation des données dans le réseau, de l'entrée vers la sortie, pour obtenir une prédiction.
- **Backpropagation** (rétropropagation) ::: Le calcul du gradient de chaque poids, en remontant de la sortie vers l'entrée.
- De quoi dépend la **mise à jour d'un poids** dans la descente de gradient ? :: De son gradient et du taux d'apprentissage.
- Que risque-t-on avec un taux d'apprentissage **trop élevé** ? :: De sauter par-dessus le minimum et de ne pas converger.
- Que risque-t-on avec un taux d'apprentissage **trop faible** ? :: Une convergence très lente.
- Que fait le **momentum** ? :: Il ajoute une fraction de la mise à jour précédente : moins d'oscillations, convergence plus rapide.
- Que fait **RMSProp** ? :: Il adapte le pas de chaque poids, en divisant son gradient par la racine de la moyenne mobile des gradients au carré.
- Quels deux optimiseurs **Adam** combine-t-il ? :: Momentum et RMSProp.
- Quel **optimiseur** essayer en premier ? :: Adam, avec un taux d'apprentissage entre 0,001 et 0,0001.

***

Quelle différence entre **SGD** et **mini-batch** ?
::
Le gradient est calculé et les poids mis à jour à partir de :

- **SGD** : une seule donnée
- **Mini-batch** : un petit lot de données

Les deux évitent de parcourir tout le jeu avant chaque mise à jour.
