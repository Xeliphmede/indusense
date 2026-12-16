---
tags: [auto-encodeur, données]
---
# Données et augmentation

- Que contient le jeu d'**entraînement** d'un auto-encodeur de détection d'anomalies ? :: Uniquement des exemples **normaux**. ^g34nsu7xh
- À quoi servent les **masques de vérité terrain** en détection d'anomalies visuelles ? :: À évaluer la localisation des anomalies, pixel par pixel. L'auto-encodeur ne les utilise pas à l'entraînement. ^ygn23sp4q
- Pourquoi réserver une partie des exemples normaux pour la **validation** ? :: Pour calibrer le seuil de décision sur des exemples que le modèle n'a pas appris. ^w83q97g85
- Dans quel intervalle **normaliser** les pixels si la sortie est une `sigmoid` ? :: $[0, 1]$, l'intervalle de sortie de la sigmoid. ^zsw49aj67
- Sur quelles images applique-t-on l'**augmentation** ? :: Seulement sur celles d'**entraînement**, jamais sur la validation ni le test. ^caiwi2pxw

***

Que doit contenir le jeu de **test** en détection d'anomalies ?
::
- Des exemples **normaux**, pour mesurer les fausses alertes
- Des **anomalies étiquetées**, de types variés, pour mesurer les cas ratés

***

Quand le **retournement miroir** est-il une mauvaise augmentation ?
::
Quand l'**orientation a un sens** : un texte ou un chiffre retourné n'est plus le même.

En détection d'anomalies, si « à l'envers » est un défaut, le modèle l'apprendrait comme **normal**.
^ivbza7wed

***

Quelle règle suivre pour choisir une **augmentation** en détection d'anomalies ?
::
Ne garder que des **variations réalistes du normal** (légère rotation, position, éclairage) et écarter tout ce qui **imite une anomalie**.
^ps7myfpxi
