---
tags: [deep-learning, régularisation]
---
# Éviter le surapprentissage

- **Dropout** ::: Désactiver des neurones tirés au hasard à chaque passe d'entraînement. À l'inférence, tous sont actifs.
- Pourquoi le **dropout** réduit-il le surapprentissage ? :: Le réseau ne peut pas compter sur quelques neurones précis : il apprend des features plus redondantes et robustes.
- **Batch normalization** ::: Normaliser les valeurs d'une couche sur chaque lot (moyenne 0, variance 1), puis les réajuster avec deux paramètres appris.
- Où placer la **batch normalization** ? :: Le plus souvent entre la combinaison linéaire et la fonction d'activation, comme dans l'article d'origine. La placer après l'activation existe aussi.
- Quels **poids** garder après un early stopping ? :: Ceux de la meilleure époque sur la validation, pas les derniers (`restore_best_weights=True` dans Keras).

***

Quels sont les bénéfices de la **batch normalization** ?
::
- Entraînement plus **stable** et plus rapide
- Taux d'apprentissage plus élevé possible
- Léger effet de **régularisation**

***

Citer trois façons de limiter le **surapprentissage** d'un réseau.
::
- Dropout
- Early stopping
- Régularisation L2 (*weight decay*)

(aussi : augmentation de données, réseau plus petit, plus de données)
