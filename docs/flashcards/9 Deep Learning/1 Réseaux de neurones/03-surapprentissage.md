---
tags: [deep-learning, régularisation]
---
# Éviter le surapprentissage

- **Dropout** ::: Désactiver des neurones tirés au hasard à chaque passe d'entraînement. À l'inférence, tous sont actifs. ^ngab8ifvd
- Pourquoi le **dropout** réduit-il le surapprentissage ? :: Le réseau ne peut pas compter sur quelques neurones précis : il apprend des features plus redondantes et robustes. ^w6sfmnpas
- **Batch normalization** ::: Normaliser les valeurs d'une couche sur chaque lot (moyenne 0, variance 1), puis les réajuster avec deux paramètres appris. ^w267m95xu
- Où placer la **batch normalization** ? :: Le plus souvent entre la combinaison linéaire et la fonction d'activation, comme dans l'article d'origine. La placer après l'activation existe aussi. ^xa2vpmnnt
- Quels **poids** garder après un early stopping ? :: Ceux de la meilleure époque sur la validation, pas les derniers (`restore_best_weights=True` dans Keras). ^cwmx7p452

***

Quels sont les bénéfices de la **batch normalization** ?
::
- Entraînement plus **stable** et plus rapide
- Taux d'apprentissage plus élevé possible
- Léger effet de **régularisation**
^yjabawu84

***

Citer trois façons de limiter le **surapprentissage** d'un réseau.
::
- Dropout
- Early stopping
- Régularisation L2 (*weight decay*)

(aussi : augmentation de données, réseau plus petit, plus de données)
^dtdwdaabc
