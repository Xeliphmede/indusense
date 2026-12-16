---
tags: [deep-learning, mlp]
---
# Architecture d'un réseau (MLP)

- Que veut dire **MLP** ? :: *Multilayer Perceptron* : un réseau de couches entièrement connectées, dont au moins une couche cachée.
- Que calcule un **neurone** ? :: Une somme pondérée de ses entrées plus un **biais**, puis une **fonction d'activation** : $a = f(\sum w_i x_i + b)$.
- À quoi correspond un neurone de la **couche d'entrée** ? :: À une feature.
- Comment préparer les features avant un **réseau de neurones** ? :: Encoder les catégories en nombres et mettre les variables numériques à la même échelle.
- Pourquoi une fonction d'activation **non linéaire** ? :: Sans elle, plusieurs couches empilées équivalent à **une seule** transformation linéaire.

***

Quels sont les **trois types de couches** d'un MLP ?
::
1. Couche d'**entrée**
2. Une ou plusieurs couches **cachées**
3. Couche de **sortie**

***

Quelle **couche de sortie** selon le problème ?
::
| Problème | Neurones | Activation |
|---|---|---|
| Régression (une valeur) | 1 | aucune (linéaire) |
| Classification binaire | 1 | sigmoid |
| Multi-classes | 1 par classe | softmax |

***

Quelle **fonction de coût** Keras selon le problème ?
::
| Problème | Loss |
|---|---|
| Régression | `mean_squared_error` |
| Classification binaire | `binary_crossentropy` |
| Multi-classes, étiquettes one-hot | `categorical_crossentropy` |
| Multi-classes, étiquettes entières | `sparse_categorical_crossentropy` |
