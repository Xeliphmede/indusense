---
tags: [sprint-1, cadrage]
---
# Partir du besoin

- Par quoi **commencer** un projet d'IA ? :: Par le besoin : quelle décision améliorer, donc quoi prédire, à quel moment, et pour quelle action. ^iraj3wik3
- Que faut-il connaître du **coût des erreurs** dès le cadrage ? :: Ce que coûte un cas raté et ce que coûte une fausse alerte : ces coûts guident le choix de la métrique et du seuil.
- **Maintenance prédictive** ::: Intervenir quand les données annoncent une défaillance, et non à intervalle fixe (préventif) ou après la panne (correctif). ^r3x2er6wz
- Pourquoi la **cible** est-elle la décision la plus structurante ? :: Elle détermine tout ce que le modèle apprend : « abonnement résilié » et « client inactif depuis 3 mois » donnent deux modèles différents. ^vh87d9n4a
- **Preuve de concept** (POC) ::: Une réalisation rapide et limitée qui vérifie qu'une idée est faisable. ^fjy9jbbtt
- **ADR** ::: *Architecture Decision Record* : un document court qui consigne une décision technique, avec son contexte et ses conséquences. ^nqv6q2i8g

***

On veut prédire si une commande arrivera **en retard**. La date de livraison effective peut-elle être une feature ?
::
**Non** : elle est inconnue au moment de prédire.

Elle sert seulement à construire la **cible**.
^hfddbj8dt

***

Comment écrire un **objectif mesurable** ? Donner un exemple.
::
En une phrase, avec un **horizon**, une **métrique** et un **seuil** :

« Prédire les résiliations 30 jours à l'avance, avec un recall d'au moins 70 % et une precision d'au moins 50 %. »
^yefcf6f7z
