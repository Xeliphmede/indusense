---
tags: [glossaire, sprint-3, sécurité, drift]
---
# Sécurité, dérive et supervision

- **Modélisation des menaces** ::: Analyser ce qu'un attaquant pourrait viser, et les parades à mettre en place. ^phpysinjr
- **Empoisonnement des données** ::: Introduire des données malveillantes dans l'entraînement pour fausser le modèle. ^bgg8p3373
- **Vol de modèle** ::: Reproduire ou copier un modèle sans autorisation, par exemple en interrogeant son API un très grand nombre de fois. ^dzphn9t9b
- **Rate limiting** ::: Limiter le nombre de requêtes qu'un client peut envoyer à une API sur une durée donnée. ^kdepz9q2n
- **Dérive des données** (*data drift*) ::: La distribution des données en production change par rapport à l'entraînement. ^ipiiwts3a
- **Concept drift** ::: La relation entre les entrées et la cible change : une même entrée n'appelle plus la même réponse. ^n4y3pej4r
- **Fatigue d'alerte** ::: Trop d'alertes inutiles : les équipes finissent par les ignorer. ^f7zu7sasa
- **Evidently** ::: L'outil Python qui génère des rapports de dérive des données. ^zghnf5sjd
- **Observabilité** ::: La capacité à comprendre l'état d'un service grâce à ses métriques, ses logs et ses traces. ^su2r687jf
- **Latence** ::: Le temps qui s'écoule entre une requête et sa réponse. ^qebm4fi8y
- **Débit** (*throughput*) ::: Le nombre de requêtes traitées par unité de temps. ^wxhvwwti3
- **Prometheus** ::: L'outil qui collecte et stocke les métriques d'un service. ^mx5gr3a9w
- **Grafana** ::: L'outil qui affiche les métriques dans des tableaux de bord. ^wt2kx994z
- **SLI** ::: *Service Level Indicator* : une mesure de la qualité de service, par exemple la part de requêtes servies en moins de 300 ms. ^wnj79trr8
- **SLO** ::: *Service Level Objective* : la valeur visée pour un indicateur sur une période, par exemple 99 % sur 30 jours. ^tumh3jwi6

***

Un site attire soudain des clients plus jeunes, mais à âge égal les comportements d'achat restent les mêmes : **data drift** ou **concept drift** ?
::
**Data drift** : la distribution des entrées change, pas la relation entre les entrées et la cible.
^qh9e74asc

***

Quelle différence entre **liveness** et **readiness** pour un service ?
::
- **Liveness** : le service est-il en vie ? Sinon, on le redémarre
- **Readiness** : est-il prêt à recevoir des requêtes (modèle chargé, base accessible) ? Sinon, on ne lui en envoie pas
^wj9nd9ka4
