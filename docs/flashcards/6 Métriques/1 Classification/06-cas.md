---
tags: [metriques, classification, cas, quiz]
---
# Cas pratiques

- Une **ROC-AUC de 0,5** veut-elle dire que le modèle a raison une fois sur deux ? :: Non : elle veut dire que ses scores n'ordonnent pas mieux positifs et négatifs que le hasard. Ce n'est pas une accuracy.
- Que révèle une **ROC-AUC nettement inférieure à 0,5** ? :: Des scores **inversés** : le modèle note les négatifs plus haut que les positifs. Vérifier l'ordre des classes ou des étiquettes.
- Faut-il **réentraîner** le modèle pour changer le seuil de décision ? :: Non : les scores ne changent pas, seule la décision prise à partir d'eux change.
- Changer le **seuil** modifie-t-il la ROC-AUC ou la PR-AUC ? :: Non : elles sont calculées sur tous les seuils à la fois. Seuls precision, recall, F1 et accuracy changent.

***

1 000 transactions, 40 fraudes. Le modèle lance **50 alertes, dont 20 justes**. Retrouver la matrice de confusion, la precision et le recall.
::
- TP = 20, FP = 50 − 20 = 30
- FN = 40 − 20 = 20, TN = 1 000 − 70 = 930
- Precision = 20 / 50 = **0,4**
- Recall = 20 / 40 = **0,5**

***

Un détecteur de fraude a **95 % d'accuracy**, avec 4 % de fraudes. Est-ce bon signe ?
::
Non : répondre toujours « normal » donnerait **96 %**.

L'accuracy ne dit rien ici. Il faut regarder la precision, le recall et la PR-AUC.

***

40 malades à trouver. Test **A** : 30 alertes, dont 24 justes. Test **B** : 80 alertes, dont 36 justes. Un malade raté coûte 10 fois une fausse alerte. Lequel choisir ?
::
| | Precision | Recall | Coût |
|---|---|---|---|
| A | 0,80 | 0,60 | 16 × 10 + 6 = 166 |
| B | 0,45 | 0,90 | 4 × 10 + 44 = **84** |

**B** : sa precision est plus basse, mais il coûte deux fois moins cher.

***

Un cas raté coûte **900 €**, une fausse alerte **100 €**. Quel seuil minimise le coût moyen ?
::
$$s = \frac{C_{FP}}{C_{FP} + C_{FN}} = \frac{100}{100 + 900} = \mathbf{0{,}1}$$

On alerte dès que le coût attendu du silence, $p \times 900$, dépasse celui de l'alerte, $(1 - p) \times 100$.

Valable seulement si les probabilités sont bien **calibrées**.

***

10 000 cas, 100 positifs. Le modèle en trouve 80 et lance 500 fausses alertes. Pourquoi la **ROC** paraît-elle bonne, et pas la courbe **PR** ?
::
- FPR = 500 / 9 900 ≈ **5 %** : excellent en apparence
- Precision = 80 / 580 ≈ **14 %** : 6 alertes sur 7 sont fausses

Le FPR est divisé par l'énorme nombre de négatifs, pas la precision.
