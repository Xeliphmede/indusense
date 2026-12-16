---
tags: [robustesse, ood, capteurs]
---
# Données inattendues et qualité des images

- Que veut dire **OOD** ? :: *Out-of-distribution*, hors distribution : une entrée très différente de toutes celles de l'entraînement.
- Que doit faire un système face à une entrée **OOD** ? :: S'abstenir ou avertir, puis passer la main à un humain, plutôt que de donner une réponse sûre mais fausse.
- Quelle différence entre une donnée **OOD** et une **dérive** ? :: OOD : une entrée isolée qui sort du domaine connu. Dérive : c'est l'ensemble des données qui se déplace avec le temps.
- Quel est souvent le **maillon faible** d'un système de vision ? :: L'acquisition de l'image (éclairage, netteté, cadrage, propreté), avant le modèle.
- Pourquoi une caméra **mal réglée** crée-t-elle des faux positifs ? :: L'image s'éloigne du normal appris, alors que l'objet est intact : le détecteur signale une anomalie qui n'existe pas.

***

Pourquoi un classifieur répond-il avec **assurance** à une image qu'il n'a jamais vue ?
::
**Softmax** répartit toujours 100 % entre les classes connues : « aucune » n'est pas une réponse possible.

Une forte probabilité veut dire « plutôt cette classe que les autres », pas « je connais cette image ».

***

Citer trois façons de **détecter** une entrée OOD.
::
- **Distance** aux features des données d'entraînement (plus proche voisin, Mahalanobis)
- **Erreur de reconstruction** d'un auto-encodeur
- **Score du classifieur** (probabilité maximale basse), simple mais peu fiable

***

Un auto-encodeur signale-t-il **toujours** une image OOD ?
::
**Non.** L'erreur est souvent forte, mais une image très **simple**, comme un fond uni, peut être bien reconstruite alors qu'elle n'a rien de normal.

On complète donc avec un autre contrôle, par exemple une distance dans l'espace des features.

***

Les fausses alertes explosent d'un coup sur **une seule caméra** sur dix. Que vérifier, dans l'ordre ?
::
1. L'**image** : flou, poussière, reflet, éclairage, cadrage
2. Les **réglages** ou un changement de matériel
3. Les mêmes objets vus par une **autre caméra**
4. Seulement ensuite, le modèle

Un problème du modèle toucherait en général toutes les caméras.

***

Comment **garantir la qualité** des images dans la durée ?
::
- Éclairage et cadrage **fixes**
- Nettoyage et entretien **planifiés**
- Photo régulière d'une **mire** de référence
- Alerte si la netteté ou la luminosité moyenne change
