---
tags: [sprint-1, cadrage]
---
# Partir du besoin

- Par quoi **commencer** un projet d'IA ? :: Par le besoin : quel événement prédire, à quel moment, et pour quelle action.
- Quel est l'objectif du projet **InduSense** ? :: Prédire au plus tôt les arrêts machines non planifiés, pour anticiper la maintenance et réduire les coûts.
- **Maintenance prédictive** ::: Intervenir quand les données annoncent une panne, plutôt qu'à intervalles réguliers.
- Pourquoi la **cible** est-elle la décision la plus structurante ? :: Elle détermine tout ce que le modèle apprend : « incident déclaré » et « maintenance corrective » donnent deux modèles différents.
- **Preuve de concept** (POC) ::: Un prototype rapide qui vérifie qu'une solution est faisable et utile.
- **ADR** ::: Un document court qui consigne une décision : contexte, décision, conséquences.

***

On veut prédire si une commande arrivera **en retard**. La date de livraison effective peut-elle être une feature ?
::
**Non** : elle n'est connue qu'après la livraison.

Elle sert seulement à construire la **cible**.

***

Comment écrire un **objectif mesurable** ? Donner un exemple.
::
En une phrase avec un horizon et une limite :

« Prédire une panne 6 à 24 h à l'avance, avec au plus une alerte par machine et par semaine. »
