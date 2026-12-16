---
tags: [deep-learning, cnn]
---
# La convolution

- Que veut dire **CNN** ? :: *Convolutional Neural Network*, un réseau de neurones convolutif. ^k2ebphb23
- Comment un ordinateur voit-il une **image** ? :: Comme un tableau de nombres : hauteur × largeur × canaux (1 en niveaux de gris, 3 en RVB). ^iu925xwzy
- Qu'est-ce qu'un **filtre** de convolution ? :: Une petite matrice de poids **appris** (3×3, 5×5) qui détecte un motif, comme un bord vertical. ^h2e8knemf
- Qu'est-ce qu'une **convolution** ? :: Le filtre glisse sur l'image : à chaque position, on multiplie élément par élément et on additionne. Le résultat est une *feature map*. ^iqvuc6wdb
- Quelle est la **profondeur** d'un filtre appliqué à une image RVB ? :: 3, une par canal de couleur. ^ijrp37qh9
- À quoi sert la couche **`Flatten`** ? :: À transformer les feature maps en un seul vecteur, pour les couches `Dense`. ^gpwurecpp
- Qu'est-ce qu'une couche **`Dense`** ? :: Une couche *fully-connected* : chaque neurone est relié à toutes les sorties de la couche précédente. ^a66w6ckwh
- À quoi sert le **pooling** ? :: À réduire la hauteur et la largeur des feature maps, par exemple en gardant le maximum de chaque zone 2×2 (*max pooling*). ^si6dedy2m

***

Quelles sont les **deux parties** d'un CNN de classification ?
::
1. **Extraire les features** : convolutions + pooling
2. **Prédire la classe** : `Flatten` (ou `GlobalAveragePooling2D`) + couches `Dense`
^afjpghmd8
