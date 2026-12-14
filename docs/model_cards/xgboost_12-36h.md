# Model card — XGBoost, panne entre 12 h et 36 h (challenger non retenu)

Fiche du modèle XGBoost comparé au modèle retenu dans `machine-learning.ipynb` (sections 5, 7 et 8), selon le
cadre *Model Cards for Model Reporting* (Mitchell et al., 2019). Données : [`datasheet.md`](../datasheet.md).
Modèle retenu le 08/12 : [régression logistique](logistic_regression_12-36h.md).

> **Modèle retenu depuis le 14/12/2026** : [XGBoost, panne dans les 24 h](xgboost_24h.md). Cette fiche décrit
> XGBoost sur la cible 12-36 h, qui reste non retenu.

## 1. Détails du modèle

| | |
| --- | --- |
| Tâche | Classification binaire : une panne surviendra-t-elle entre 12 h et 35 h après la mise à disposition de la mesure ? |
| Algorithme | Gradient boosting d'arbres (XGBoost 3.4) |
| Réglages | `learning_rate=0.03`, `max_depth=6`, `min_child_weight=100`, `subsample=0.8`, `colsample_bytree=0.8`, `scale_pos_weight` = négatifs / positifs du train (≈ 5) |
| Arrêt précoce | Jusqu'à 2 000 arbres ; arrêt quand la PR-AUC de validation ne progresse plus depuis 100 arbres |
| Arbres retenus | **3** avec les features gold, 16 avec les features enrichies |
| Entrées | 88 features du gold, brutes, `NaN` compris (gérés nativement) ; variante à 105 features |
| Sortie | Score entre 0 et 1, non calibré |
| Version | `machine-learning.ipynb`, commit `dd166f7` (2026-12-08) |

## 2. Usage prévu

Le même que celui du modèle retenu : comparer, sur les mêmes données et avec le même protocole, un modèle non
linéaire à la régression logistique. **Non retenu** : ne pas l'utiliser pour planifier des inspections.

## 3. Pourquoi ce challenger

XGBoost est la référence sur les données tabulaires. Il capte les effets de seuil et les interactions
(température haute *et* pression instable), il exploite les valeurs manquantes porteuses de sens
(`incident_max_severity_*` vides à 83-99 %) et il n'a pas besoin de standardisation. C'était le candidat le plus
crédible pour battre un modèle linéaire.

## 4. Métriques

Les mêmes que pour le modèle retenu : **Recall par panne** (part des pannes anticipées d'au moins 12 h) en
fonction des inspections par machine et par semaine, aire sous cette courbe pour comparer (baseline calendrier :
0,5), seuil fixé sur la validation pour un Recall par panne visé. Voir la [section 3 de la fiche du modèle retenu](logistic_regression_12-36h.md#3-métriques-et-pourquoi).

## 5. Résultats

| | XGBoost 12-36 h, gold | XGBoost 12-36 h, enrichies | Régression logistique retenue (gold) |
| --- | ---: | ---: | ---: |
| Aire Recall par panne / inspections, validation [IC 95 %] | 0,715 [0,664 ; 0,762] | 0,707 [0,655 ; 0,755] | 0,713 [0,667 ; 0,756] |
| Écart avec la meilleure aire (régression logistique, features enrichies : 0,719) | −0,004 [−0,037 ; +0,025] | −0,012 [−0,039 ; +0,014] | −0,006 [−0,015 ; +0,004] |
| Test, Recall par panne visé 90 % : FN / inspections par semaine | 18 / 6,0 | 12 / 5,7 | 19 / 5,2 |
| Test, Recall par panne visé 95 % : FN / inspections par semaine | 0 / **7,0** (alerte permanente) | 6 / 6,3 | 10 / 5,9 |
| PR-AUC test (hasard : taux de positifs, 0,168) | 0,464 | 0,486 | 0,451 |
| ROC-AUC test (hasard : 0,5) | 0,680 | 0,685 | 0,685 |

Aires et intervalles : section 8.2 du notebook (bootstrap apparié sur les 155 pannes de la validation, 1 000
tirages). Résultats de test par variante : calcul complémentaire avec le code du notebook, chaque variante avec
son propre seuil fixé sur la validation.

Sur la cible 1-24 h (section 5 du notebook), XGBoost classe un peu mieux les heures (PR-AUC test 0,596 contre
0,546). Cet avantage par heure ne se traduit pas en meilleur Recall par panne.

## 6. Pourquoi il n'est pas retenu

1. **Aucun gain démontré** : son aire (0,715) et celle de la régression logistique retenue (0,713) sont à égalité ;
   aucune des deux n'est significativement moins bonne que la meilleure. À performance égale, la règle de choix
   retient la plus simple.
2. **Modèle instable sur cette cible** : l'arrêt précoce s'arrête dès le 3e arbre avec les features gold. Le score
   ne prend alors qu'une poignée de valeurs, et le seuil saute d'un palier à l'autre. Pour un Recall par panne
   de 95 %, il faut alerter en permanence (7 inspections par semaine), sans rien apporter par rapport à la
   baseline calendrier.
3. **Sélection optimiste** : l'arrêt précoce et le choix du seuil utilisent la même validation, ce qui favorise
   XGBoost dans la comparaison. Malgré cet avantage, il ne fait pas mieux.
4. **Moins lisible** : pas de coefficients. Ses importances par gain disent quelles features comptent, pas dans
   quel sens. Expliquer une alerte demanderait SHAP.

## 7. Interprétation

Features au plus fort gain (variante gold) : `incident_max_severity_prev_24h`, `incident_count_prev_24h`,
`temp_mean_24h`, `pressure_std_12h`, `hours_since_last_incident`, `temp_max_24h`. Avec 3 arbres, le modèle se
résume presque à « y a-t-il eu un incident grave récemment ? » : il apprend les séries d'incidents, pas une
dégradation des capteurs.

## 8. Considérations éthiques

Les mêmes que pour le modèle retenu : pas de donnée personnelle, une cible fondée sur des déclarations
d'opérateurs, et un risque d'excès de confiance.

## 9. Quand le reconsidérer

- **Après une optimisation des hyperparamètres** (module B7) : pas d'apprentissage plus petit, arbres moins
  profonds, plus de régularisation, et un critère d'arrêt aligné sur l'aire Recall par panne / inspections plutôt
  que sur la PR-AUC par heure.
- **Avec une validation croisée temporelle**, pour choisir le nombre d'arbres sur plusieurs périodes plutôt que
  sur une seule.
- **Si de nouvelles features apportent un vrai signal de dégradation** : c'est là que les interactions captées par
  les arbres peuvent faire la différence.
