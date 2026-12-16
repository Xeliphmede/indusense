---
tags: [métriques, méthode]
---
# Bien évaluer

- Quelle question poser **avant de choisir une métrique** ? :: « Qu'est-ce qui coûte le plus cher : un cas raté ou une fausse alerte ? » ^m6b8ggrs6
- Pourquoi toujours comparer à une **baseline** ? :: Un score seul ne dit rien : il faut faire mieux que le hasard ou qu'un `DummyClassifier`. ^e4ygfdj2i
- Le seuil de **0,5** est-il le bon ? :: Pas forcément : on le fixe selon le coût des erreurs, avec le métier. ^qhhbxr5rh
- Sur quel jeu **règle-t-on** le seuil, et sur lequel **juge-t-on** le modèle ? :: On règle sur la validation, on juge sur le test, une seule fois. ^w287x2xuc
- Quelle part des données garder pour le **test** ? :: Souvent 10 à 30 % selon la taille du jeu, avec des données représentatives de la production. ^r2pxz3d8j
- Pourquoi **mélanger** des données indépendantes avant de découper ? :: Elles sont souvent triées : sans mélange, train et test ne se ressembleraient pas. ^ezynv73e5

***

Comment choisir le seuil quand les **coûts** des erreurs sont connus ?
::
Prendre celui qui minimise, sur la validation :

coût d'un FN × nombre de FN + coût d'un FP × nombre de FP
^a4wp2pmv8
