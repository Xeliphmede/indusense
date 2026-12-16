---
tags: [sprint-1, rgpd, cas]
---
# Quel principe est en jeu ?

- Des données de livraison servent ensuite à **noter les livreurs** : quel principe du RGPD est en jeu ? :: La limitation des **finalités** : c'est un autre objectif, dont il faut vérifier la compatibilité avec le premier.
- Le **nom du client** est une feature d'un modèle de prévision des ventes : quel principe du RGPD est en jeu ? :: La **minimisation** : ce nom n'est pas nécessaire à la prévision.
- Les CV des candidats refusés sont gardés **indéfiniment** « au cas où » : quel principe du RGPD est en jeu ? :: La limitation de la **conservation**.
- Un **numéro de sécurité sociale** apparaît en clair dans les logs : quel principe du RGPD est en jeu ? :: L'intégrité et la **confidentialité** (et la minimisation).
- Pourquoi préférer une **liste de choix** à un commentaire libre ? :: Un texte libre peut contenir des informations personnelles imprévues.

***

Un conseiller écrit « Mme Martin est en arrêt maladie » dans un **champ libre**, et ces commentaires partent dans un jeu d'entraînement. Quels problèmes ?
::
- La phrase **identifie** une personne
- C'est une donnée de **santé**, donc sensible (art. 9)
- Elle est **inutile** pour la tâche du modèle
- L'export **multiplie** les copies à protéger

***

Comment corriger un pipeline qui exporte des **commentaires libres** vers l'entraînement ?
::
- Remplacer le texte par une **catégorie** choisie dans une liste
- Exclure les commentaires des features et des exports
- Limiter l'accès et la durée de conservation du commentaire d'origine
