---
tags: [données, medallion]
---
# Les trois couches

- Couche **Bronze** ::: Données brutes, intactes et rejouables : « qu'a-t-on reçu, exactement ? » ^smi8ud8hj
- Couche **Silver** ::: Données typées, vérifiées et traçables : « quelles valeurs sont fiables ? » ^etzkc4aku
- Couche **Gold** ::: Données prêtes pour un usage précis, comme un tableau de bord ou l'entraînement d'un modèle. ^djek4zi78
- Quelle est la règle de base de l'architecture Bronze → Silver → Gold ? :: La source est conservée, tout le reste doit pouvoir être **reconstruit**. ^duesh5ary
- Qu'est-ce que le **grain** d'un jeu de données ? :: Ce que représente **une ligne** (un client par mois, une commande, une image…). ^iaxn4k5jj

***

Pourquoi « accessible » ne veut-il pas dire « **autorisé** » pour une donnée ?
::
Son usage peut être limité par le RGPD, une licence ou un contrat : il faut vérifier la **licéité** avant de commencer.
^i2irdkzx3
