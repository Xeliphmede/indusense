---
tags: [données, fuite]
---
# Fuites de données

- Qu'est-ce qu'une **fuite de données** (*leakage*) ? :: L'entraînement utilise une information indisponible au moment de prédire, ou issue du test : le score devient trop optimiste. ^fwhvwtyy7
- Quelle question poser pour **repérer une fuite** ? :: « Cette valeur est-elle déjà connue au moment où l'on prédit ? » ^khppxf4da
- Pourquoi calculer une moyenne sur **tout le jeu** avant le découpage est-il une fuite ? :: La moyenne transmet au train des informations du test. ^fk969mtt3
- Pourquoi la **date de sortie** est-elle une fuite pour prédire la durée d'une hospitalisation ? :: Elle n'est connue qu'**après** la prédiction, et elle contient la réponse. ^ck9v7aaip
- Pourquoi choisir le **seuil sur le test** est-il une fuite ? :: Le test a servi à décider : son score est trop optimiste et n'estime plus la performance sur des données nouvelles. ^d6asf22ym
