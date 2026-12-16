---
tags: [glossaire, sprint-3, sécurité, drift]
---
# Sécurité, dérive et supervision

- **Modélisation des menaces** ::: Analyser ce qu'un attaquant pourrait viser, et les parades à mettre en place.
- **Empoisonnement des données** ::: Introduire des données malveillantes dans l'entraînement pour fausser le modèle.
- **Vol de modèle** ::: Reproduire ou copier un modèle sans autorisation, par exemple en interrogeant son API un très grand nombre de fois.
- **Rate limiting** ::: Limiter le nombre de requêtes qu'un client peut envoyer à une API sur une durée donnée.
- **Dérive des données** (*data drift*) ::: La distribution des données en production change par rapport à l'entraînement.
- **Concept drift** ::: La relation entre les entrées et la cible change : une même entrée n'appelle plus la même réponse.
- **Fatigue d'alerte** ::: Trop d'alertes inutiles : les équipes finissent par les ignorer.
- **Evidently** ::: L'outil Python qui génère des rapports de dérive des données.
- **Observabilité** ::: La capacité à comprendre l'état d'un service grâce à ses métriques, ses logs et ses traces.
- **Latence** ::: Le temps qui s'écoule entre une requête et sa réponse.
- **Débit** (*throughput*) ::: Le nombre de requêtes traitées par unité de temps.
- **Prometheus** ::: L'outil qui collecte et stocke les métriques d'un service.
- **Grafana** ::: L'outil qui affiche les métriques dans des tableaux de bord.
- **SLI** ::: *Service Level Indicator* : une mesure de la qualité de service, par exemple la part de requêtes servies en moins de 300 ms.
- **SLO** ::: *Service Level Objective* : la valeur visée pour un indicateur sur une période, par exemple 99 % sur 30 jours.

***

Un site attire soudain des clients plus jeunes, mais à âge égal les comportements d'achat restent les mêmes : **data drift** ou **concept drift** ?
::
**Data drift** : la distribution des entrées change, pas la relation entre les entrées et la cible.

***

Quelle différence entre **liveness** et **readiness** pour un service ?
::
- **Liveness** : le service est-il en vie ? Sinon, on le redémarre
- **Readiness** : est-il prêt à recevoir des requêtes (modèle chargé, base accessible) ? Sinon, on ne lui en envoie pas
