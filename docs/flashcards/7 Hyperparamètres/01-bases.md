---
tags: [hyperparamètres, bases]
---
# Les bases

- **Paramètre** ::: Valeur apprise par le modèle pendant l'entraînement, comme les poids d'une régression. ^gniimwpp9
- **Hyperparamètre** ::: Réglage fixé avant l'entraînement, comme la profondeur d'un arbre ou le learning rate. ^y4gi4ym8r
- Sur quel jeu règle-t-on les **hyperparamètres** ? :: En validation (croisée), **jamais** sur le test. ^ggj9gtwye
- Pourquoi chercher le learning rate en **échelle log** ? :: Ses valeurs utiles couvrent plusieurs ordres de grandeur : 0,001 · 0,01 · 0,1. ^ur272tkgq
- Que faire si le meilleur réglage est **au bord de l'intervalle** testé ? :: Élargir l'intervalle et relancer la recherche. ^rkyky4zzs
- Un gain plus petit que l'**écart-type de la CV** : qu'en conclure ? :: Il peut n'être que du bruit : garder la configuration la plus simple. ^vt28g378e
- Que risque-t-on avec **trop d'essais** ? :: De surapprendre le jeu de validation : son score devient trop optimiste. ^tw4ebg4dy
- Que faire une fois la **meilleure configuration** trouvée ? :: Réentraîner sur tout le jeu d'entraînement (`refit`), puis évaluer une fois sur le test. ^wufuawte5

***

Quelle **boucle** est commune à toutes les méthodes d'optimisation ?
::
1. Proposer une configuration
2. Entraîner
3. Mesurer le score de validation
4. Décider de la configuration suivante
^ymi8qkfwx
