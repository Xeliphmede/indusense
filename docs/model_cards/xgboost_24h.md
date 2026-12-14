# Model card — XGBoost, panne dans les 24 h (modèle retenu)

Fiche du modèle retenu, selon le cadre *Model Cards for Model Reporting* (Mitchell et al., 2019). Le pourquoi des
choix (métriques, cible, algorithme) est expliqué dans la [synthèse](../synthese_modele_metrique.md) ; les données,
dans la [datasheet](../datasheet.md). Modèles écartés : [régression logistique 12-36 h](logistic_regression_12-36h.md),
[XGBoost 12-36 h](xgboost_12-36h.md).

## Décisions en bref

| Décision | Options comparées | Critère | Résultat | Choix |
| --- | --- | --- | --- | --- |
| Métrique | Accuracy, Precision, Recall, F2, ROC-AUC, PR-AUC, Recall par panne | Pannes ratées coûteuses, 12 h d'avance, budget d'inspections | Seul le Recall par panne compte des **pannes** et vérifie l'**avance** | **Recall par panne** et son aire (critère métier), **PR-AUC** pour comparer les modèles |
| Cible | panne dans 1-24 h, dans 12-36 h | Aire, validation | 12-36 h un peu devant (0,713 contre 0,697), écart non démontré | **1-24 h** |
| Algorithme | régression logistique, Random Forest, XGBoost | PR-AUC (validation croisée, validation), aire | XGBoost premier en PR-AUC ; égalité sur l'aire en validation ; premier au test | **XGBoost** |
| Hyperparamètres | réglages de départ, 3 études Optuna (15 à 40 essais) | PR-AUC de validation | Optuna gagne en validation croisée (jusqu'à +0,010) mais perd en validation (−0,005 à −0,008) | **Réglages de départ** |
| Seuil | seuils de 0 à 1 | F2 maximal en validation | Recall par heure 65,5 %, Precision 29,5 % | **0,322** |

## 1. Détails du modèle

| | |
| --- | --- |
| Tâche | Classification binaire : une panne surviendra-t-elle entre `t+1` h et `t+24` h ? |
| Algorithme | Gradient boosting d'arbres (XGBoost 3.4, API scikit-learn) : des arbres ajoutés un par un, chacun corrigeant les erreurs des précédents |
| Réglages | `learning_rate=0.03`, `max_depth=6`, `min_child_weight=100`, `subsample=0.8`, `colsample_bytree=0.8`, `scale_pos_weight` = négatifs / positifs du train (≈ 5) pour compenser la rareté des pannes |
| Arrêt précoce | Au plus 2 000 arbres ; arrêt quand la PR-AUC de validation ne progresse plus depuis 100 arbres : **155 arbres** |
| Entrées | Les 88 features du gold, brutes, valeurs manquantes comprises (gérées par XGBoost), sans standardisation |
| Sortie | Score entre 0 et 1, non calibré : ce n'est pas une probabilité réelle |
| Règle de décision | Alerte si score ≥ **0,322**. Une alerte déclenche une inspection ; la machine ne redéclenche pas d'inspection pendant 24 h |
| Explication de chaque alerte | Type (**rechute**, **capteur**, **contexte**), fiabilité du type mesurée en validation, features décisives avec leur valeur (SHAP) |
| Version | `models/maintenance_xgboost_24h.json` ; registre MLflow `indusense-panne-24h`, version 5 (empreinte SHA-256 du fichier en tag : un réentraînement identique ne crée pas de version) |
| Reproduire | `uv run python scripts/run_maintenance_pipeline.py --horizon 24` (environ 40 s ; `--tune` pour rejouer l'optimisation) |
| Licence | Code du dépôt ; données sous licence MIT, usage pédagogique uniquement |

## 2. Usage prévu

- **Usage** : aider à planifier des inspections préventives, en signalant les machines à risque de panne dans les
  24 h, les alertes **rechute** en priorité.
- **Utilisateurs visés** : responsables maintenance, dans le cadre de la formation.
- **Hors périmètre** : production (le jeu de données l'interdit) ; décision automatique d'arrêt ou de sécurité ;
  remplacement des procédures de sécurité ; évaluation des opérateurs ; autres machines ou sites sans nouvelle
  évaluation.

## 3. Données et métriques

- **Entraînement** : `train` du gold (93 990 heures, 726 pannes, juin 2025 à février 2026), 16,6 % de positifs.
- **Réglages** (arrêt précoce, seuil, choix des hyperparamètres) : `validation` (20 145 heures, 159 pannes, février
  à avril 2026).
- **Évaluation finale**, lue une seule fois : `test` (19 785 heures, 156 pannes, avril à juin 2026).
- **Optimisation** : validation croisée temporelle, 3 plis découpés dans le train, séparés de 24 h.
- **Cible** reconstruite sans la fuite du label fourni ([ADR-005](../adr/005-fenetre-cible-apres-heure-mesuree.md)).
- **Métriques** ([définitions](../synthese_modele_metrique.md#2-les-métriques)) :
  - **Recall par panne** : part des pannes précédées d'une inspection entre 36 h et 13 h avant elles, toujours lu
    avec le nombre d'inspections par machine et par semaine, face à un calendrier au même budget (x inspections par
    semaine anticipent x / 7 des pannes) ;
  - **aire Recall par panne** : sa moyenne pour un budget de 0 à 7 inspections par semaine (calendrier 0,5, parfait
    1) ;
  - **PR-AUC** : qualité du classement des heures, tous seuils confondus (hasard 0,17) ;
  - **F2** : compromis Precision / Recall où le Recall compte double, utilisé pour fixer le seuil.

## 4. Résultats

**Comparaison** (cible 24 h, réglages de départ) :

| | Régression logistique | Random Forest | **XGBoost** |
| --- | ---: | ---: | ---: |
| PR-AUC, validation croisée | 0,522 | 0,542 | **0,555** |
| PR-AUC, validation | 0,553 | 0,579 | **0,582** |
| PR-AUC, test | 0,546 | **0,601** | 0,596 |
| Aire Recall par panne, validation | 0,697 | **0,698** | 0,697 |
| Aire Recall par panne, test | 0,698 | 0,710 | **0,722** |

**Critère métier au seuil 0,322** (au moins 12 h d'avance) :

| | Validation | Test | Calendrier au même budget (test) |
| --- | ---: | ---: | ---: |
| Recall par panne | 73,5 % (114 / 155) | **79,7 % (122 / 153)** | ≈ 57,5 % |
| Pannes ratées | 41 | **31** | ≈ 65 |
| Inspections par machine et par semaine | 3,8 | 4,0 | 4,0 |
| Avance de la première inspection | — | médiane 23 h (de 12 à 35 h) | — |

Les pannes évaluables sont celles dont les 36 h précédentes sont entièrement dans la période.

**Par heure, au seuil 0,322** :

| | Validation | Test |
| --- | ---: | ---: |
| Precision / Recall / F2 | 29,5 % / 65,5 % / 0,526 | 29,5 % / 69,8 % / 0,548 |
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

**Coût** : un entraînement émet de l'ordre de 0,001 à 0,002 gCO₂eq en quelques secondes (CodeCarbon, puissance
estimée) ; une étude Optuna de 40 essais, 30 à 250 fois plus, sans gain en validation.

## 5. Pourquoi ce modèle

1. **Le meilleur classement des heures, régulier** : première PR-AUC en validation croisée et en validation,
   deuxième de peu au test (0,596 contre 0,601).
2. **Premier sur le critère métier au test** (aire 0,722), à égalité avec les deux autres en validation.
3. **Il capte le signal principal** : le risque dépend surtout de l'historique des incidents, avec des effets de
   seuil (un 2e incident en 24 h change tout) qu'un modèle linéaire ne voit pas.
4. **Sobre et rapide** : quelques secondes d'entraînement, le moins émetteur des modèles à arbres.
5. **Explicable** : SHAP exact pour les arbres, une explication par alerte (section 6).

## 6. Interprétation

**Ce qui pèse** (SHAP, 5 000 heures de validation, part de l'effet moyen) :

| Famille | Part | Lecture |
| --- | ---: | --- |
| Incidents passés | 48 % | 2 incidents ou plus dans les 24 h font fortement monter le risque ; après un incident grave (gravité 4-5), il redescend (réparation probable) |
| Température | 20 % | Une moyenne sur 24 h plus haute augmente le risque, modérément |
| Rotation, pression, tension, maintenance | 6 à 9 % chacune | Signaux faibles, diffus sur de nombreuses features |
| Production | 2 % | Négligeable |

Les deux premières features, `incident_max_severity_prev_24h` et `incident_count_prev_24h`, font 38 % de l'impact ;
il faut 12 features sur 88 pour en atteindre 80 %. Aucune n'explique tout, toutes décrivent le passé : pas de fuite
détectée.

**Fiabilité des alertes selon leur type** (la famille qui pousse le plus l'alerte) :

| Type | Part des alertes (test) | Suivies d'une panne : validation / test |
| --- | ---: | ---: |
| **Rechute** (incidents récents) | 30 % | **55 % / 62 %** |
| Capteur (température, pression, tension, rotation) | 62 % | 18 % / 17 % |
| Contexte (maintenance, production) | 8 % | 4 % / 8 % |

Les alertes rechute seules anticipent 49 % des pannes (validation) pour environ une inspection par machine et par
semaine. Chaque alerte est livrée avec son type, sa fiabilité de validation et ses features décisives
(`reports/maintenance/24h/alert_reasons.csv`, `scripts/run_maintenance_predict.py`).

## 7. Considérations éthiques

- **Aucune donnée personnelle** en entrée.
- **Excès de confiance** : 20 % des pannes du test ne sont pas anticipées de 12 h, et deux alertes sur trois sont peu
  fiables. Le modèle complète les procédures de maintenance et de sécurité, il ne les remplace pas.
- **Cible = incident déclaré** : si certaines équipes déclarent moins, le modèle apprend leurs habitudes autant que
  l'état des machines, d'autant qu'il s'appuie surtout sur l'historique des incidents.

## 8. Limites et recommandations

- **Avance** : la cible porte sur les 24 h qui suivent, pas sur la fenêtre de 12 à 36 h du besoin ; le Recall par
  panne à 12 h d'avance n'est pas ce que le modèle optimise.
- **Choix appuyé en partie sur le test** : en validation, l'aire ne départage pas les trois modèles. L'avance de
  XGBoost est à confirmer sur une nouvelle période.
- **Seuil** : le seuil F2 laisse 20 à 27 % des pannes sans inspection à 12 h ; viser 95 % demanderait environ 6,4
  inspections par machine et par semaine. À fixer avec l'atelier, à partir du tableau de compromis.
- **Alertes capteur peu fiables** (17-18 %, pour 17 % de positifs) : le modèle apprend surtout les rechutes. Piste
  v2 : features capteurs (tendances, interactions).
- **`temp_zscore_machine` et `pressure_zscore_machine`** : calcul non documenté dans le gold. S'ils utilisent toute
  la période de la machine, ils voient le futur ; à vérifier avant toute réutilisation.
- **Règle d'inspection** (24 h sans nouvelle inspection après une alerte) : hypothèse à valider avec l'atelier.
- **Dérive** : réentraîner et réévaluer à chaque nouvelle extraction ; surveiller le nombre d'inspections, le
  Recall par panne et la part de chaque type d'alerte.
- **Scores non calibrés** : les calibrer avant de les présenter comme des probabilités.
