---
tags: [auto-encodeur, seuil]
---
# Score d'anomalie et seuil

- Sur quelles données fixe-t-on le **seuil** d'anomalie, sans anomalie étiquetée ? :: Sur les exemples normaux de **validation**.
- Pourquoi ne pas choisir le seuil sur le **test** ? :: C'est une fuite de données : le score obtenu devient trop optimiste.
- Seuil au **99ᵉ percentile** des erreurs des exemples normaux : combien de fausses alertes attend-on ? :: Environ 1 % des exemples normaux, si les nouvelles données ressemblent à la validation.
- Quel effet a un seuil d'anomalie **plus bas** ? :: Un meilleur rappel (moins d'anomalies ratées), mais plus de fausses alertes.
- Une anomalie manquée coûte très cher : faut-il baisser ou monter le seuil ? :: Le **baisser** : on accepte plus de fausses alertes pour rater moins d'anomalies.

***

Citer deux façons de **calibrer le seuil** à partir des erreurs des exemples normaux de validation.
::
- Un percentile élevé, par exemple le **99ᵉ**
- **Moyenne + k × écart-type**, si les erreurs suivent à peu près une loi normale

***

Une anomalie **de petite taille** ne ressort pas dans l'erreur moyenne de l'image. Pourquoi, et que faire ?
::
Elle couvre peu de pixels : son erreur se noie dans la moyenne.

Utiliser le **maximum** ou un percentile élevé de la carte d'erreur.
