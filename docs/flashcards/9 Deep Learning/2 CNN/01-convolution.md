---
tags: [deep-learning, cnn]
---
# La convolution

- Que veut dire **CNN** ? :: *Convolutional Neural Network*, un réseau de neurones convolutif.
- Comment un ordinateur voit-il une **image** ? :: Comme une matrice de pixels.
- Qu'est-ce qu'un **filtre** de convolution ? :: Une petite matrice (3×3, 5×5) qui détecte une caractéristique, comme un trait vertical.
- Qu'est-ce qu'une **convolution** ? :: Le filtre glisse sur l'image : à chaque position, on multiplie élément par élément et on additionne.
- Quelle est la **profondeur** d'un filtre appliqué à une image RVB ? :: 3, une par canal de couleur.
- À quoi sert la couche **`Flatten`** ? :: À transformer les matrices de sortie en un seul vecteur, pour les couches `Dense`.
- Qu'est-ce qu'une couche **`Dense`** ? :: Une couche *fully-connected* : chaque neurone est relié à toutes les sorties de la couche précédente.
- À quoi sert le **pooling** ? :: À réduire la taille de l'image tout en gardant l'information importante.

***

Quelles sont les **deux parties** d'un CNN de classification ?
::
1. **Extraire les features** : convolutions + pooling
2. **Prédire la classe** : `Flatten` + couches `Dense`
