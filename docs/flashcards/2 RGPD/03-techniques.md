---
tags: [sprint-1, rgpd, anonymisation]
---
# Protéger les données

- **Anonymisation** ::: Transformation irréversible : plus personne ne peut être identifié, et le RGPD ne s'applique plus.
- **Pseudonymisation** ::: Remplacer les identifiants par des pseudonymes. C'est réversible avec une clé : le RGPD s'applique toujours.
- Hacher un badge avec un **sel secret**, est-ce anonymiser ? :: Non, c'est **pseudonymiser** : avec le sel, on peut refaire le lien avec la personne.
- Pourquoi ajouter un **sel** au hachage d'un nom ? :: Sans sel, il suffit de hacher une liste de noms connus pour retrouver la personne.
- Où garder le **sel** de pseudonymisation ? :: Hors du dépôt Git, comme tout secret (par exemple dans un fichier `.env` ignoré).
- **Privacy by design** ::: Intégrer la protection des données personnelles dès la conception du système.
- **Données synthétiques** ::: Des données artificielles qui imitent les propriétés statistiques des vraies.
- **Confidentialité différentielle** ::: Ajouter un bruit contrôlé pour que la présence d'une personne ne change presque pas le résultat.

***

À quelle étape **pseudonymiser**, dans un pipeline Bronze → Silver → Gold ?
::
**Dès l'entrée, en Bronze** : la valeur d'origine n'est jamais écrite en base.
