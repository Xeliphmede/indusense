---
tags: [métriques, scores]
---
# Scores à seuil

- Pourquoi l'**accuracy** est-elle trompeuse avec 1 % de fraudes ? :: Répondre toujours « normal » donne 99 % d'accuracy et zéro fraude détectée.
- Qu'est-ce que le **F1** ? :: La moyenne harmonique de la precision et du recall.
- Quand choisir le **F2** plutôt que le F1 ? :: Quand un cas raté (FN) est plus grave qu'une fausse alerte : le recall y pèse plus.
- Quand choisir un **F-beta avec β inférieur à 1** ? :: Quand une fausse alerte (FP) est plus grave qu'un cas raté.
- Quel est l'atout du **MCC** ? :: Il utilise les 4 cases de la matrice et reste fiable malgré le déséquilibre (de −1 à +1, 0 = hasard).
- Qu'est-ce que la **balanced accuracy** ? :: La moyenne du recall de chaque classe. Le hasard vaut 0,5.
- Faut-il viser le **recall** ou la **precision** pour détecter des pannes ? :: Le recall : une panne ratée coûte plus cher qu'une fausse alerte.
- Faut-il viser le **recall** ou la **precision** pour un filtre anti-spam ? :: La precision : un vrai mail classé en spam est l'erreur gênante.
- Que se passe-t-il quand on **baisse le seuil** de décision ? :: Le recall monte, mais il y a plus de fausses alertes, donc la precision baisse en général.
