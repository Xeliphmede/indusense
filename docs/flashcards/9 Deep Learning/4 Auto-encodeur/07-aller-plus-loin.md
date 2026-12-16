---
tags: [auto-encodeur, variantes]
---
# Variantes et état de l'art

- Que fait un auto-encodeur **débruitant** (DAE) ? :: Il reçoit une entrée bruitée et apprend à reconstruire l'entrée propre. ^iyxeh5fey
- Quelle est la particularité d'un auto-encodeur **variationnel** (VAE) ? :: L'encodeur produit une **distribution** (moyenne et variance), pas un point : on peut y tirer des codes pour générer de nouveaux exemples. ^hreei4pbi
- À quelle méthode équivaut un auto-encodeur **linéaire** entraîné en MSE ? :: À l'**ACP** : sur des données centrées, il trouve le même sous-espace. ^x4wrybtdu
- Que fait un auto-encodeur **parcimonieux** (*sparse*) ? :: Une pénalité force la plupart des neurones du code à rester proches de 0 : chaque exemple n'en active que quelques-uns. ^adh2irt2u

***

Quelles méthodes font souvent mieux que l'auto-encodeur pour détecter des **anomalies visuelles**, et sur quoi reposent-elles ?
::
**PatchCore**, **PaDiM**, **SPADE** : elles comparent les **features d'un réseau pré-entraîné** à celles d'images normales.

Elles ne demandent pas d'entraîner un réseau à reconstruire l'image.
^ma8aqccz8

***

Citer trois pistes pour **améliorer** un auto-encodeur qui détecte mal les anomalies.
::
- Resserrer le goulot
- Passer la perte en SSIM
- Entraîner en débruitage (DAE)
^ivqwb4wp7
