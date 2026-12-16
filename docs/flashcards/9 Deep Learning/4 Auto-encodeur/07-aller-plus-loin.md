---
tags: [auto-encodeur, variantes]
---
# Variantes et état de l'art

- Que fait un auto-encodeur **débruitant** (DAE) ? :: Il reçoit une entrée bruitée et apprend à reconstruire l'entrée propre.
- Quelle est la particularité d'un auto-encodeur **variationnel** (VAE) ? :: Son code est une **distribution** : on peut générer de nouveaux exemples.
- À quelle méthode équivaut un auto-encodeur **linéaire** entraîné en MSE ? :: À l'**ACP** (il retrouve le même sous-espace).
- Que fait un auto-encodeur **parcimonieux** (*sparse*) ? :: Il force la plupart des neurones du code à rester éteints : ses features sont plus interprétables.

***

Quelles méthodes font mieux que l'auto-encodeur sur MVTec AD, et sur quoi reposent-elles ?
::
**PatchCore**, **PaDiM**, **SPADE** : elles comparent des **features de réseaux pré-entraînés** à celles des pièces saines.

Souvent plus de 98 % d'AUROC image.

***

Citer trois pistes pour **améliorer** l'auto-encodeur du TP.
::
- Resserrer le goulot
- Passer la perte en SSIM
- Entraîner en débruitage (DAE)
