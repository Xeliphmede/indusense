---
tags: [deep-learning, mlp]
---
# Architecture d'un réseau (MLP)

- Que veut dire **MLP** ? :: *Multi Layer Perceptron*, un réseau de neurones à plusieurs couches.
- Que calcule un **neurone** ? :: Une somme pondérée de ses entrées, puis une **fonction d'activation**.
- À quoi correspond un neurone de la **couche d'entrée** ? :: À une feature.
- Comment préparer les features avant un **réseau de neurones** ? :: Les rendre toutes numériques et les mettre à la même échelle.
- Pourquoi une fonction d'activation **non linéaire** ? :: Sans elle, empiler des couches reviendrait à une simple combinaison linéaire.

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
| Régression | 1 | aucune |
| Classification binaire | 1 | sigmoid |
| Multi-classes | 1 par classe | softmax |

***

Quelle **fonction de coût** Keras selon le problème ?
::
| Problème | Loss |
|---|---|
| Régression | `mean_squared_error` |
| Classification binaire | `binary_crossentropy` |
| Multi-classes | `categorical_crossentropy` |
