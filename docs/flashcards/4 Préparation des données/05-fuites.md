---
tags: [données, fuite]
---
# Fuites de données

- Qu'est-ce qu'une **fuite de données** (*leakage*) ? :: Une information du futur ou du test qui se glisse dans l'apprentissage et fausse le score.
- Quelle question poser pour **repérer une fuite** ? :: « Qui connaissait cette valeur, et quand ? »
- Pourquoi calculer une moyenne sur **tout le jeu** avant le découpage est-il une fuite ? :: La moyenne contient des informations du test.
- Pourquoi la **date de réparation** est-elle une fuite pour prédire une panne ? :: Elle n'est connue qu'**après** la panne.
- Pourquoi choisir le **seuil sur le test** est-il une fuite ? :: Le test a servi à décider : il ne mesure plus la performance sur du neuf.
