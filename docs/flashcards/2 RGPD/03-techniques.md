---
tags: [sprint-1, rgpd, anonymisation]
---
# Protéger les données

- **Anonymisation** ::: Transformation irréversible : la personne n'est plus identifiable par aucun moyen raisonnable, et le RGPD ne s'applique plus.
- **Pseudonymisation** ::: Remplacer les identifiants pour qu'on ne puisse plus relier les données à une personne sans une information gardée à part. Le RGPD s'applique toujours.
- Hacher un identifiant avec un **sel secret**, est-ce anonymiser ? :: Non, c'est **pseudonymiser** : qui détient le sel peut recalculer les empreintes et refaire le lien avec la personne.
- Pourquoi ajouter un **sel secret** au hachage d'un nom ? :: Sans lui, il suffit de hacher une liste de noms connus et de comparer les empreintes (attaque par dictionnaire).
- Où garder le **sel secret** de pseudonymisation ? :: Hors du dépôt Git et séparé des données : variable d'environnement ou gestionnaire de secrets.
- **Privacy by design** ::: Intégrer la protection des données personnelles dès la conception du système, et non après coup.
- **Données synthétiques** ::: Des données artificielles qui imitent les propriétés statistiques des vraies.
- **Confidentialité différentielle** ::: Ajouter un bruit aléatoire calibré pour que la présence ou l'absence d'une personne ne change presque pas le résultat.

***

À quelle étape d'un pipeline de données faut-il **pseudonymiser** ?
::
**Le plus tôt possible, dès l'ingestion** : la valeur d'origine n'est alors jamais stockée.

C'est une exception assumée à la règle d'un Bronze « intact ».
