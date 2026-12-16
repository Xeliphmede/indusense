---
tags: [livraison, artefacts, reproductibilite]
---
# Les artefacts

- Qu'est-ce qu'un modèle **livrable**, au-delà d'un modèle qui marche ? :: Un modèle qu'une autre équipe peut rejouer, appeler et comprendre, sans son auteur ni son notebook.
- Que veut dire **sérialiser** un modèle ? :: L'enregistrer dans un fichier, pour le recharger plus tard sans le réentraîner.
- Pourquoi sérialiser le **prétraitement avec le modèle** ? :: Pour appliquer exactement les mêmes transformations. Sinon, les entrées n'ont pas la bonne échelle et les prédictions sont fausses, sans aucun message d'erreur.
- À quoi sert le **hash** d'un fichier de modèle ? :: À vérifier que le fichier en service est exactement celui qui a été validé.
- Pourquoi **verrouiller les versions** des librairies ? :: Une autre version peut changer les résultats, ou ne plus savoir lire le fichier du modèle.
- Quel est le danger d'un fichier **pickle** ou **joblib** inconnu ? :: Il peut exécuter du code dès son chargement. On n'ouvre qu'un fichier de confiance, dont on a vérifié l'empreinte.

***

Quels sont les **six éléments** à figer pour livrer un modèle ?
::
1. Le **modèle** et sa version
2. Le **prétraitement** complet
3. Le **schéma** d'entrée et de sortie
4. Le **seuil** et les métriques de référence
5. L'**environnement** (versions des librairies)
6. Les **données** : période et empreinte

***

À quoi sert un **test de rechargement**, et comment se déroule-t-il ?
::
À prouver que le paquet livré suffit à lui seul.

1. Enregistrer quelques entrées avec leurs scores de **référence**
2. Ouvrir un **processus neuf**, sans le notebook
3. Recharger le pipeline et prédire
4. Vérifier que les scores sont **identiques**, à une petite tolérance près
