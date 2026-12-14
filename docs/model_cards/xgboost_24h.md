# Model card — XGBoost, panne dans les 24 h (modèle retenu)

Fiche du modèle retenu, produit par le pipeline d'entraînement (`uv run python scripts/run_maintenance_pipeline.py`), selon le cadre
*Model Cards for Model Reporting* (Mitchell et al., 2019). Données : [`datasheet.md`](../datasheet.md). Synthèse :
[`synthese_modele_metrique.md`](../synthese_modele_metrique.md). Modèles écartés :
[régression logistique 12-36 h](logistic_regression_12-36h.md), [XGBoost 12-36 h](xgboost_12-36h.md).

## Décisions en bref

| Décision | Question | Options comparées | Critère | Résultat | Choix |
| --- | --- | --- | --- | --- | --- |
| 1. Métrique | Comment juger un modèle ? | Accuracy, Recall ou F2 par heure, PR-AUC, Recall par panne | Les FN (cas ratés) coûtent cher ; 12 h d'avance ; coût des alertes | Seul le Recall par panne compte des **pannes** et l'**avance** | **Aire sous la courbe Recall par panne / inspections par semaine** (baseline : calendrier), avec la PR-AUC en complément |
| 2. Cible | Que prédire ? | panne dans 1-24 h, panne dans 12-36 h | Aire, validation | 12-36 h un peu devant (0,713 contre 0,697), écart non démontré | **1-24 h** |
| 3. Algorithme | Lequel ? | régression logistique, Random Forest, XGBoost | PR-AUC (validation croisée, validation), aire | XGBoost premier en PR-AUC ; égalité sur l'aire en validation ; premier sur l'aire au test | **XGBoost** |
| 4. Hyperparamètres | Faut-il les optimiser ? | réglages de départ, Optuna (24 essais) | PR-AUC de validation | Optuna gagne en validation croisée (+0,007) mais perd en validation (−0,003) | **Réglages de départ** |
| 5. Seuil | À partir de quel score alerter ? | seuils de 0 à 1 | F2 maximal en validation | Recall par heure 65,5 %, Precision 29,5 % | **0,322** |

## 1. Détails du modèle

| | |
| --- | --- |
| Tâche | Classification binaire : une panne surviendra-t-elle dans les 24 h (fenêtres `t+1` à `t+24`) ? |
| Algorithme | Gradient boosting d'arbres (XGBoost 3.4, API scikit-learn) |
| Réglages | `learning_rate=0.03`, `max_depth=6`, `min_child_weight=100`, `subsample=0.8`, `colsample_bytree=0.8`, `scale_pos_weight` = négatifs / positifs du train (≈ 5) |
| Arrêt précoce | Jusqu'à 2 000 arbres ; arrêt quand la PR-AUC de validation ne progresse plus depuis 100 arbres : **155 arbres** |
| Entrées | Les 88 features du gold, brutes, `NaN` compris (gérés nativement), sans standardisation |
| Sortie | Score entre 0 et 1. Il n'est pas calibré : ce n'est pas une probabilité réelle |
| Règle de décision | Alerte si score ≥ **0,322**. Une alerte déclenche une inspection ; la machine ne redéclenche pas d'inspection pendant 24 h |
| Version | Registre MLflow `indusense-panne-24h`, version 2, produite par `scripts/run_maintenance_pipeline.py` (2026-12-14) |
| Licence | Code du dépôt ; données sous licence MIT, usage pédagogique uniquement |

Le pipeline rejoue toute la chaîne et enregistre dans MLflow les réglages, les métriques ci-dessous, les figures,
les raisons SHAP de chaque alerte, ainsi que la durée, l'énergie et le CO₂ de chaque étape.

## 2. Usage prévu

- **Usage** : aider à planifier des inspections préventives, en signalant les machines à risque de panne dans les
  24 h.
- **Utilisateurs visés** : responsables maintenance, dans le cadre de la formation.
- **Hors périmètre** :
  - production : le jeu de données l'interdit ;
  - décision automatique d'arrêt ou de sécurité ;
  - remplacer les procédures de sécurité existantes ;
  - évaluer des opérateurs ;
  - autres machines ou sites sans nouvelle évaluation.

## 3. Métriques et pourquoi

- **Critère métier : Recall par panne avec au moins 12 h d'avance.** Une panne est anticipée si une inspection a
  été déclenchée entre 36 h et 13 h avant elle (au moins 12 h pour planifier l'intervention). Il est toujours lu
  avec le nombre d'inspections par machine et par semaine, et comparé à un **calendrier** d'inspections, qui à
  x inspections par semaine donne un Recall par panne de x / 7.
- **Comparer des modèles** : aire sous la courbe Recall par panne / inspections par semaine, de 0 à 7 (calendrier :
  0,5 ; modèle parfait : 1), et PR-AUC par heure (hasard : le taux de positifs, 0,17).
- **Choisir le seuil** : F2 maximal en validation. Le F2 compte des heures et favorise le Recall (β = 2) ; il ne
  vise pas directement les 12 h d'avance : les conséquences par panne sont donc données ci-dessous, avec les seuils
  qui viseraient un Recall par panne donné.

## 4. Données

- **Entraînement** : partie `train` du gold (93 990 heures, 726 pannes, juin 2025 à février 2026).
- **Réglages** (arrêt précoce, seuil) : `validation` (20 145 heures, 159 pannes, février à avril 2026).
- **Évaluation finale** : `test` (19 785 heures, 156 pannes, avril à juin 2026).
- **Optimisation des hyperparamètres** : validation croisée temporelle à 3 plis découpés dans le train, avec un trou
  de 24 h entre entraînement et validation de chaque pli.
- **Cible** : reconstruite sans la fuite du label fourni ([ADR-005](../adr/005-fenetre-cible-apres-heure-mesuree.md)).
  Taux de positifs : 16,6 % sur le train.

## 5. Résultats

**Comparaison des modèles** (cible 24 h, réglages de départ ; `tuning-optuna.ipynb`, pipeline) :

| | Régression logistique | Random Forest | **XGBoost** |
| --- | ---: | ---: | ---: |
| PR-AUC, validation croisée (3 plis du train) | 0,522 | 0,542 | **0,554** |
| PR-AUC, validation | 0,553 | 0,579 | **0,582** |
| PR-AUC, test | 0,546 | **0,601** | 0,596 |
| Aire Recall par panne, validation | 0,697 | **0,698** | 0,697 |
| Aire Recall par panne, test | 0,698 | 0,710 | **0,722** |

**Au seuil 0,322**, critère métier (au moins 12 h d'avance) :

| | Validation | Test | Calendrier au même budget (test) |
| --- | ---: | ---: | ---: |
| Recall par panne | 73,5 % (114 / 155) | **79,7 % (122 / 153)** | ≈ 57,5 % |
| FN (pannes ratées) | 41 | **31** | ≈ 65 |
| Inspections par machine et par semaine | 3,8 | 4,0 | 4,0 |
| Avance de la première inspection | — | médiane 23 h (de 12 à 35 h) | — |

Les pannes évaluables (153 au test) sont celles dont la fenêtre de 36 h précédente est entièrement dans la période.

**Par heure, au seuil 0,322** :

| | Validation | Test |
| --- | ---: | ---: |
| Precision | 29,5 % | 29,5 % |
| Recall | 65,5 % | 69,8 % |
| F2 | 0,526 | 0,548 |
| TP / FP / FN / TN | 2 274 / 5 438 / 1 198 / 11 235 | 2 425 / 5 805 / 1 051 / 10 504 |
| ROC-AUC | 0,736 | 0,760 |

**Compromis Recall par panne / inspections** (validation), à choisir avec l'atelier :

| Recall par panne visé | Inspections par machine et par semaine | Seuil |
| --- | ---: | ---: |
| 70 % | 3,2 | 0,353 |
| **73,5 % (seuil F2 retenu)** | **3,8** | **0,322** |
| 80 % | 4,5 | 0,298 |
| 90 % | 5,8 | 0,252 |
| 95 % | 6,4 | 0,228 |

## 6. Pourquoi ce modèle

1. **Le meilleur classement des heures, régulier** : première PR-AUC en validation croisée (0,554) et en validation
   (0,582), deuxième de peu au test (0,596 contre 0,601 pour la Random Forest).
2. **Premier sur le critère métier au test** : aire de 0,722, contre 0,710 et 0,698. Sur la validation, les trois
   modèles sont à égalité (0,697 à 0,698).
3. **Il exploite le signal principal** : le risque dépend surtout de l'historique des incidents, avec des effets de
   seuil (quelques incidents récents font fortement monter le risque), que les arbres captent mieux qu'un modèle
   linéaire.
4. **Rapide** : quelques secondes d'entraînement, quelques dizaines de millisecondes pour prédire le test.
5. **Explicable** : SHAP (`TreeExplainer`, exact) donne la contribution de chaque feature à chaque alerte ; le
   pipeline les regroupe par famille (section 7).

## 7. Interprétation

Effet moyen des familles de features sur le test (moyenne des |contributions| SHAP, en log-cote) :

| Famille | Effet |
| --- | ---: |
| Incidents passés | 0,718 |
| Température | 0,257 |
| Pression | 0,142 |
| Rotation | 0,117 |
| Tension | 0,097 |
| Maintenance | 0,090 |
| Production | 0,028 |

Features les plus influentes : `incident_max_severity_prev_24h` (0,448), `incident_count_prev_24h` (0,251),
`temp_mean_24h` (0,134), `temp_max_24h` (0,120), `days_since_last_maintenance` (0,080). Le modèle s'appuie
d'abord sur la gravité et le nombre d'incidents des dernières 24 h : les pannes arrivent en série. Les capteurs
apportent un complément.

## 8. Considérations éthiques

- **Aucune donnée personnelle** en entrée.
- **Excès de confiance** : au seuil retenu, 20 % des pannes du test ne sont pas anticipées de 12 h. Le modèle
  complète les procédures de maintenance et de sécurité, il ne les remplace pas.
- **Cible = incident déclaré** : si certaines équipes déclarent moins, le modèle apprend leurs habitudes autant
  que l'état des machines, d'autant plus qu'il s'appuie surtout sur l'historique des incidents.

## 9. Limites et recommandations

- **Avance de l'alerte.** La cible porte sur les 24 h qui suivent, pas sur la fenêtre de 12 à 36 h demandée par
  le besoin. Le Recall par panne à 12 h d'avance n'est donc pas ce que le modèle optimise ; une cible 12-36 h
  faisait un peu mieux en validation (aire 0,713 contre 0,697), sans écart démontré.
- **Choix appuyé en partie sur le test.** Sur la validation, l'aire ne départage pas les trois modèles ; l'avance
  de XGBoost n'apparaît qu'au test, qui devait seulement vérifier. Elle est à confirmer sur une nouvelle période.
- **Le seuil F2 laisse 20 à 27 % des pannes sans inspection à 12 h.** Viser 95 % demanderait environ 6,4
  inspections par machine et par semaine (validation), presque une par jour. Le seuil est à fixer avec l'atelier,
  à partir du tableau de compromis.
- **Le modèle apprend surtout les séries d'incidents**, moins une dégradation des capteurs.
- **`temp_zscore_machine` et `pressure_zscore_machine`** ont un mode de calcul non documenté dans le gold. S'ils
  utilisent toute la période de la machine, ils voient le futur. À vérifier avant toute réutilisation.
- **La règle d'inspection est une hypothèse** (24 h sans nouvelle inspection après une alerte), à valider avec
  l'atelier.
- **Dérive** : réentraîner et réévaluer à chaque nouvelle extraction (`scripts/run_maintenance_pipeline.py`) ; surveiller le nombre
  d'inspections et le Recall par panne.
- **Scores non calibrés** : calibrer avant de les présenter comme des probabilités.
