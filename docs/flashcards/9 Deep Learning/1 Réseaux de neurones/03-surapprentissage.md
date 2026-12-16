---
tags: [deep-learning, régularisation]
---
# Éviter le surapprentissage

- **Dropout** ::: Ignorer des neurones tirés au hasard à chaque passe d'entraînement.
- Pourquoi le **dropout** réduit-il le surapprentissage ? :: Le réseau ne peut pas dépendre de quelques neurones : tous doivent être utiles.
- **Batch normalization** ::: Remettre à la même échelle les sorties d'une couche, lot par lot.
- Où le cours place-t-il la **batch normalization** ? :: Entre la combinaison linéaire et la fonction d'activation.
- Quels **poids** garder après un early stopping ? :: Ceux de la meilleure itération sur la validation, pas les derniers.

***

Quels sont les bénéfices de la **batch normalization** ?
::
- Entraînement plus **stable** et plus rapide
- Taux d'apprentissage plus élevé possible
- Meilleure **généralisation**

***

Citer trois façons de limiter le **surapprentissage** d'un réseau.
::
- Dropout
- Early stopping
- Batch normalization
