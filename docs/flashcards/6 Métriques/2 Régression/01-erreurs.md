---
tags: [métriques, régression]
---
# Métriques de régression

- **MAE** ::: *Mean Absolute Error* : la moyenne des valeurs absolues des erreurs. ^u6hruidh2
- **MSE** ::: *Mean Squared Error* : la moyenne des carrés des erreurs. ^dv2fh9qsh
- **RMSE** ::: *Root Mean Squared Error* : la racine carrée de la MSE. ^vm5eappsn
- Quel est l'intérêt de la **RMSE** par rapport à la MSE ? :: Elle revient dans l'unité de la cible, donc elle est lisible. ^gdq4muhw9
- **MAE** ou **RMSE** si les grosses erreurs sont graves ? :: La RMSE : le carré leur donne plus de poids. ^erqrnv449
- **MAE** ou **RMSE** pour résister aux valeurs extrêmes ? :: La MAE. ^tfc9ayz76
- Quand la **MAPE** est-elle inutilisable ? :: Quand la cible vaut 0 ou s'en approche : on divise par la valeur réelle, donc le pourcentage explose. ^mxzrh3yz9
- Que signifie un **R² de 0** ? :: Le modèle ne fait pas mieux que prédire toujours la moyenne de la cible. ^xgdmp79xt
- Le **R²** peut-il être négatif ? :: Oui, quand le modèle fait pire que prédire la moyenne. ^sy2j54kcn
- Formule du **R²** ? :: $R^2 = 1 - \dfrac{\sum (y_i - \hat{y}_i)^2}{\sum (y_i - \bar{y})^2}$ : l'erreur du modèle, rapportée à celle de la moyenne. ^nteepw7gc

***

Les erreurs d'un modèle sont −2, +3 et +10. Calculer **MAE** et **MSE**.
::
- MAE = (2 + 3 + 10) / 3 = **5**
- MSE = (4 + 9 + 100) / 3 ≈ **37,7**

L'erreur de 10 domine la MSE.
^vtcirnycw
