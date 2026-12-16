---
tags: [métriques, confusion]
---
# Matrice de confusion

- **FN** (faux négatif) ::: Un cas réellement positif, prédit négatif : un cas **raté**. ^brkru7z8d
- **FP** (faux positif) ::: Un cas réellement négatif, prédit positif : une **fausse alerte**. ^m6ypqiqnq
- Quelle est la classe **positive**, en général ? :: La classe à détecter (fraude, maladie, spam), souvent la plus rare. ^pud7hyyvn
- Formule du **recall** ? :: $\dfrac{TP}{TP + FN}$ ^e9m94zp6g
- Formule de la **precision** ? :: $\dfrac{TP}{TP + FP}$ ^ikka5q6q9
- À quelle question répond le **recall** ? :: « Parmi les cas **réellement positifs**, quelle part le modèle a-t-il détectée ? » ^f6my8nium
- À quelle question répond la **precision** ? :: « Parmi les cas **prédits positifs**, quelle part l'est vraiment ? » ^wd6xu44s3
- Formule du **taux de faux positifs** (FPR) ? :: $\dfrac{FP}{FP + TN}$ ^sudbzr5a4
- Qu'est-ce que la **specificity** ? :: La part des cas réellement négatifs prédits négatifs : $\dfrac{TN}{TN + FP} = 1 - FPR$. ^i4q5pa7xy

***

Un modèle lance **8 alertes**, dont 6 justes, pour **10 malades**. Precision et recall ?
::
- Precision = 6 / 8 = **75 %**
- Recall = 6 / 10 = **60 %**
^vx77n6zns
