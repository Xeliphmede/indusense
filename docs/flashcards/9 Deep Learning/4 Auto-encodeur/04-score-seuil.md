---
tags: [auto-encodeur, seuil]
---
# Score d'anomalie et seuil

- Sur quelles données fixe-t-on le **seuil** d'anomalie ? :: Sur les saines de **validation**.
- Pourquoi ne pas choisir le seuil sur le **test** ? :: C'est une fuite de données : le score obtenu devient trop optimiste.
- Seuil au **99ᵉ percentile** des erreurs saines : combien de fausses alertes attend-on ? :: Environ 1 % des pièces saines.
- Quel effet a un seuil **plus bas** ? :: Plus de rappel (moins de défauts ratés), mais plus de fausses alertes.
- Une panne manquée coûte très cher : faut-il baisser ou monter le seuil ? :: Le **baisser** : on accepte plus de fausses alertes pour rater moins de défauts.

***

Citer deux façons de **calibrer le seuil** à partir des erreurs des saines de validation.
::
- Un percentile élevé, par exemple le **99ᵉ**
- **Moyenne + k × écart-type**

***

Une rayure fine ne ressort pas dans l'erreur **moyenne** de l'image. Pourquoi, et que faire ?
::
Elle couvre peu de pixels : elle se noie dans la moyenne.

Utiliser le **maximum** ou un percentile élevé de la carte d'erreur.
