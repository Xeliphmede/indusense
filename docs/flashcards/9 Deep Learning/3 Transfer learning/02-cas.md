---
tags: [deep-learning, transfer-learning, cas, quiz]
---
**300 photos** à classer en 3 espèces de fleurs : quelle approche, étape par étape ?
::
1. Prendre un CNN **pré-entraîné** sur ImageNet, sans sa dernière couche
2. Le **geler**
3. Ajouter une sortie à 3 neurones softmax et l'entraîner
4. Éventuellement, dégeler les dernières couches avec un **très petit** taux d'apprentissage

Entraîner un CNN profond depuis zéro surapprendrait : des millions de poids pour 300 images.

***

Pourquoi utiliser un **petit taux d'apprentissage** quand on dégèle des couches pré-entraînées ?
::
Leurs poids sont déjà bons : on veut les **ajuster**, pas les réapprendre.

De grands pas effaceraient ce qu'ils ont appris sur ImageNet.

***

Quel **prétraitement** appliquer aux images avant un CNN pré-entraîné ?
::
Le **même** que pendant son entraînement d'origine (taille, ordre des canaux, normalisation).

Dans Keras, chaque modèle fournit sa fonction `preprocess_input`. Sinon, les poids reçoivent des valeurs dans une échelle qu'ils n'ont jamais vue.
