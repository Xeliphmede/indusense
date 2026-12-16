---
datasets:
- dacodemaniak/indusense
language: fr
library_name: xgboost
license: other
license_name: usage-pedagogique
metrics:
- average_precision
- roc_auc
- precision
- recall
pipeline_tag: tabular-classification
tags:
- maintenance-predictive
- classification-binaire
- tabular
model-index:
- name: indusense-panne-24h
  results:
  - task:
      type: tabular-classification
      name: Panne dans les 24 h
    dataset:
      name: Gold InduSense
      type: dacodemaniak/indusense
      split: test
    metrics:
    - type: average_precision
      value: 0.596
      name: PR-AUC
    - type: roc_auc
      value: 0.76
      name: ROC-AUC
    - type: precision
      value: 0.295
      name: Precision par heure (seuil 0,322)
    - type: recall
      value: 0.698
      name: Recall par heure (seuil 0,322)
    - type: recall_per_failure
      value: 0.797
      name: Recall par panne, 12 h d'avance (seuil 0,322)
---

# Model Card for indusense-panne-24h (XGBoost)

Ce modèle signale, heure par heure, les machines qui risquent une panne **dans les 24 heures**, pour aider à planifier
les inspections. Il est **pédagogique** : son jeu de données interdit l'usage en production.

**En bref, sur les données de test (avril à juin 2026, 15 machines) :**

- Il repère **8 pannes sur 10** au moins 12 heures à l'avance (122 sur 153). Il en **manque 31**.
- Le prix à payer : environ **4 inspections par machine et par semaine**. Des inspections à dates fixes, au même rythme,
  n'anticiperaient que 6 pannes sur 10.
- **7 heures d'alerte sur 10 ne sont pas suivies d'une panne** dans les 24 heures.

**Quand s'y fier, quand se méfier :**

| Situation | Confiance | Que faire |
| --- | --- | --- |
| Alerte **rechute** : la machine a déjà eu des incidents récents | **Bonne** : 6 sur 10 suivies d'une panne | Inspecter en priorité |
| Alerte **capteur** : température, pression, tension ou rotation | **Faible** : 1 sur 6, pas mieux que le hasard | Recouper avec une autre information |
| Alerte **contexte** : maintenance, production | **Très faible** : moins de 1 sur 10 | Ne pas agir sur ce seul signal |
| Machine en alerte tous les jours (MACH-03, 08 et 13) | **Faible** : l'alerte ne dit pas *quand* intervenir | Suivre ces machines autrement |
| **Aucune alerte** | **Ce n'est pas une garantie** : 2 pannes sur 10 arrivent sans inspection à temps | Garder la maintenance habituelle |

## Model Details

### Model Description

Le modèle lit 88 informations sur une machine (mesures des capteurs, incidents passés, maintenance, production) et rend
un **score entre 0 et 1**. Si le score atteint **0,322**, il déclenche une alerte, accompagnée de ses raisons. Le score
sert à classer les situations : ce n'est **pas** une probabilité de panne.

- **Developed by:** Tanai Hopuetai, dans le cadre de la formation IA InduSense
- **Model type:** classification binaire sur données tabulaires, par arbres de décision successifs (*gradient boosting*, XGBoost 3.4)
- **Language(s) (NLP):** sans objet (données numériques) ; fiche en français
- **License:** usage pédagogique uniquement. Le dépôt ne déclare pas de licence ; le jeu de données est sous licence MIT, avec la mention « do not use in production »
- **Finetuned from model:** sans objet, entraîné depuis zéro

### Model Sources

- **Repository:** [github.com/Xeliphmede/indusense](https://github.com/Xeliphmede/indusense)

## Uses

### Direct Use

**Aider un responsable maintenance à choisir les machines à inspecter** dans les 24 heures, en commençant par les alertes
*rechute*. La personne décide ; le modèle suggère. Dans ce projet, cet usage reste un exercice sur des données de
formation.

### Downstream Use

Le modèle pourrait alimenter un outil plus large : tableau de bord, outil de gestion de maintenance, ordre de passage des
inspections. À trois conditions :

- une **personne valide** chaque intervention ;
- le **type d'alerte et sa fiabilité** sont affichés avec le score ;
- le modèle est **réentraîné et réévalué** sur les données du site, avec un seuil choisi avec l'atelier.

### Out-of-Scope Use

- **Aucune décision automatique** : ni arrêt, ni redémarrage, ni report de maintenance sans validation humaine.
- **Aucun usage de sécurité** : il ne remplace ni les procédures, ni les alarmes, ni les contrôles obligatoires.
- **Pas de production** : le jeu de données l'interdit.
- **Pas d'évaluation des opérateurs ou des équipes** : le modèle apprend des incidents *déclarés*, donc aussi des habitudes
  de déclaration.
- **Pas d'autre machine ni d'autre site** sans nouvelle évaluation : il n'a vu que 15 machines d'un seul site.
- **Pas de lecture du score comme une probabilité** : « 0,6 » ne veut pas dire « 60 % de risque ».

## Bias, Risks, and Limitations

**Risques**

- **Pannes manquées** : 31 sur 153 au test. Se reposer sur l'absence d'alerte serait dangereux.
- **Lassitude face aux alertes** : 42 % des heures du test sont en alerte, et 7 sur 10 ne sont pas suivies d'une panne dans
  les 24 heures. Une équipe peut finir par les ignorer.

**Biais**

- **La cible est un incident déclaré**, pas une panne constatée : une équipe qui déclare moins paraît plus fiable.
- **Le modèle apprend surtout les rechutes** : l'historique des incidents fait près de la moitié de sa décision. Une
  **première panne**, sans incident récent, est sans doute plus difficile à voir (non mesuré).
- **Il traite les machines inégalement** : trois sont en alerte presque en permanence, d'autres presque jamais (voir
  [Factors](#factors)).

**Limites techniques**

- **Signal des capteurs faible** : les alertes *capteur* (62 % du total) sont justes dans 16 % des cas, alors que 18 % de
  toutes les heures du test précèdent une panne.
- **Avance** : le modèle vise les 24 heures à venir, alors que le besoin demande 12 heures d'avance. Cette avance est mesurée,
  mais ce n'est pas elle qu'il optimise.
- **Choix appuyé en partie sur le test** : en validation, le critère métier ne départage pas les trois algorithmes. L'avance
  de XGBoost est à confirmer sur une nouvelle période.
- **Seuil instable** : le critère F2 donne presque la même note (0,51 à 0,53 en validation) à tous les seuils entre 0,20 et
  0,40. En ne changeant que la graine aléatoire (8 entraînements), le seuil choisi va de 0,26 à 0,38, et au test les pannes
  anticipées vont de **72 % à 92 %**, pour 3,0 à 5,4 inspections par machine et par semaine. La qualité du classement, elle,
  ne bouge presque pas (aire de 0,720 à 0,731). Le 79,7 % décrit donc **ce seuil**, pas une performance garantie.
- **Un an de données** : les variations d'une année à l'autre sont inconnues.

**Données personnelles** : aucune en entrée.

### Recommendations

1. **Garder la maintenance habituelle** et n'utiliser les alertes qu'en complément.
2. **Traiter d'abord les alertes *rechute*.** Seules, elles anticipent 49 % des pannes (validation) pour environ une
   inspection par machine et par semaine.
3. **Fixer le seuil avec l'atelier**, à partir du [tableau de compromis](#results) : combien d'inspections peut-on faire, et
   combien coûte une panne manquée ? Le nombre d'inspections possible est un critère plus concret que le F2. Le
   seuil est à recalculer à chaque réentraînement.
4. **Suivre à part MACH-03, MACH-08 et MACH-13**, pour lesquelles l'alerte n'apporte presque rien.
5. **Valider avec l'atelier la règle d'inspection** (pas de nouvelle inspection pendant 24 heures) : c'est une hypothèse.
6. **Réévaluer à chaque nouvelle extraction** : nombre d'inspections, pannes anticipées, part de chaque type d'alerte.
7. **Avant une version 2** : enrichir les variables capteurs, calibrer le score.

## How to Get Started with the Model

Le fichier du modèle n'est pas versionné. Dans le dépôt, après `uv sync`, il faut d'abord le construire (environ 40 secondes,
sans suivi MLflow) :

```bash
uv run python scripts/run_maintenance_pipeline.py --horizon 24 --no-mlflow
```

Puis écrire les alertes de la période de test, avec leurs raisons, dans un fichier CSV :

```bash
uv run python scripts/run_maintenance_predict.py --horizon 24
```

Ou depuis Python :

```python
from indusense import config
from indusense.maintenance.data import load_gold
from indusense.maintenance.predict import predict_alerts
from indusense.maintenance.train import load_local_model, model_path

model, metadata = load_local_model(model_path("xgboost", 24))  # modèle, seuil et liste des 88 variables
gold = load_gold(config.GOLD_URL)  # jeu de données public, téléchargé depuis Hugging Face
alerts = predict_alerts(model, metadata, gold[gold["split_set"] == "test"])
print(alerts.head())
```

Chaque ligne donne la machine, l'heure, le score, le type d'alerte, sa fiabilité et les mesures en cause.

## Training Details

### Training Data

Jeu [`dacodemaniak/indusense`](https://huggingface.co/datasets/dacodemaniak/indusense), fichier
`gold_dataset_20260622-080603.parquet`, décrit dans la [datasheet](../datasheet.md). Une ligne = une machine pendant une
heure.

| Partie | Période | Heures | Pannes | Rôle |
| --- | --- | ---: | ---: | --- |
| Entraînement | juin 2025 à février 2026 | 93 990 | 726 | apprendre |
| Validation | février à avril 2026 | 20 145 | 159 | arrêter l'apprentissage, choisir le seuil et les réglages |
| Test | avril à juin 2026 | 19 785 | 156 | évaluation finale |

Les périodes se suivent : le modèle est jugé sur un futur qu'il n'a pas vu. Il n'y a pas de marge entre elles, donc les
dernières 24 heures d'entraînement regardent déjà un peu dans la validation ; l'effet attendu est faible. Seules 16,6 % des
heures d'entraînement précèdent une panne.

### Training Procedure

#### Preprocessing

- **Cible reconstruite** : « au moins un incident entre 1 et 24 heures après l'heure mesurée ». Le label fourni incluait
  l'heure en cours, donc une partie de la réponse ([ADR-005](../adr/005-fenetre-cible-apres-heure-mesuree.md)).
- **88 variables brutes**, sans mise à l'échelle. Les valeurs manquantes sont gardées : XGBoost sait les traiter, et elles
  ont souvent un sens (« aucun incident récent »).

#### Training Hyperparameters

- **Training regime:** CPU, précision simple (fp32) ; `learning_rate=0.03`, `max_depth=6`, `min_child_weight=100`, `subsample=0.8`,
  `colsample_bytree=0.8`, `scale_pos_weight` ≈ 5 (compense la rareté des pannes), graine 42
- **Arrêt précoce :** 2 000 arbres au plus, arrêt après 100 arbres sans progrès en validation ; **155 arbres** utilisés
- **Optimisation :** trois études Optuna n'ont pas fait mieux en validation (−0,005 à −0,008 de PR-AUC). Les réglages de
  départ sont conservés.

#### Speeds, Sizes, Times

Entraînement en 2,6 secondes ; fichier de 871 ko (`models/maintenance_xgboost_24h.json`).

## Evaluation

### Testing Data, Factors & Metrics

#### Testing Data

La partie *test* du même jeu : 19 785 heures et 156 pannes, d'avril à juin 2026. Le critère métier porte sur **153 pannes**, celles dont les 36 heures précédentes sont entièrement dans la période.

#### Factors

**Par type d'alerte**, c'est-à-dire la famille d'informations qui pèse le plus dans l'alerte :

| Type | Part des alertes (test) | Suivies d'une panne : validation | Suivies d'une panne : test |
| --- | ---: | ---: | ---: |
| **Rechute** (incidents récents) | 30 % | 55 % | **62 %** |
| Capteur | 62 % | 18 % | 16 % |
| Contexte (maintenance, production) | 8 % | 4 % | 8 % |

**Par machine** (test). Trois machines sont inspectées presque chaque jour : leurs pannes sont « anticipées » presque par
construction, ce qui avantage le résultat global.

| Machines | Heures en alerte | Inspections par machine et par semaine | Pannes anticipées | Calendrier au même budget |
| --- | ---: | ---: | ---: | ---: |
| MACH-03, 08 et 13 | 93 % | 7,0 | 43 / 43 (100 %) | ≈ 99 % |
| Les 12 autres | 29 % | 3,3 | **79 / 110 (71,8 %)** | ≈ 47 % |
| *dont MACH-02 et 04* | 4 % | 0,9 | 0 / 3 | — |

Le modèle reste donc utile hors de ces trois machines, mais moins que le chiffre global ne le laisse penser. La validation
montre la même chose : 58 pannes sur 59 pour les trois machines, 56 sur 96 (58,3 %) pour les autres. Avec 1 à 22 pannes
par machine, le détail individuel reste fragile.

#### Metrics

- **Recall par panne** (critère principal) : part des pannes précédées d'une inspection **entre 36 et 13 heures avant**. C'est
  la seule mesure qui compte des pannes et vérifie l'avance. Elle se lit toujours avec le **nombre d'inspections**.
- **Aire Recall par panne** : sa moyenne pour 0 à 7 inspections par semaine (calendrier 0,5 ; parfait 1).
- **PR-AUC** : capacité à placer les heures à risque en tête, tous seuils confondus (hasard ≈ 0,18 au test).
- **Precision** : part des heures d'alerte suivies d'une panne. **Recall par heure** : part des heures à risque signalées.
- **F2** : combine les deux en donnant plus de poids au Recall ; il a servi à fixer le seuil.

**Seuil retenu : 0,322**, celui du meilleur F2 **sur la validation** ; ce choix est fragile (voir
[les limites](#bias-risks-and-limitations)). Définitions détaillées dans la
[synthèse](../synthese_modele_metrique.md#2-les-métriques).

### Results

**Critère métier, au seuil 0,322**

| | Validation | **Test** | Calendrier au même budget (test) |
| --- | ---: | ---: | ---: |
| Pannes anticipées d'au moins 12 h | 73,5 % (114 / 155) | **79,7 % (122 / 153)** | ≈ 57,5 % |
| Pannes manquées | 41 | **31** | ≈ 65 |
| Inspections par machine et par semaine | 3,8 | 4,0 | 4,0 |

Au test, la première inspection a lieu 23 heures avant la panne (médiane, de 12 à 35 heures).

**Par heure**

| | Validation | **Test** |
| --- | ---: | ---: |
| PR-AUC | 0,582 | **0,596** |
| ROC-AUC | 0,736 | **0,760** |
| Precision (seuil 0,322) | 29,5 % | **29,5 %** |
| Recall (seuil 0,322) | 65,5 % | **69,8 %** |
| F2 (seuil 0,322) | 0,526 | **0,548** |
| Alertes justes / fausses alertes | 2 274 / 5 438 | 2 425 / 5 805 |
| Heures à risque manquées / calmes bien classées | 1 198 / 11 235 | 1 051 / 10 504 |

**Comparaison des algorithmes** (mêmes données, réglages de départ)

| | Régression logistique | Random Forest | **XGBoost** |
| --- | ---: | ---: | ---: |
| PR-AUC, validation croisée | 0,522 | 0,542 | **0,555** |
| PR-AUC, validation | 0,553 | 0,579 | **0,582** |
| PR-AUC, test | 0,546 | **0,601** | 0,596 |
| Aire Recall par panne, validation | 0,697 | **0,698** | 0,697 |
| Aire Recall par panne, test | 0,698 | 0,710 | **0,722** |

**Compromis à choisir avec l'atelier** (validation) : baisser le seuil anticipe plus de pannes, mais demande plus
d'inspections.

| Pannes anticipées | Inspections par machine et par semaine | Seuil |
| ---: | ---: | ---: |
| 70 % | 3,2 | 0,353 |
| **73,5 % (retenu)** | **3,8** | **0,322** |
| 80 % | 4,5 | 0,298 |
| 90 % | 5,8 | 0,252 |
| 95 % | 6,4 | 0,228 |

#### Summary

À nombre d'inspections égal, le modèle manque **deux fois moins de pannes** qu'un calendrier fixe (31 contre environ 65).
Son apport vient surtout des **rechutes**. Les alertes capteur, majoritaires, n'apportent presque rien.

## Model Examination

L'influence de chaque information est mesurée avec SHAP, sur 5 000 heures de validation :

| Famille | Part de la décision | Lecture |
| --- | ---: | --- |
| Incidents passés | 48 % | deux incidents ou plus en 24 h font fortement monter le risque ; il redescend après un incident grave (réparation probable) |
| Température | 20 % | une moyenne sur 24 h plus haute augmente un peu le risque |
| Rotation, pression, tension, maintenance | 6 à 9 % chacune | signaux faibles et dispersés |
| Production | 2 % | négligeable |

Deux variables, la gravité maximale et le nombre d'incidents des 24 dernières heures, font 38 % de l'influence. SHAP
décrit **comment le modèle décide**, pas la cause réelle des pannes.

## Environmental Impact

Émissions mesurées avec [CodeCarbon](https://codecarbon.io), sur le mix électrique français.

- **Hardware Type:** processeur d'ordinateur portable (AMD Ryzen AI 9 HX 370, 24 cœurs logiques), sans carte graphique
- **Hours used:** 0,0007 heure (2,6 secondes) pour ce modèle
- **Cloud Provider:** aucun, calcul local
- **Compute Region:** France
- **Carbon Emitted:** **≈ 0,001 gCO₂eq** pour ce modèle (0,026 Wh)

| Étape (mesure du 14/12/2026) | Durée | Énergie | CO₂ |
| --- | ---: | ---: | ---: |
| **Entraînement du modèle retenu** | 2,6 s | 0,026 Wh | 0,0011 g |
| Chaîne complète : données, trois algorithmes, évaluation, explications | 27 s | 0,175 Wh | 0,0072 g |

Une étude Optuna de 40 essais émet 30 à 250 fois plus que l'entraînement, sans gain en validation. C'est une raison de plus
de garder les réglages de départ. **À lire comme un ordre de grandeur** : la puissance du processeur est estimée, et ni la
fabrication du matériel ni l'usage du modèle ne sont comptés.

## Technical Specifications

### Model Architecture and Objective

155 arbres de décision de profondeur 6 au plus, ajoutés un par un, chacun corrigeant les erreurs des précédents. Objectif : séparer les heures suivies d'une panne dans les 24 heures des autres.

### Compute Infrastructure

Un ordinateur portable suffit.

#### Hardware

Processeur seul ; aucune carte graphique.

#### Software

Entraîné sous Python 3.15 avec XGBoost 3.4. Rechargé sous Python 3.14.4 et XGBoost 3.4.1 le 16/12/2026 : métriques de validation et de test identiques.

## Glossary

- **Alerte** : une heure où le score atteint le seuil. Une alerte déclenche une inspection, puis la machine n'en redéclenche
  pas pendant 24 heures.
- **Calendrier** : des inspections à dates fixes, sans modèle. C'est le point de comparaison.
- **Fausse alerte** : une alerte non suivie d'une panne dans les 24 heures.
- **Panne** : ici, une heure avec au moins un incident déclaré.
- **Rechute** : une nouvelle panne peu après un incident.
- **Seuil** : le score à partir duquel on alerte.
- **Validation / test** : la première période sert à régler le modèle, la seconde à le juger.

## More Information

**Pourquoi ce modèle**

| Décision | Options comparées | Choix et raison |
| --- | --- | --- |
| Métrique | Accuracy, Precision, Recall, F2, ROC-AUC, PR-AUC, Recall par panne | **Recall par panne** : la seule qui compte des pannes et vérifie l'avance |
| Cible | panne dans 1-24 h ou 12-36 h | **1-24 h** ; 12-36 h un peu devant (aire 0,713 contre 0,697), écart non démontré |
| Algorithme | régression logistique, Random Forest, XGBoost | **XGBoost** : meilleure PR-AUC en validation, le plus sobre des deux modèles à arbres |
| Réglages | départ, trois études Optuna | **départ** : aucun gain en validation |
| Seuil | de 0 à 1 | **0,322** : meilleur F2 en validation |

- [Synthèse du choix du modèle et des métriques](../synthese_modele_metrique.md)
- [Datasheet du jeu de données](../datasheet.md)
- Modèles écartés : [régression logistique 12-36 h](logistic_regression_12-36h.md), [XGBoost 12-36 h](xgboost_12-36h.md)
- **Version** : registre MLflow local `indusense-panne-24h`, version 5, du 14/12/2026
- **Fiche** : version 2.1, du 16/12/2026, au format Hugging Face ; elle remplace celle du 14/12/2026. La 2.1 ajoute
  l'instabilité du seuil et lève le doute sur `temp_zscore_machine` et `pressure_zscore_machine` (pas de fuite, voir la
  [datasheet](../datasheet.md#6-limites-connues))

## Model Card Authors

Tanai Hopuetai

## Model Card Contact

Ouvrir une *issue* sur le dépôt : [github.com/Xeliphmede/indusense/issues](https://github.com/Xeliphmede/indusense/issues)
