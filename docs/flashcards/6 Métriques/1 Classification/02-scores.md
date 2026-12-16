---
tags: [métriques, scores]
---
# Scores à seuil

- Pourquoi l'**accuracy** est-elle trompeuse avec 1 % de fraudes ? :: Répondre toujours « normal » donne 99 % d'accuracy et zéro fraude détectée.
- Qu'est-ce que le **F1** ? :: La moyenne harmonique de la precision et du recall : $\dfrac{2 \times P \times R}{P + R}$.
- Quand choisir le **F2** plutôt que le F1 ? :: Quand un cas raté (FN) est plus grave qu'une fausse alerte : le recall y pèse plus.
- Quand choisir un **F-beta avec β inférieur à 1** ? :: Quand une fausse alerte (FP) est plus grave qu'un cas raté.
- Quel est l'atout du **MCC** ? :: Il utilise les 4 cases de la matrice et reste informatif malgré le déséquilibre (de −1 à +1, 0 = pas mieux que le hasard).
- Qu'est-ce que la **balanced accuracy** ? :: La moyenne du recall de chaque classe. Le hasard vaut 0,5 avec deux classes.
- Faut-il viser le **recall** ou la **precision** pour dépister une maladie grave ? :: Le recall : un malade non détecté est plus grave qu'un examen de contrôle inutile.
- Faut-il viser le **recall** ou la **precision** pour un filtre anti-spam ? :: La precision : un vrai mail classé en spam est l'erreur gênante.
- Que se passe-t-il quand on **baisse le seuil** de décision ? :: Plus de cas sont prédits positifs : le recall monte (ou reste stable), les faux positifs aussi, et la precision baisse en général.
