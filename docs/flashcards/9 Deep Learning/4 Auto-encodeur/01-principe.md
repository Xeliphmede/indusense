---
tags: [auto-encodeur, principe]
---
# Principe

- Qu'est-ce qu'un **auto-encodeur** ? :: Un réseau de neurones qui apprend à **recopier son entrée** en passant par un **goulot d'étranglement**.
- Quel est le rôle de l'**encodeur** ? :: Compresser l'entrée en un code plus petit (l'espace latent).
- Quel est le rôle du **décodeur** ? :: Reconstruire l'entrée à partir du code latent.
- Quelle est la **cible** d'entraînement d'un auto-encodeur ? :: L'entrée elle-même, donc aucune étiquette n'est nécessaire.
- Pourquoi le code latent doit-il être **plus petit** que l'entrée ? :: Pour forcer le réseau à garder l'essentiel au lieu de tout recopier.
- Qu'est-ce que l'**erreur de reconstruction** ? :: L'écart entre l'entrée $x$ et sa reconstruction $\hat{x}$, par exemple la moyenne des $(x - \hat{x})^2$ (MSE).

***

Pourquoi l'erreur de reconstruction signale-t-elle une **anomalie** ?
::
Le modèle est entraîné **uniquement sur du normal** : il reconstruit bien ce qu'il connaît et mal ce qu'il n'a jamais vu.

Erreur forte → anomalie.

***

Pourquoi choisir un auto-encodeur plutôt que **YOLO** quand on n'a pas de défauts annotés ?
::
YOLO est **supervisé** : il lui faut des milliers d'exemples annotés par type de défaut.

L'auto-encodeur n'a besoin que de **pièces saines**.

***

Citer trois usages d'un auto-encodeur **autres** que la détection d'anomalies.
::
- Réduction de dimension
- Débruitage
- Extraction de features

(et la génération, avec un VAE)
