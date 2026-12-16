---
tags: [métriques, roc, pr]
---
# ROC-AUC, PR-AUC et probabilités

- Quels axes pour la courbe **ROC** ? :: Le taux de vrais positifs (TPR, ou recall) en ordonnée, le taux de faux positifs (FPR) en abscisse.
- Quels axes pour la courbe **PR** ? :: La precision en ordonnée, le recall en abscisse.
- Comment s'interprète la **ROC-AUC** ? :: La probabilité qu'un positif tiré au hasard ait un score plus haut qu'un négatif tiré au hasard.
- Que vaut la **PR-AUC du hasard** ? :: Le taux de positifs (la prévalence), pas 0,5.
- Pourquoi la **ROC-AUC** est-elle flatteuse sur une classe rare ? :: Les nombreux vrais négatifs gardent le FPR très bas, même avec beaucoup de fausses alertes.
- Quelle AUC choisir pour une **classe rare** ? :: La **PR-AUC**.
- Que mesure le **Brier score** ? :: L'erreur quadratique moyenne entre la probabilité prédite et le résultat réel (0 ou 1). Plus il est bas, mieux c'est ; il se dégrade si le modèle est mal calibré.
- Quelles erreurs la **log loss** punit-elle le plus ? :: Les erreurs **confiantes** : une forte probabilité donnée à la mauvaise classe.

***

Avec **2 % de fraudes**, une PR-AUC de 0,40 est-elle bonne ?
::
Elle est très au-dessus du hasard, qui vaut 0,02 : **20 fois plus**.

Savoir si elle **suffit** dépend du besoin et du modèle de référence.

***

Multi-classes : quelle différence entre moyenne **macro** et **weighted** ?
::
- **macro** : moyenne simple, toutes les classes comptent autant, même les rares
- **weighted** : chaque classe pèse selon son effectif, ce qui peut masquer un mauvais score sur les rares
