---
tags: [glossaire, sprint-3, sécurité, drift]
---
# Sécurité, dérive et supervision

- **Modélisation des menaces** ::: Analyser ce qu'un attaquant pourrait viser, et les parades à mettre en place.
- **Empoisonnement des données** ::: Glisser de fausses données dans l'entraînement pour fausser le modèle.
- **Vol de modèle** ::: Copier un modèle, par exemple en interrogeant son API un très grand nombre de fois.
- **Rate limiting** ::: Limiter le nombre de requêtes qu'un client peut envoyer à une API.
- **Dérive des données** (*data drift*) ::: La distribution des données en production change par rapport à l'entraînement.
- **Concept drift** ::: La relation entre les entrées et la cible change.
- **Fatigue d'alerte** ::: Trop d'alertes inutiles : les équipes finissent par les ignorer.
- **Evidently** ::: L'outil Python qui génère des rapports de dérive des données.
- **Observabilité** ::: La capacité à comprendre l'état d'un service grâce à ses métriques, ses logs et ses traces.
- **Latence** ::: Le temps de réponse à une requête.
- **Débit** (*throughput*) ::: Le nombre de requêtes traitées par seconde.
- **Prometheus** ::: L'outil qui collecte et stocke les métriques d'un service.
- **Grafana** ::: L'outil qui affiche les métriques dans des tableaux de bord.
- **SLI** ::: L'indicateur mesuré de la qualité de service, par exemple la part de requêtes servies en moins de 300 ms.
- **SLO** ::: La cible à atteindre pour un indicateur de qualité de service, par exemple 99 %.

***

Un capteur est remplacé et mesure 2 °C de plus : **data drift** ou **concept drift** ?
::
**Data drift** : les entrées ont changé, pas le lien réel entre la température et la panne.

***

Quelle différence entre **health** et **readiness** pour un service ?
::
- **Health** : le service est-il en vie ?
- **Readiness** : est-il prêt à recevoir des requêtes (modèle chargé, base accessible) ?
