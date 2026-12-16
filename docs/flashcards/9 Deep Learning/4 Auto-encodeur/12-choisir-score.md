---
tags: [deep-learning, anomalies, ssim, patchcore]
---
# Choisir un score, comprendre le gel

- Comment obtenir une **carte d'anomalie** avec la SSIM ? :: En calculant $1 - SSIM$ dans chaque fenêtre : les zones où la structure diffère ressortent.
- La SSIM est-elle **insensible** à l'éclairage ? :: Non, seulement plus tolérante que la MSE : elle compare aussi la luminance et le contraste, donc un fort changement la fait baisser.
- Qu'est-ce qu'un **backbone** ? :: Le réseau, souvent pré-entraîné, qui extrait les features utilisées par le reste du système.
- Quelles sont les **deux sorties** de PatchCore ? :: Un score global (le maximum des distances) et une carte d'anomalie, qui localise la zone anormale.
- Pourquoi PatchCore regroupe-t-il chaque zone avec ses **voisines** (agrégation locale) ? :: Pour que le vecteur décrive un peu de contexte autour de la zone, et tolère de petits décalages.

***

**MSE** ou **SSIM** comme score d'anomalie : que mesure chacune, et quand la choisir ?
::
| | MSE | SSIM |
|---|---|---|
| Mesure | écart pixel à pixel | ressemblance de structure |
| Sensible | au bruit, à la lumière | au motif |
| Coût | très faible | plus élevé, fenêtre à régler |
| Idéal pour | défauts d'intensité nets | texture, structure fine |

***

Pourquoi **geler** le CNN dans PatchCore, au lieu de l'affiner sur les images normales ?
::
- Ses features ImageNet sont déjà **riches et générales**
- Avec peu d'images, toutes normales, l'affinage **surapprendrait**
- Sans gradient, l'« entraînement » se fait en un seul passage sur les images

***

Que change le **mode évaluation** d'un réseau gelé ?
::
- La **batch normalization** utilise ses moyennes enregistrées, pas celles du lot
- Le **dropout** est désactivé

Sinon, la même image donnerait des features différentes d'un lot à l'autre, et les distances à la mémoire seraient faussées.

***

Auto-encodeur ou **PatchCore** : lequel essayer selon la situation ?
::
- **Auto-encodeur** : première référence simple, modèle léger, ou images très éloignées de celles d'ImageNet
- **PatchCore** : meilleure détection et localisation avec peu d'images, si la machine supporte un gros réseau et la recherche de voisins
