---
tags: [auto-encodeur, données]
---
# Données et augmentation

- Que contient le jeu d'**entraînement** de MVTec AD ? :: Uniquement des images **saines**.
- À quoi servent les **masques de vérité terrain** de MVTec AD ? :: À évaluer la localisation des défauts, pixel par pixel. Ils ne servent pas à l'entraînement.
- Pourquoi réserver une partie des saines pour la **validation** ? :: Pour calibrer le seuil de décision sur des images que le modèle n'a pas apprises.
- Dans quel intervalle **normaliser** les pixels si la sortie est une `sigmoid` ? :: $[0, 1]$, l'intervalle de sortie de la sigmoid.
- Sur quelles images applique-t-on l'**augmentation** ? :: Seulement sur les saines d'**entraînement**, jamais sur la validation ni le test.

***

Quels sont les quatre types de défauts de la catégorie `metal_nut` ?
::
- `bent` : tordu
- `color` : couleur
- `flip` : retourné
- `scratch` : rayure

***

Pourquoi éviter le **retournement miroir** en augmentation sur `metal_nut` ?
::
Une pièce saine retournée ressemble au défaut `flip`. Le modèle l'apprendrait comme **normale** et ne détecterait plus ce défaut.

***

Quelle règle suivre pour choisir une **augmentation** en détection d'anomalies ?
::
Ne garder que des **variations réalistes du normal** (légère rotation, position, éclairage) et écarter tout ce qui **imite un défaut**.
