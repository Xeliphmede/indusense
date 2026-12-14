# B5 — Synthèse : choix de la métrique et du modèle

Détails : `machine-learning.ipynb`, `tuning-optuna.ipynb`, pipeline `scripts/run_maintenance_pipeline.py`,
[model card du modèle retenu](model_cards/xgboost_24h.md), [datasheet](datasheet.md). Modèles écartés :
[régression logistique 12-36 h](model_cards/logistic_regression_12-36h.md),
[XGBoost 12-36 h](model_cards/xgboost_12-36h.md).

**Modèle retenu : XGBoost, cible « panne dans les 24 h », features du gold, réglages de départ, seuil 0,322.**
Il remplace la régression logistique 12-36 h retenue le 08/12 (section « Première décision »).

## Le besoin réel

- **Ne pas rater de panne** : un FN (cas raté, arrêt non planifié) coûte plus cher qu'un FP (fausse alerte, une
  inspection pour rien).
- **Au moins 12 h d'avance** pour planifier l'intervention.
- **Un budget d'inspections limité** : alerter en permanence n'est pas une solution.
- **Des alertes explicables** : l'atelier doit comprendre pourquoi une machine est signalée.

## Ce qui a été testé

| Sujet | Options testées | Retenu |
| --- | --- | --- |
| Cible | label fourni (fuite : il compte la panne déjà en cours), panne dans 1-24 h, panne dans 12-36 h | **1-24 h** |
| Métrique | Accuracy, Recall / Precision / F2 par heure, PR-AUC, ROC-AUC, Recall par panne | **Recall par panne**, lu avec les inspections par semaine, et PR-AUC |
| Algorithme | régression logistique, Random Forest, XGBoost | **XGBoost** |
| Features | 88 du gold, 105 avec 17 features de dégradation lente | **88 du gold** |
| Hyperparamètres | réglages de départ ; grid search, random search, Optuna sur validation croisée temporelle | **Réglages de départ** |
| Seuil | 0,5, F2 maximal, Recall par panne visé | **F2 maximal** en validation (0,322) |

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

**Performance.** Les trois modèles, cible 24 h, réglages de départ :

| | Régression logistique | Random Forest | **XGBoost** |
| --- | ---: | ---: | ---: |
| PR-AUC, validation croisée (3 plis du train) | 0,522 | 0,542 | **0,554** |
| PR-AUC, validation | 0,553 | 0,579 | **0,582** |
| PR-AUC, test | 0,546 | **0,601** | 0,596 |
| Aire Recall par panne, validation | 0,697 | **0,698** | 0,697 |
| Aire Recall par panne, test | 0,698 | 0,710 | **0,722** |

XGBoost classe le mieux les heures, de façon régulière (premier en validation croisée et en validation, deuxième
de peu au test). Sur le critère métier, les trois modèles sont à égalité en validation ; XGBoost passe devant au
test (0,722).

**Hyperparamètres.** Optuna (24 essais, 3 plis temporels) gagne +0,007 de PR-AUC en validation croisée mais perd
0,003 en validation : on garde les réglages de départ. La grid search et la random search arrivent au même constat.

**Interprétabilité.** SHAP (`TreeExplainer`, exact pour les arbres) explique chaque alerte. Les contributions sont
lues par famille de features, car les features jumelles se compensent : les incidents passés dominent, puis la
température, la pression et la rotation.

**Besoin.** Le risque dépend surtout de l'historique des incidents, avec des effets de seuil que les arbres captent
mieux qu'un modèle linéaire. XGBoost s'entraîne en quelques secondes et prédit le test en quelques dizaines de
millisecondes.

**Conclusion.** **XGBoost, cible 1-24 h, features du gold, réglages de départ.** Ce choix privilégie le classement
des heures (PR-AUC) et le résultat au test ; il est discuté dans les limites.

## Résultat sur le test

Seuil fixé au F2 maximal sur la validation (0,322), appliqué au test. Critère métier : une panne est anticipée si une
inspection a eu lieu entre 36 h et 13 h avant elle (153 pannes évaluables).

| | Modèle retenu | Baseline calendrier, même budget |
| --- | ---: | ---: |
| Recall par panne | **79,7 %** (122 / 153) | ≈ 57,5 % |
| FN (cas ratés) | **31** | ≈ 65 |
| Inspections par machine et par semaine | 4,0 | 4,0 |

À budget égal, le modèle divise par deux les cas ratés. Viser 95 % de Recall par panne demanderait environ 6,4
inspections par machine et par semaine (validation) : le seuil est à fixer avec l'atelier
([tableau de compromis](model_cards/xgboost_24h.md#5-résultats)).

## Limites

- **Avance** : la cible porte sur les 24 h qui suivent, pas sur la fenêtre de 12 à 36 h du besoin. La régression
  logistique 12-36 h faisait un peu mieux sur l'aire en validation (0,713 contre 0,697), sans écart démontré.
- **Choix appuyé en partie sur le test** : en validation, l'aire ne départage pas les modèles. L'avance de XGBoost
  au test est à confirmer sur une nouvelle période.
- **Signal** : le modèle repère surtout les séries d'incidents, moins une dégradation des capteurs.
- **Règle d'inspection à valider avec l'atelier** : après une alerte, la machine n'est pas réinspectée pendant
  24 h.
- **Jeu pédagogique**, à ne pas utiliser en production.

## Première décision (08/12) : régression logistique 12-36 h

Avant la validation croisée et la comparaison avec la Random Forest, le choix s'était porté sur une régression
logistique prédisant la fenêtre 12-36 h, avec un seuil visant 95 % de Recall par panne
([model card](model_cards/logistic_regression_12-36h.md)). Aire en validation, avec un intervalle à 95 % par
bootstrap sur les 155 pannes (section 8.2 de `machine-learning.ipynb`) :

| Variante | Aire | Écart avec la meilleure aire | Moins bonne ? |
| --- | ---: | --- | --- |
| Régression logistique, 12-36 h, features enrichies | 0,719 | — | — |
| XGBoost, 12-36 h, features gold | 0,715 | −0,004 [−0,037 ; +0,025] | non |
| Régression logistique, 12-36 h, features gold | 0,713 | −0,006 [−0,015 ; +0,004] | non |
| XGBoost, 1-24 h, features gold | 0,697 | −0,022 [−0,048 ; +0,001] | non |
| Régression logistique, 1-24 h | 0,697 | −0,021 [−0,038 ; −0,004] | **oui** |
| Baseline calendrier | 0,500 | — | — |

Au test, elle anticipait 93,5 % des pannes (10 FN) pour 5,9 inspections par machine et par semaine. Sur la cible
12-36 h, XGBoost s'arrêtait dès le 3e arbre et ses scores ne permettaient pas de régler le seuil
([model card](model_cards/xgboost_12-36h.md)).
