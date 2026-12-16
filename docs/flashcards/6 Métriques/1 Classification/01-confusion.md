---
tags: [métriques, confusion]
---
# Matrice de confusion

- **FN** (faux négatif) ::: Un cas positif **raté** par le modèle.
- **FP** (faux positif) ::: Une **fausse alerte**.
- Quelle est la classe **positive**, en général ? :: La classe à détecter (panne, fraude, maladie), souvent la plus rare.
- Formule du **recall** ? :: $\dfrac{TP}{TP + FN}$
- Formule de la **precision** ? :: $\dfrac{TP}{TP + FP}$
- À quelle question répond le **recall** ? :: « Parmi les vrais positifs, combien en ai-je trouvé ? »
- À quelle question répond la **precision** ? :: « Parmi mes alertes, combien sont justes ? »
- Formule du **taux de fausses alertes** (FPR) ? :: $\dfrac{FP}{FP + TN}$
- Qu'est-ce que la **specificity** ? :: Le recall de la classe négative : la part des négatifs réels laissés tranquilles.

***

Un modèle lance **8 alertes**, dont 6 justes, pour **10 malades**. Precision et recall ?
::
- Precision = 6 / 8 = **75 %**
- Recall = 6 / 10 = **60 %**
