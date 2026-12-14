# Synthèse : choix de la métrique et du modèle

**Modèle retenu : XGBoost, cible « panne dans les 24 h », 88 features du gold, réglages de départ, seuil 0,322.**
Chaque heure, pour chaque machine, il donne un score de risque de panne dans les 24 h qui suivent. Sur la période
de test, il anticipe **80 % des pannes avec au moins 12 h d'avance**, pour 4 inspections par machine et par
semaine, quand un calendrier d'inspections au même budget en anticiperait 57 %.

Détails : [model card](model_cards/xgboost_24h.md), [datasheet](datasheet.md), notebooks `machine-learning.ipynb`
(B5) et `02_optimisation_explicabilite.ipynb` (B7). Pour tout rejouer : `uv run python
scripts/run_maintenance_pipeline.py`.

## 1. Le besoin

- **Ne pas rater de panne** : une panne ratée (FN) coûte un arrêt non planifié, bien plus qu'une fausse alerte
  (FP), qui coûte une inspection pour rien.
- **Au moins 12 h d'avance**, pour planifier l'intervention.
- **Un budget d'inspections limité** : alerter en permanence n'est pas une solution.
- **Des alertes explicables** : l'atelier doit comprendre pourquoi une machine est signalée.

## 2. Les métriques

Le jeu compte 16,8 % d'heures « une panne suit dans les 24 h » : les positifs sont rares, et les métriques qui
comptent les heures se trompent facilement de question.

| Métrique | Ce qu'elle mesure | Repère | Rôle ici |
| --- | --- | --- | --- |
| Accuracy | Part des heures bien classées | « Jamais de panne » obtient 82,8 % sans détecter une panne | Écartée |
| Precision | Part des alertes suivies d'une panne dans les 24 h | Alerter au hasard : 17 % | Lue avec le Recall |
| Recall | Part des heures « avant panne » signalées | Tout signaler : 100 % | Lu avec la Precision |
| F2 | Compromis entre Precision et Recall, le Recall comptant double (une panne ratée coûte plus qu'une fausse alerte) | — | **Fixe le seuil** d'alerte, sur la validation |
| ROC-AUC | Chance qu'une heure « avant panne » ait un score plus haut qu'une heure normale | Hasard : 0,5 | Complément, flatteuse quand les positifs sont rares |
| PR-AUC | Precision moyenne sur tous les seuils : la qualité du classement des heures, sans choisir de seuil | Hasard : 0,17 | **Compare les modèles** ; optimisée par Optuna |
| **Recall par panne** | Part des **pannes** précédées d'une inspection entre 36 h et 13 h avant elles (au moins 12 h d'avance) | Calendrier de x inspections par semaine : x / 7 | **Critère métier** |
| Aire Recall par panne | Moyenne du Recall par panne pour un budget de 0 à 7 inspections par machine et par semaine | Calendrier : 0,5 ; parfait : 1 | Compare les modèles sur le critère métier |

**Pourquoi le Recall par panne.** Les métriques par heure comptent une panne jusqu'à 24 fois (une ligne par heure
qui la précède) et ne vérifient pas l'avance. Le Recall par panne compte des pannes, exige 12 h d'avance, et se
lit toujours avec son coût, le nombre d'inspections, face à un calendrier au même budget. Hypothèse à valider avec
l'atelier : une machine inspectée ne redéclenche pas d'inspection pendant 24 h.

**Pourquoi garder la PR-AUC.** Elle ne dépend pas du seuil ni de la règle d'inspection, et elle départage mieux
les modèles : sur la validation, l'aire Recall par panne place les trois à égalité.

## 3. La cible

- **Label fourni écarté** : il compte la panne déjà en cours, c'est une fuite
  ([ADR-005](adr/005-fenetre-cible-apres-heure-mesuree.md)).
- **Panne entre t+1 h et t+24 h** retenue. La fenêtre 12-36 h colle mieux au besoin d'avance et faisait un peu
  mieux sur l'aire en validation (0,713 contre 0,697), mais l'écart n'est pas démontré (bootstrap, [model card de
  la régression logistique 12-36 h](model_cards/logistic_regression_12-36h.md#5-résultats)). Sur cette cible, XGBoost
  s'arrêtait dès le 3e arbre ([model card](model_cards/xgboost_12-36h.md)).

## 4. Les algorithmes

| Algorithme | Principe | Atout | Limite ici |
| --- | --- | --- | --- |
| Régression logistique | Somme pondérée des features (imputées, standardisées) transformée en probabilité | Lisible (un coefficient par feature), très sobre | Effets linéaires : ne voit pas qu'un 2e incident change tout |
| Random Forest | 300 arbres appris sur des tirages du train ; le score est leur moyenne | Robuste, peu de réglages | Plus lourde ; classe un peu moins bien les heures en validation |
| **XGBoost** | Arbres ajoutés un par un, chacun corrige les erreurs des précédents (gradient boosting) ; arrêt quand la validation ne progresse plus (155 arbres) | Effets de seuil, valeurs manquantes gérées, rapide | Plus de réglages ; l'arrêt précoce limite le sur-apprentissage |

Le déséquilibre est compensé par une pondération des pannes : `class_weight="balanced"` (régression logistique,
Random Forest), `scale_pos_weight` = négatifs / positifs du train ≈ 5 (XGBoost).

| Réglages de départ, cible 24 h | Régression logistique | Random Forest | **XGBoost** |
| --- | ---: | ---: | ---: |
| PR-AUC, validation croisée (3 plis du train) | 0,522 | 0,542 | **0,555** |
| PR-AUC, validation | 0,553 | 0,579 | **0,582** |
| PR-AUC, test | 0,546 | **0,601** | 0,596 |
| Aire Recall par panne, validation | 0,697 | **0,698** | 0,697 |
| Aire Recall par panne, test | 0,698 | 0,710 | **0,722** |

**XGBoost** classe le mieux les heures en validation croisée et en validation, et passe devant sur le critère
métier au test. En validation, les trois modèles sont à égalité sur l'aire : le choix repose sur la PR-AUC, fixée
avant la comparaison, et sur la richesse des explications. La régression logistique reste l'alternative si des
coefficients lisibles priment.

## 5. Hyperparamètres et coût carbone

Optuna (TPE, graine 42, élagage des essais sans avenir) cherche le réglage qui maximise la PR-AUC moyenne des 3
plis temporels du train ; la validation, jamais vue pendant la recherche, tranche.

| XGBoost | Essais | PR-AUC CV | PR-AUC validation | CO₂ (gCO₂eq) |
| --- | ---: | ---: | ---: | ---: |
| **Réglages de départ** | — | 0,555 | **0,582** | ≈ 0,001 – 0,002 |
| Étude frugale : espace resserré, élagage agressif | 15 | 0,560 | 0,577 | ≈ 0,01 – 0,04 |
| Étude médiane : espace large, élagage médian | 40 | 0,565 | 0,574 | ≈ 0,05 – 0,08 |
| Étude lourde : espace large, sans élagage | 40 | 0,565 | 0,574 | ≈ 0,09 – 0,35 |

- **Aucune étude ne bat les réglages de départ en validation** : le réglage optimisé colle aux plis du train et ne
  se transfère pas à la période suivante. On garde les réglages de départ ; la grid search et la random search
  (B7) arrivent au même constat.
- **L'élagage paie** : à résultat identique, il divise par 1,8 à 4 le CO₂ de l'étude. Le CO₂ est estimé par CodeCarbon
  à partir de la puissance théorique du processeur : les valeurs servent à comparer, et varient avec la charge de la
  machine.

## 6. Explicabilité

SHAP décompose chaque score en contributions des features (exactes pour les arbres) : on sait pourquoi une heure
est signalée.

- **Ce qui pèse** (échantillon de validation) : les **incidents passés** font 48 % de l'effet (nombre et gravité des
  incidents des dernières 24 h), la **température** 20 %, puis la rotation, la pression, la tension et la
  maintenance (6 à 9 % chacune). Le modèle détecte surtout les **rechutes** : à partir de 2 incidents en 24 h, le
  risque monte fortement.
- **Pas de fuite détectée** : aucune feature n'explique tout (la première pèse 24 %), et toutes décrivent le passé.
- **Une alerte, un type, une fiabilité** : chaque alerte est classée selon ce qui la déclenche.

| Type d'alerte | Déclenchée par | Part des alertes (validation) | Suivies d'une panne (validation / test) |
| --- | --- | ---: | ---: |
| **Rechute** | incidents récents | 34 % | **55 % / 62 %** |
| Capteur | température, pression, tension, rotation | 58 % | 18 % / 17 % |
| Contexte | maintenance, production | 7 % | 4 % / 8 % |

Les alertes rechute seules anticipent 49 % des pannes pour une inspection par machine et par semaine (calendrier
au même budget : 16 %). Les alertes capteur, fiables à 17-18 % (à peine plus que le hasard), restent utiles pour les
pannes sans incident préalable ; ce sont elles qui disent quel capteur inspecter.

## 7. Résultat sur le test

Seuil 0,322, fixé au F2 maximal sur la validation, appliqué une seule fois au test (153 pannes évaluables) :

| | Modèle | Calendrier, même budget |
| --- | ---: | ---: |
| Recall par panne (au moins 12 h d'avance) | **79,7 %** (122 / 153) | ≈ 57,5 % |
| Pannes ratées | **31** | ≈ 65 |
| Inspections par machine et par semaine | 4,0 | 4,0 |

À budget égal, le modèle divise par deux les pannes ratées. Viser 95 % demanderait environ 6,4 inspections par
machine et par semaine : le seuil est à choisir avec l'atelier ([tableau de
compromis](model_cards/xgboost_24h.md#4-résultats)).

## 8. Limites

- **Avance** : la cible porte sur les 24 h qui suivent, pas sur la fenêtre de 12 à 36 h du besoin.
- **Choix appuyé en partie sur le test** : en validation, l'aire ne départage pas les modèles ; l'avance de XGBoost
  au test est à confirmer sur une nouvelle période.
- **Signal capteurs faible** : deux alertes sur trois viennent des capteurs ou du contexte et sont peu fiables.
  Piste v2 : features capteurs (tendances, interactions température × pression).
- **Règle d'inspection** (pas de nouvelle inspection pendant 24 h) à valider avec l'atelier.
- **Jeu pédagogique**, à ne pas utiliser en production.

## Historique

Le 08/12, avant la validation croisée et la comparaison avec la Random Forest, le choix s'était porté sur une
régression logistique 12-36 h, avec un seuil visant 95 % de Recall par panne (93,5 % au test, pour 5,9 inspections
par machine et par semaine) : [model card](model_cards/logistic_regression_12-36h.md).
