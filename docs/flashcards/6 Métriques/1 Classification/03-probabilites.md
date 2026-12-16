---
tags: [métriques, roc, pr]
---
# ROC-AUC, PR-AUC et probabilités

- Quels axes pour la courbe **ROC** ? :: Le recall (TPR) en fonction du taux de fausses alertes (FPR).
- Quels axes pour la courbe **PR** ? :: La precision en fonction du recall.
- Comment s'interprète la **ROC-AUC** ? :: La probabilité qu'un positif tiré au hasard ait un score plus haut qu'un négatif tiré au hasard.
- Que vaut la **PR-AUC du hasard** ? :: Le taux de positifs (la prévalence), pas 0,5.
- Pourquoi la **ROC-AUC** est-elle flatteuse sur une classe rare ? :: Les nombreux vrais négatifs gardent le FPR très bas, même avec beaucoup de fausses alertes.
- Quelle AUC choisir pour une **classe rare** ? :: La **PR-AUC**.
- Que vérifie le **Brier score** ? :: La calibration : une probabilité de 0,3 doit correspondre à environ 30 % de cas réels.
- Quelles erreurs la **log loss** punit-elle le plus ? :: Les erreurs **confiantes** : une forte probabilité donnée à la mauvaise classe.

***

Avec **2 % de fraudes**, une PR-AUC de 0,40 est-elle bonne ?
::
Oui : le hasard vaut 0,02, le modèle fait donc **20 fois mieux**.

***

Multi-classes : quelle différence entre moyenne **macro** et **weighted** ?
::
- **macro** : toutes les classes comptent autant, même les rares
- **weighted** : chaque classe pèse selon son effectif, ce qui masque les rares
