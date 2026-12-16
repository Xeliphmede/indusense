---
tags: [métriques, confusion]
---
# Matrice de confusion

- **FN** (faux négatif) ::: Un cas réellement positif, prédit négatif : un cas **raté**.
- **FP** (faux positif) ::: Un cas réellement négatif, prédit positif : une **fausse alerte**.
- Quelle est la classe **positive**, en général ? :: La classe à détecter (fraude, maladie, spam), souvent la plus rare.
- Formule du **recall** ? :: $\dfrac{TP}{TP + FN}$
- Formule de la **precision** ? :: $\dfrac{TP}{TP + FP}$
- À quelle question répond le **recall** ? :: « Parmi les cas **réellement positifs**, quelle part le modèle a-t-il détectée ? »
- À quelle question répond la **precision** ? :: « Parmi les cas **prédits positifs**, quelle part l'est vraiment ? »
- Formule du **taux de faux positifs** (FPR) ? :: $\dfrac{FP}{FP + TN}$
- Qu'est-ce que la **specificity** ? :: La part des cas réellement négatifs prédits négatifs : $\dfrac{TN}{TN + FP} = 1 - FPR$.

***

Un modèle lance **8 alertes**, dont 6 justes, pour **10 malades**. Precision et recall ?
::
- Precision = 6 / 8 = **75 %**
- Recall = 6 / 10 = **60 %**
