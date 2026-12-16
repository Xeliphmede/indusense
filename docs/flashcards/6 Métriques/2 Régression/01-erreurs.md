---
tags: [métriques, régression]
---
# Métriques de régression

- **MAE** ::: La moyenne des écarts en valeur absolue.
- **MSE** ::: La moyenne des écarts au carré.
- **RMSE** ::: La racine carrée de la MSE.
- Quel est l'intérêt de la **RMSE** par rapport à la MSE ? :: Elle revient dans l'unité de la cible, donc elle est lisible.
- **MAE** ou **RMSE** si les grosses erreurs sont graves ? :: La RMSE : le carré leur donne plus de poids.
- **MAE** ou **RMSE** pour résister aux valeurs extrêmes ? :: La MAE.
- Quand la **MAPE** est-elle inutilisable ? :: Quand la cible est proche de 0 : le pourcentage explose.
- Que signifie un **R² de 0** ? :: Le modèle ne fait pas mieux que prédire toujours la moyenne.
- Le **R²** peut-il être négatif ? :: Oui, quand le modèle fait pire que prédire la moyenne.
- Formule du **R²** ? :: $R^2 = 1 - \dfrac{MSE_{\text{modèle}}}{MSE_{\text{moyenne}}}$

***

Les erreurs d'un modèle sont −2, +3 et +10. Calculer **MAE** et **MSE**.
::
- MAE = (2 + 3 + 10) / 3 = **5**
- MSE = (4 + 9 + 100) / 3 ≈ **37,7**

L'erreur de 10 domine la MSE.
