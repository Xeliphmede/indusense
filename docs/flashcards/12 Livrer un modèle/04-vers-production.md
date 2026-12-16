---
tags: [livraison, production]
---
# Vers la production

- Que transmet-on lors d'un **handoff** à l'équipe de production ? :: Des artefacts rejouables, un contrat d'entrée / sortie et une model card.
- Qu'est-ce que la **promotion** d'un modèle dans un registre ? :: Donner à une version validée le rôle de modèle en service, par exemple avec l'alias `champion`.
- Pourquoi garder l'**ancienne version** d'un modèle après une mise à jour ? :: Pour revenir en arrière tout de suite (*rollback*) si la nouvelle pose problème.

***

Quelles sont les **briques** à ajouter autour d'un modèle livré pour le mettre en production ?
::
- **API** : exposer le contrat
- **Conteneur** : le même environnement partout
- **Surveillance** : dérive et métriques, avec alertes
- **CI/CD** : tests de non-régression à chaque version
- **Registre** : versions, promotion, retour arrière
- **Astreinte** : qui est prévenu, et quand
