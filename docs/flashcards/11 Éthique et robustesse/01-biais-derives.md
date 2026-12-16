---
tags: [ethique, biais, drift]
---
# Biais et dérives

- Qu'est-ce qu'un jeu de données **non représentatif** ? :: Un jeu où certains groupes, lieux ou situations sont trop présents ou absents par rapport à l'usage réel.
- Pourquoi un **biais** du jeu passe-t-il inaperçu au test ? :: Le test vient du même jeu : il contient le même déséquilibre. L'échec n'apparaît qu'en conditions réelles.
- À quoi sert de calculer les métriques **par groupe** ? :: À révéler un groupe mal servi que la moyenne cache : 95 % au total peut cohabiter avec 60 % pour un groupe rare.
- Pourquoi dit-on qu'un modèle se dégrade **en silence** ? :: Il continue de répondre sans aucune erreur technique : seule une surveillance des données et des métriques révèle la baisse.
- Que documenter sur la **collecte** des données ? :: Qui, où, quand, avec quel matériel et dans quelles conditions : c'est ce qui permet de voir ce qui manque.

***

Retirer la colonne « **genre** » suffit-il à supprimer un biais de genre ?
::
**Non** : d'autres variables peuvent la remplacer, comme le prénom, le métier ou le temps partiel. On les appelle des **variables proxy**.

Il faut mesurer les résultats par groupe, ce qui demande parfois de garder la variable pour le contrôle, dans le respect du RGPD.

***

**Data drift** ou **concept drift** ?
1. Une nouvelle caméra donne des photos plus claires
2. Les fraudeurs changent de méthode
3. La définition d'un « produit abîmé » devient plus stricte
::
1. **Data drift** : les entrées changent
2. **Concept drift** : les signes d'une fraude ne sont plus les mêmes
3. **Concept drift** : la même photo n'appelle plus la même réponse

***

Comment **surveiller** un modèle quand les vraies réponses arrivent des semaines plus tard ?
::
En attendant les réponses, suivre ce qui est disponible tout de suite :
- la distribution des **entrées** (PSI, Kolmogorov-Smirnov)
- la distribution des **scores** et la part d'alertes

Puis calculer les vraies métriques dès que les réponses arrivent.
