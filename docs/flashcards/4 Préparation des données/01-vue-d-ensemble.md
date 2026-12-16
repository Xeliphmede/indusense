---
tags: [données, medallion]
---
# Les trois couches

- Couche **Bronze** ::: Données brutes, intactes et rejouables : « qu'a-t-on reçu, exactement ? »
- Couche **Silver** ::: Données typées, vérifiées et traçables : « quelles valeurs sont fiables ? »
- Couche **Gold** ::: Données prêtes pour une tâche, à un instant t, avec une cible : « que savait-on au moment de décider ? »
- Quelle est la règle de base de l'architecture Bronze → Silver → Gold ? :: La source est conservée, tout le reste doit pouvoir être **reconstruit**.
- Qu'est-ce que le **grain** d'un jeu de données ? :: Ce que représente **une ligne** (un client par mois, une commande, une image…).

***

Pourquoi « accessible » ne veut-il pas dire « **autorisé** » pour une donnée ?
::
Son usage peut être limité par le RGPD, une licence ou un contrat : il faut vérifier la **licéité** avant de commencer.
