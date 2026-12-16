---
tags: [métriques, régression, fonctionnement]
---
# À quoi sert chaque métrique, et comment la lire

- À quoi sert la **MAE**, et comment la lire ? :: À donner l'erreur moyenne dans l'unité de la cible : une MAE de 5 € veut dire que le modèle se trompe de 5 € en moyenne.
- À quoi sert la **RMSE** ? :: À mesurer l'erreur dans l'unité de la cible en pénalisant davantage les grosses erreurs.
- Que révèle une **RMSE bien plus grande que la MAE** ? :: Quelques erreurs très fortes : si toutes les erreurs étaient égales, RMSE et MAE le seraient aussi.
- À quoi sert le **R²** ? :: À mesurer la part de la variance de la cible expliquée par le modèle, par rapport à une prédiction constante (la moyenne).
- À quoi sert la **MAPE** ? :: À exprimer l'erreur en pourcentage de la valeur réelle, pour comparer des séries d'échelles différentes.

***

Formule de la **MAPE**, et son défaut caché ?
::
$$\frac{100}{n}\sum_i \left|\frac{y_i - \hat{y}_i}{y_i}\right|$$

Elle est asymétrique : une sous-estimation coûte au plus 100 % (prédictions positives), une surestimation n'a pas de limite. Elle favorise donc les modèles qui prédisent trop bas.

***

Un modèle a une MSE de 4 ; prédire la moyenne donne une MSE de 16. Calculer et interpréter le **R²**.
::
$R^2 = 1 - \dfrac{4}{16} = \mathbf{0{,}75}$

Le modèle explique 75 % de la variance de la cible.
