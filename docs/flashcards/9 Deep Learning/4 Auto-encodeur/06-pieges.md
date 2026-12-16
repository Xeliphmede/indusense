---
tags: [auto-encodeur, pièges]
---
# Pièges

- Que se passe-t-il si le goulot est trop **large** ? :: Le modèle peut tout recopier, anomalies comprises : il ne les détecte plus.
- Que se passe-t-il si le goulot est trop **étroit** ? :: Même les exemples normaux sont mal reconstruits : l'erreur est forte partout et les anomalies ne ressortent plus.
- Quel défaut visuel la perte **MSE** provoque-t-elle ? :: Des reconstructions **floues**, car elle fait la moyenne des détails possibles. D'où des fausses alertes sur les contours et les textures fines.
- Que se passe-t-il si des **anomalies** se glissent dans l'entraînement ? :: Le modèle les apprend comme normales et ne les signale plus.

***

Les conditions de prise de vue changent en production (**nouvel éclairage**). Que fait l'auto-encodeur, et comment l'éviter ?
::
L'erreur monte sur des images normales : **fausses alertes**.

Il faut couvrir ces variations dans l'entraînement (données ou augmentation), puis recalibrer le seuil.
