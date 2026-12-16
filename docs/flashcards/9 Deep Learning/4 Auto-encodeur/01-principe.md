---
tags: [auto-encodeur, principe]
---
# Principe

- Qu'est-ce qu'un **auto-encodeur** ? :: Un réseau de neurones entraîné à **reconstruire son entrée** à partir d'une représentation compressée, le **code latent**.
- Quel est le rôle de l'**encodeur** ? :: Transformer l'entrée en un code latent, plus petit.
- Quel est le rôle du **décodeur** ? :: Reconstruire l'entrée à partir du code latent.
- Quelle est la **cible** d'entraînement d'un auto-encodeur ? :: L'entrée elle-même : aucune étiquette n'est nécessaire (apprentissage *auto-supervisé*).
- Pourquoi le code latent est-il en général **plus petit** que l'entrée ? :: Pour forcer le réseau à garder l'essentiel au lieu de tout recopier (auto-encodeur *sous-complet*).
- Qu'est-ce que l'**erreur de reconstruction** ? :: L'écart entre l'entrée $x$ et sa reconstruction $\hat{x}$, par exemple la moyenne des $(x - \hat{x})^2$ (MSE).

***

Pourquoi l'erreur de reconstruction signale-t-elle une **anomalie** ?
::
Le modèle est entraîné **uniquement sur des exemples normaux** : il reconstruit bien ce qui leur ressemble, et en principe mal le reste.

Erreur forte → anomalie probable.

***

Quand préférer un auto-encodeur à un détecteur **supervisé** (comme YOLO) pour repérer des défauts ?
::
Quand les défauts sont **rares, variés ou non annotés**.

- Le détecteur supervisé a besoin d'exemples annotés de chaque type de défaut
- L'auto-encodeur n'a besoin que d'exemples **normaux**

***

Citer trois usages d'un auto-encodeur **autres** que la détection d'anomalies.
::
- Réduction de dimension
- Débruitage
- Extraction de features

(et la génération, avec un VAE)
