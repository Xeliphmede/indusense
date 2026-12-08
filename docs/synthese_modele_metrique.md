# B5 — Synthèse : choix de la métrique et du modèle

Détails : `machine-learning.ipynb`, [model card du modèle retenu](model_cards/logistic_regression_12-36h.md),
[model card de XGBoost](model_cards/xgboost_12-36h.md), [datasheet](datasheet.md).

## Le besoin réel

- **Ne pas rater de panne** : un FN (cas raté, arrêt non planifié) coûte plus cher qu'un FP (fausse alerte, une
  inspection pour rien).
- **Au moins 12 h d'avance** pour planifier l'intervention.
- **Un budget d'inspections limité** : alerter en permanence n'est pas une solution.
- **Des alertes explicables** : l'atelier doit comprendre pourquoi une machine est signalée.

## Ce qui a été testé

| Sujet | Options testées | Retenu |
| --- | --- | --- |
| Cible | label fourni (fuite : il compte la panne déjà en cours), panne dans 1-24 h, panne dans 12-36 h | **12-36 h** |
| Métrique | Accuracy, Recall / Precision / F2 par heure, PR-AUC, ROC-AUC, Recall par panne | **Recall par panne**, lu avec les inspections par semaine |
| Algorithme | régression logistique, XGBoost | **Régression logistique** |
| Features | 88 du gold, 105 avec 17 features de dégradation lente | **88 du gold** |
| Seuil | 0,5, F2 maximal, Recall par panne visé | **Recall par panne de 95 %** en validation |

## Pourquoi cette métrique

| Métrique | Problème pour ce cas d'usage |
| --- | --- |
| Accuracy | Prédire « jamais de panne » donne 82,8 % sans détecter une seule panne |
| ROC-AUC | Flatteuse quand le positif est rare (16,8 %) |
| PR-AUC, Recall, Precision, F2 | Comptent des **heures** : une panne vaut jusqu'à 24 lignes, et rien ne vérifie les 12 h d'avance |
| **Recall par panne** | Part des pannes anticipées d'au moins 12 h (TP : inspection entre 35 h et 12 h avant la panne, FN : aucune). Mesure exactement le besoin |

Le Recall atteint 100 % en alertant tout. Il est donc toujours lu avec son coût, le nombre d'inspections par
machine et par semaine, et comparé à une baseline : un calendrier d'inspections, qui à x inspections par semaine
donne un Recall par panne de x / 7. Pour comparer les modèles, l'aire sous la courbe « Recall par panne selon les
inspections » vaut 0,5 pour le calendrier et 1 pour un modèle parfait.

## Pourquoi ce modèle : performance, interprétabilité, besoin

**Performance.** Aire en validation, avec un intervalle à 95 % par bootstrap sur les 155 pannes (section 8.2
du notebook) :

| Variante | Aire | Écart avec la meilleure aire | Moins bonne ? |
| --- | ---: | --- | --- |
| Régression logistique, 12-36 h, features enrichies | 0,719 | — | — |
| XGBoost, 12-36 h, features gold | 0,715 | −0,004 [−0,037 ; +0,025] | non |
| **Régression logistique, 12-36 h, features gold (retenue)** | **0,713** | −0,006 [−0,015 ; +0,004] | non |
| Régression logistique, 1-24 h | 0,697 | −0,021 [−0,038 ; −0,004] | **oui** |
| Baseline calendrier | 0,500 | — | — |

**Règle de choix**, fixée avant de lire les résultats : parmi les variantes qui ne sont pas significativement
moins bonnes que la meilleure, la plus simple.

Le seul gain démontré vient de la **cible** : prédire directement la fenêtre 12-36 h, alignée sur le besoin.
XGBoost et les features enrichies font « un peu mieux » sur certains chiffres (PR-AUC par heure de 0,596 contre
0,546 pour XGBoost, aire de 0,719 contre 0,713 pour les features enrichies), mais ces écarts sont soit hors du
besoin réel, soit dans le bruit.

**Interprétabilité.** La régression logistique donne un coefficient signé par feature : une tension et une
température moyennes élevées et des incidents récents augmentent le risque. XGBoost demanderait SHAP pour expliquer
chaque alerte.

**Robustesse.** Sur la cible 12-36 h, XGBoost s'arrête dès le 3e arbre : ses scores ne prennent que quelques
valeurs, et un Recall par panne de 95 % l'oblige à alerter en permanence. Les 17 features enrichies sont autant de
calculs à maintenir en production, pour un gain non démontré.

**Conclusion.** À performance égale sur le besoin réel, le plus simple l'emporte : **régression logistique, cible
12-36 h, features du gold**. Une performance légèrement supérieure, ou supérieure sur une métrique qui ne mesure
pas le besoin, ne justifie ni un modèle moins lisible ni des features en plus.

## Résultat sur le test

Seuil fixé sur la validation pour un Recall par panne de 95 %, appliqué une seule fois au test (153 pannes) :

| | Modèle retenu | Baseline calendrier, même budget |
| --- | ---: | ---: |
| Recall par panne | **93,5 %** (143 / 153) | ≈ 85 % |
| FN (cas ratés) | **10** | ≈ 23 |
| Inspections par machine et par semaine | 5,9 | 5,9 |

À budget égal, le modèle divise par plus de deux les cas ratés. Un Recall par panne de 100 % demanderait une
inspection par jour, ce que fait déjà le calendrier.

## Limites

- **Signal modéré** : 12 h avant une panne, le modèle repère des périodes à risque plus qu'une dégradation des
  capteurs.
- **Règle d'inspection à valider avec l'atelier** : après une alerte, la machine n'est pas réinspectée pendant
  24 h.
- **Une seule période de validation**, à compléter par une validation croisée temporelle.
- **Jeu pédagogique**, à ne pas utiliser en production.
