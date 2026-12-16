---
tags: [metriques, regression, cas, quiz]
---
# Cas pratiques

- Un **R² de −0,3** veut-il dire que le modèle explique 30 % de la variance ? :: Non : son erreur quadratique est 30 % **plus grande** que celle d'une prédiction toujours égale à la moyenne.

***

Erreurs de A : 4, 4, 4, 4. Erreurs de B : 1, 1, 1, 9. Quel modèle gagne selon la **MAE** ? Selon la **RMSE** ?
::
| | MAE | RMSE |
|---|---|---|
| A | 4 | **4** |
| B | **3** | $\sqrt{84 \div 4} \approx 4{,}6$ |

B gagne en MAE, A gagne en RMSE : le carré fait peser lourd l'erreur de 9.

On choisit selon le besoin : une grosse erreur est-elle bien plus grave que plusieurs petites ?
