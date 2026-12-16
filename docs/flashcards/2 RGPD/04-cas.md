---
tags: [sprint-1, rgpd, cas]
---
# Quel principe est en jeu ?

- On réutilise les retours de pannes pour **classer les techniciens** : quel principe du RGPD est en jeu ? :: La limitation des **finalités** : c'est un autre objectif, à examiner à part.
- Le **nom du technicien** est une feature du modèle de panne : quel principe du RGPD est en jeu ? :: La **minimisation** : ce nom n'est pas nécessaire pour prédire une panne.
- Les commentaires bruts sont gardés **indéfiniment** « pour la traçabilité » : quel principe du RGPD est en jeu ? :: La limitation de la **conservation**.
- Un **badge** apparaît dans les logs techniques : quel principe du RGPD est en jeu ? :: L'intégrité et la **confidentialité** (et la minimisation).
- Pourquoi préférer une **liste de choix** à un commentaire libre ? :: Un texte libre peut contenir des informations personnelles imprévues.

***

Un technicien écrit « Jean était absent lors de la panne de MACH-01 », et les commentaires partent dans le jeu d'entraînement. **Trois problèmes** ?
::
- La phrase **identifie** une personne
- Sa présence est **inutile** pour prédire une panne
- L'export **multiplie** les copies à protéger

***

Comment corriger un pipeline qui exporte des **commentaires libres** vers l'entraînement ?
::
- Remplacer le texte par un fait structuré (« capteur défaillant »)
- Exclure les commentaires des features et des exports
- Limiter l'accès et la durée de conservation du commentaire d'origine
