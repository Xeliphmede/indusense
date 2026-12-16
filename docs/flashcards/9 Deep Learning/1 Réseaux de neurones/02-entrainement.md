---
tags: [deep-learning, entraînement]
---
# Entraînement

- Qu'est-ce qu'**entraîner** un réseau de neurones ? :: Chercher les **poids** et les **biais** qui minimisent la fonction de coût.
- **Forward pass** (propagation avant) ::: Le passage des données dans le réseau, de l'entrée vers la sortie, pour obtenir une prédiction.
- **Backpropagation** (rétropropagation) ::: Le calcul du gradient du coût par rapport à chaque poids, de la sortie vers l'entrée, par la règle de dérivation en chaîne.
- De quoi dépend la **mise à jour d'un poids** dans la descente de gradient ? :: De son gradient et du taux d'apprentissage η : $w \leftarrow w - \eta \dfrac{\partial L}{\partial w}$.
- Que risque-t-on avec un taux d'apprentissage **trop élevé** ? :: De sauter par-dessus le minimum : la perte oscille ou diverge.
- Que risque-t-on avec un taux d'apprentissage **trop faible** ? :: Une convergence très lente.
- Que fait le **momentum** ? :: Il ajoute une fraction de la mise à jour précédente : moins d'oscillations, convergence plus rapide.
- Que fait **RMSProp** ? :: Il adapte le pas de chaque poids, en divisant son gradient par la racine de la moyenne mobile des gradients au carré.
- Quels deux optimiseurs **Adam** combine-t-il ? :: Momentum (moyenne mobile des gradients) et RMSProp (moyenne mobile de leurs carrés).
- Quel **optimiseur** essayer en premier ? :: Adam, avec un taux d'apprentissage de départ de 0,001 (valeur par défaut de Keras), à réduire si la perte oscille.

***

Quelle différence entre **SGD** et **mini-batch** ?
::
Le gradient est calculé, puis les poids mis à jour, à partir de :

- **SGD** au sens strict : un seul exemple
- **Mini-batch** : un petit lot d'exemples (32, 64, 128…)

En pratique, les bibliothèques appellent « SGD » la version mini-batch.
