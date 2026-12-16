---
tags: [glossaire, sprint-3, drift, fonctionnement]
---
# Comment détecter une dérive

- À quoi sert le test de **Kolmogorov-Smirnov** pour le drift ? :: À vérifier si une variable numérique a changé de distribution : il mesure l'écart maximal entre les deux fonctions de répartition.
- Pourquoi une **dérive des données** ne prouve-t-elle pas une baisse de performance ? :: Elle peut toucher une variable peu utile au modèle. Il faut mesurer aussi les métriques dès que les vraies réponses arrivent.

***

À quoi sert le **PSI**, et comment est-il calculé ?
::
Le *Population Stability Index* mesure combien une distribution a changé depuis l'entraînement.

1. Découper la variable en tranches
2. Comparer la part de données dans chaque tranche, avant ($e_i$) et maintenant ($a_i$)

$$PSI = \sum_i (a_i - e_i)\,\ln\frac{a_i}{e_i}$$

Repères courants : moins de 0,1 stable ; 0,1 à 0,25 à surveiller ; plus de 0,25 dérive forte.
