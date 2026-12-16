---
tags: [auto-encodeur, pièges]
---
# Pièges

- Que se passe-t-il si le goulot est trop **large** ? :: Le modèle recopie tout, anomalies comprises : il ne détecte plus rien.
- Que se passe-t-il si le goulot est trop **étroit** ? :: Tout est flou : l'erreur est forte partout et les défauts se noient dedans.
- Quel défaut visuel la perte **MSE** provoque-t-elle ? :: Des reconstructions **floues**, d'où des fausses alertes sur les contours et les textures fines.
- Que se passe-t-il si des **anomalies** se glissent dans l'entraînement ? :: Le modèle les apprend comme normales et ne les signale plus.

***

Un **nouvel éclairage** apparaît en production. Que fait l'auto-encodeur, et comment l'éviter ?
::
L'erreur monte sur des pièces saines : **fausses alertes**.

Il faut couvrir ces variations normales dans l'entraînement (données ou augmentation).
