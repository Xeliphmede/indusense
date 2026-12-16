---
tags: [deep-learning, mlp, cas, quiz]
---
# Cas pratiques

- 10 000 images, lots de 32 : combien de **mises à jour des poids** par époque ? :: $10\,000 \div 32 = 312{,}5$, donc **313** (le dernier lot est incomplet). Avec tout le jeu à chaque pas, il n'y en aurait qu'une.
- Pourquoi entraîner par **mini-lots** plutôt que sur tout le jeu à chaque pas ? :: Le gradient d'un lot est une estimation suffisante et bien moins coûteuse : on met à jour les poids beaucoup plus souvent, et le jeu n'a pas à tenir en mémoire.

***

Classer des photos en **5 catégories** exclusives : quelle couche de sortie et quelle perte ?
::
- **5 neurones**, un par catégorie
- Activation **softmax** : 5 probabilités de somme 1
- Perte `categorical_crossentropy` (étiquettes one-hot) ou `sparse_categorical_crossentropy` (étiquettes entières)

***

Une photo peut avoir **plusieurs étiquettes** à la fois (plage, chien, coucher de soleil). Quelle couche de sortie et quelle perte ?
::
- Un neurone par étiquette, avec une **sigmoid** chacun
- Perte `binary_crossentropy`

Softmax ne convient pas : ses probabilités ont une somme de 1, donc les étiquettes seraient en concurrence.

***

Montrer par le calcul que deux couches **sans activation** n'en valent qu'une.
::
Couche 1 : $h = w_1 x + b_1$
Couche 2 : $y = w_2 h + b_2$

$$y = \underbrace{w_2 w_1}_{w}\, x + \underbrace{w_2 b_1 + b_2}_{b}$$

C'est encore une fonction **linéaire** de $x$. Une activation entre les deux, comme ReLU, casse cette simplification.

***

Que disent ces **courbes d'apprentissage**, et que faire ?
1. Les deux pertes restent hautes
2. Le train baisse, la validation remonte
3. La perte oscille ou explose
4. Les deux baissent encore à la fin
::
1. **Sous-apprentissage** → réseau plus grand, ou taux d'apprentissage mieux réglé
2. **Surapprentissage** → early stopping, dropout, augmentation de données
3. **Taux d'apprentissage trop élevé** → le réduire
4. **Entraînement trop court** → ajouter des époques
