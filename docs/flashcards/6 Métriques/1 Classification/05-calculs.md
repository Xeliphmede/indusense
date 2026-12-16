---
tags: [métriques, fonctionnement]
---
# À quoi sert chaque métrique, et comment elle se calcule

- À quoi sert l'**accuracy**, et quand suffit-elle ? :: À donner la part totale de prédictions correctes : $\dfrac{TP + TN}{TP + TN + FP + FN}$. Elle suffit si les classes sont équilibrées et les erreurs de même gravité.
- À quoi sert la **matrice de confusion** ? :: À voir **quels types** d'erreurs fait le modèle à un seuil donné, ce qu'un score unique cache.
- À quoi sert la **ROC-AUC** ? :: À comparer la capacité de modèles à bien **classer par ordre** positifs et négatifs, sans choisir de seuil.
- À quoi sert la **PR-AUC** ? :: À résumer le compromis precision / recall sur tous les seuils, en se concentrant sur la classe positive, souvent rare.
- À quoi sert le **MCC** ? :: À résumer toute la matrice en un seul nombre, élevé seulement si le modèle réussit sur les deux classes.

***

Pourquoi le **F1** utilise-t-il une moyenne harmonique ?
::
Elle est tirée vers la **plus faible** des deux valeurs : un bon F1 exige une bonne precision **et** un bon recall.

Exemple : precision 1, recall 0,1

- Moyenne simple : 0,55
- F1 : $\dfrac{2 \times 1 \times 0{,}1}{1{,}1} \approx$ **0,18**

***

Quelle est la formule du **F-beta**, et que règle β ?
::
$$F_\beta = (1 + \beta^2)\, \frac{P \times R}{\beta^2 P + R}$$

β dit combien de fois le recall compte plus que la precision :

- β = 2 → recall favorisé
- β = 1 → équilibre (F1)
- β = 0,5 → precision favorisée

***

Comment la **courbe ROC** est-elle construite ?
::
1. Trier les exemples par score, du plus haut au plus bas
2. Abaisser le seuil pas à pas
3. À chaque seuil, calculer TPR et FPR, et placer un point
4. L'**AUC** est l'aire sous la courbe obtenue

***

Positifs notés 0,9 et 0,4 ; négatifs notés 0,6 et 0,2. Calculer la **ROC-AUC**.
::
On compare chaque positif à chaque négatif :

- 0,9 > 0,6 ✓ et 0,9 > 0,2 ✓
- 0,4 > 0,6 ✗ et 0,4 > 0,2 ✓

3 paires bien ordonnées sur 4 → **0,75**

***

Comment l'**average precision** (une façon de calculer la PR-AUC) fonctionne-t-elle ?
::
$$AP = \sum_n (R_n - R_{n-1})\, P_n$$

On descend dans la liste triée par score. À chaque positif trouvé, le recall augmente : on ajoute cette hausse, multipliée par la precision du moment.

***

Comment la **log loss** est-elle calculée ?
::
$$-\frac{1}{n}\sum_i \left[y_i \ln p_i + (1 - y_i) \ln(1 - p_i)\right]$$

Pour un cas positif :

- prédit à 0,9 → 0,11
- prédit à 0,1 → 2,30

Une erreur annoncée avec certitude coûte donc très cher.

***

Quelle est la formule du **MCC** ?
::
$$\frac{TP \times TN - FP \times FN}{\sqrt{(TP+FP)(TP+FN)(TN+FP)(TN+FN)}}$$

C'est la **corrélation** entre classes réelles et classes prédites.

***

À quoi sert une **courbe de calibration**, et comment la construit-on ?
::
À vérifier qu'une probabilité prédite correspond à une fréquence réelle.

1. Regrouper les prédictions par tranches (0 à 0,1, 0,1 à 0,2…)
2. Dans chaque tranche, comparer la probabilité moyenne à la part réelle de positifs
3. Un modèle bien calibré suit la **diagonale**

Pour corriger : *Platt scaling* ou régression isotonique.
