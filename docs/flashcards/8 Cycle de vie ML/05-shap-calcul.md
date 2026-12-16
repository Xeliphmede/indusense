---
tags: [sprint-2, shap, fonctionnement]
---
# Comment SHAP calcule

- À quoi sert **SHAP** ? :: À expliquer pourquoi un modèle donne une prédiction, en répartissant l'écart à la prédiction moyenne entre les features.
- Comment obtenir une importance **globale** avec SHAP ? :: En faisant la moyenne des valeurs SHAP **absolues** de chaque feature sur tous les exemples.

***

Comment la **valeur de Shapley** d'une feature est-elle calculée ?
::
1. Prendre tous les ordres d'arrivée possibles des features
2. Dans chaque ordre, mesurer ce que la feature **ajoute** à la prédiction quand elle arrive
3. Faire la moyenne

Le nombre de cas explose avec le nombre de features : SHAP utilise donc des calculs adaptés au modèle ou des approximations.

***

Prédiction moyenne : 10. Avec A seule : 14. Avec B seule : 12. Avec A et B : 20. Calculer les **valeurs de Shapley**.
::
- A arrive en premier : $14 - 10 = 4$ ; en second : $20 - 12 = 8$ → moyenne **6**
- B arrive en premier : $12 - 10 = 2$ ; en second : $20 - 14 = 6$ → moyenne **4**

Vérification : $10 + 6 + 4 = 20$
