# Model card — Régression logistique, panne entre 12 h et 36 h (ancien modèle retenu)

> **Remplacé le 14/12/2026** par [XGBoost, panne dans les 24 h](xgboost_24h.md) : voir la
> [synthèse](../synthese_modele_metrique.md). Cette fiche décrit la décision du 08/12.

Fiche du modèle retenu dans `machine-learning.ipynb` (sections 7 et 8), selon le cadre *Model Cards for Model
Reporting* (Mitchell et al., 2019). Données : [`datasheet.md`](../datasheet.md). Modèle comparé :
[XGBoost](xgboost_12-36h.md). Synthèse : [`synthese_modele_metrique.md`](../synthese_modele_metrique.md).

## Décisions en bref

Le modèle est le résultat de cinq décisions prises dans cet ordre. La métrique est fixée d'abord : c'est elle qui
départage ensuite la cible, l'algorithme et les features.

| Décision | Question | Options comparées | Critère | Résultat | Choix |
| --- | --- | --- | --- | --- | --- |
| 1. Métrique | Comment juger un modèle ? | Accuracy, Recall ou F2 par heure, PR-AUC, Recall par panne | Les FN (cas ratés) coûtent cher ; 12 h d'avance ; coût des alertes | Seul le Recall par panne compte des **pannes** et l'**avance** ; les autres comptent des heures | **Recall par panne selon les inspections par semaine** (comparaison : aire sous cette courbe ; baseline : calendrier) |
| 2. Cible | Que prédire ? | panne dans 1-24 h, panne dans 12-36 h | Aire, validation | 1-24 h moins bonne : −0,021 [−0,038 ; −0,004] | **12-36 h** |
| 3. Algorithme | Linéaire ou arbres ? | régression logistique, XGBoost | Aire, validation, puis simplicité | Pas d'écart démontré | **Régression logistique** : à performance égale, plus stable et lisible |
| 4. Features | Faut-il les 17 features ajoutées ? | gold (88), enrichies (105) | Aire, validation, puis simplicité | Pas d'écart démontré : −0,006 [−0,015 ; +0,004] sans elles | **Gold** : à performance égale, moins de calculs à maintenir |
| 5. Seuil | À partir de quel score inspecter ? | seuils de 0 à 1 | Recall par panne de 95 % en validation, au moindre coût | 95,5 % en validation pour 6,0 inspections par semaine | **0,357** |

Règle de choix des décisions 2 à 4, fixée avant de lire les résultats : parmi les variantes qui ne sont pas
significativement moins bonnes que la meilleure, la plus simple. Les intervalles sont à 95 %, par bootstrap sur
les pannes de la validation (section 8.2 du notebook) : un écart dont l'intervalle contient 0 n'est pas démontré.

## 1. Détails du modèle

| | |
| --- | --- |
| Tâche | Classification binaire : une panne surviendra-t-elle entre 12 h et 35 h après la mise à disposition de la mesure ? |
| Algorithme | Régression logistique (scikit-learn, pénalité L2, `C = 1`), `class_weight="balanced"`, `max_iter=3000` |
| Pipeline | Imputation par la médiane → standardisation (`StandardScaler`) → régression logistique, ajustés sur le train |
| Entrées | Les 88 features du gold (capteurs, fenêtres glissantes, tendances, production, incidents, maintenance) |
| Sortie | Score entre 0 et 1, utilisé pour classer les heures. Il n'est pas calibré : ce n'est pas une probabilité réelle |
| Règle de décision | Alerte si score ≥ **0,357**. Une alerte déclenche une inspection ; la machine ne redéclenche pas d'inspection pendant 24 h |
| Version | `machine-learning.ipynb`, 2026-12-08 |
| Licence | Code du dépôt ; données sous licence MIT, usage pédagogique uniquement |

## 2. Usage prévu

- **Usage** : aider à planifier des inspections préventives, en signalant les machines à inspecter dans les
  prochaines heures, avec au moins 12 h d'avance sur la panne.
- **Utilisateurs visés** : responsables maintenance, dans le cadre de la formation.
- **Hors périmètre** :
  - production : le jeu de données l'interdit ;
  - décision automatique d'arrêt ou de sécurité ;
  - remplacer les procédures de sécurité existantes ;
  - évaluer des opérateurs ;
  - autres machines ou sites sans nouvelle évaluation.

## 3. Métriques et pourquoi

Le choix suit trois étapes :

1. **Cible binaire** (panne ou pas).
2. **Classes déséquilibrées** : 16,8 % de positifs. L'Accuracy et la ROC-AUC deviennent trompeuses : un modèle qui
   prédit toujours « pas de panne » obtient 82,8 % d'Accuracy.
3. **Positif rare : que veut-on faire ?** Ne pas rater de panne. Un **FN** (cas raté : arrêt non planifié) coûte
   plus cher qu'un **FP** (fausse alerte : une inspection pour rien). La métrique adaptée est alors le **Recall**.

Deux adaptations au problème :

- **Recall par panne, et non par heure.** Une panne rend positives jusqu'à 24 lignes : le Recall par heure compte
  plusieurs fois la même panne et ne vérifie pas l'avance. Le **Recall par panne** est la part des pannes
  anticipées d'au moins 12 h :
  - **TP** : une inspection a été déclenchée entre 35 h et 12 h avant la panne ;
  - **FN**, cas raté : aucune inspection dans cette fenêtre.
- **Recall toujours lu avec le volume d'alertes.** Le Recall ignore les fausses alertes : il atteint 100 % en
  alertant tout. Il est donc toujours donné avec le nombre d'inspections par machine et par semaine, qui mesure le
  coût des alertes, FP compris.

D'où les métriques utilisées :

| Usage | Métrique utilisée | Hasard ou baseline |
| --- | --- | --- |
| Comparer des modèles | **Aire sous la courbe Recall par panne en fonction des inspections par semaine**, de 0 à 7 (on fait varier le seuil) | 0,5 : baseline calendrier |
| Choisir le seuil | Le plus haut seuil qui atteint un **Recall par panne de 95 %** en validation : le moins d'inspections pour ce Recall | — |
| Voir les conséquences | **Recall par panne**, **FN (cas ratés)**, inspections par semaine | calendrier au même budget |
| Pour information | PR-AUC, ROC-AUC (par heure) | taux de positifs (0,168) ; 0,5 |

- **La baseline est un calendrier** : toujours comparer à une baseline. Inspecter toutes les D heures donne un
  Recall par panne de `x / 7` pour x inspections par semaine.
- **Le seuil ne vient pas d'un Fβ.** Le F2 par heure pousse à alerter juste avant la panne, sans garantir 12 h
  d'avance. Les coûts en euros d'un FN et d'un FP ne sont pas connus, donc pas de seuil « qui minimise le coût ».
  On fixe à la place le Recall par panne visé.
- **La PR-AUC reste la métrique usuelle pour comparer des modèles sur une classe rare.** Elle compte des heures,
  pas des pannes ; elle a servi aux sections 4 et 5 du notebook, pas à la décision finale.

## 4. Données

- **Entraînement** : partie `train` du gold (93 990 heures, 726 pannes, juin 2025 à février 2026).
- **Réglages** (seuil, choix de la variante) : `validation` (20 145 heures, 159 pannes, février à avril 2026).
- **Évaluation finale** : `test` (19 785 heures, 153 pannes évaluables, avril à juin 2026), lu une seule fois.
- **Cible** : reconstruite sans la fuite du label fourni ([ADR-005](../adr/005-fenetre-cible-apres-heure-mesuree.md)).
  Taux de positifs : 16,8 %.

## 5. Résultats

**Test** (seuil 0,357, fixé sur la validation pour un Recall par panne de 95 %) :

| | Modèle | Baseline calendrier, même budget |
| --- | ---: | ---: |
| Recall par panne (TP / pannes) | **93,5 % (143 / 153)** | ≈ 84,9 % (130 / 153) |
| FN (cas ratés) | **10** | ≈ 23 |
| Inspections par machine et par semaine | 5,9 | 5,9 |
| Avance de la première inspection | médiane 23 h (de 12 à 35 h) | — |

**Compromis Recall par panne / inspections** (validation), à choisir avec l'atelier :

| Recall par panne visé | Inspections par machine et par semaine | Seuil |
| --- | ---: | ---: |
| 80 % | 4,2 | 0,418 |
| 90 % | 5,1 | 0,386 |
| **95 % (retenu)** | **6,0** | **0,357** |
| 100 % | 7,0 (alerte permanente, comme le calendrier) | — |

**Comparaison des variantes** (aire sous la courbe Recall par panne / inspections en validation, intervalle à 95 %
par bootstrap apparié sur les 155 pannes, 1 000 tirages) :

| Variante | Aire [IC 95 %] | Écart avec la meilleure aire [IC 95 %] | Moins bonne ? |
| --- | ---: | --- | --- |
| Régression logistique 12-36 h, features enrichies | 0,719 [0,672 ; 0,763] | — | — |
| XGBoost 12-36 h, features gold | 0,715 [0,664 ; 0,762] | −0,004 [−0,037 ; +0,025] | non |
| **Régression logistique 12-36 h, features gold (retenue)** | **0,713 [0,667 ; 0,756]** | −0,006 [−0,015 ; +0,004] | non |
| XGBoost 12-36 h, features enrichies | 0,707 [0,655 ; 0,755] | −0,012 [−0,039 ; +0,014] | non |
| Régression logistique 1-24 h | 0,697 [0,652 ; 0,743] | −0,021 [−0,038 ; −0,004] | **oui** |
| XGBoost 1-24 h | 0,697 [0,647 ; 0,746] | −0,022 [−0,048 ; +0,001] | non |
| Baseline calendrier | 0,500 | — | — |

Pour information, sur le test : PR-AUC 0,451 (hasard : taux de positifs, 0,168) et ROC-AUC 0,685 (hasard : 0,5).

## 6. Pourquoi ce modèle : performance, interprétabilité, besoin

1. **Performance** : il remplit le besoin, avec un Recall par panne de 93,5 % sur le test, soit 10 FN contre
   environ 23 pour la baseline calendrier au même coût. Aucune variante plus complexe ne fait mieux de façon
   démontrée.
2. **Interprétabilité** : un coefficient signé par feature permet d'expliquer une alerte à l'atelier. XGBoost
   demanderait SHAP.
3. **Robustesse** : XGBoost s'arrête dès 3 arbres sur cette cible et donne des scores trop grossiers pour régler
   le seuil ; la régression logistique n'a pas ce problème.
4. **Coût de maintenance** : pas de feature supplémentaire à calculer en production. Les features enrichies ont la
   plus grande aire (+0,006), mais cet écart n'est pas démontré.

Une performance légèrement supérieure, ou supérieure sur une métrique qui ne mesure pas le besoin (PR-AUC par
heure), ne justifie ni un modèle moins lisible ni des features en plus.

## 7. Interprétation

Plus forts coefficients (features standardisées, section 8.5 du notebook) :

| Feature | Coefficient |
| --- | ---: |
| `temp_zscore_machine` | −0,691 |
| `voltage_max_24h` | −0,615 |
| `voltage_mean_12h` | +0,579 |
| `temp_mean_12h` | +0,543 |
| `incident_count_prev_24h` | +0,351 |
| `temp_mean_1h`, `temp_max_1h` | +0,337 |
| `temp_max_24h` | +0,299 |

Une température et une tension moyennes élevées et des incidents récents augmentent le score. Des features
corrélées se partagent l'effet et peuvent avoir des signes opposés (`voltage_mean_12h` et `voltage_max_24h`,
`temp_mean_12h` et `temp_zscore_machine`) : un coefficient seul n'est pas une cause.

## 8. Considérations éthiques

- **Aucune donnée personnelle** en entrée.
- **Excès de confiance** : 6,5 % des pannes restent des FN (cas ratés). Le modèle complète les procédures de
  maintenance et de sécurité, il ne les remplace pas.
- **Cible = incident déclaré** : si certaines équipes déclarent moins, le modèle apprend leurs habitudes autant
  que l'état des machines.

## 9. Limites et recommandations

- **Le signal est modéré.** Entre 23 h et 12 h avant une panne, la ROC-AUC est d'environ 0,75 et ne progresse
  pas : le modèle repère des périodes ou des machines à risque plus qu'une dégradation.
- **`temp_zscore_machine`**, plus fort coefficient, a un mode de calcul non documenté dans le gold. S'il utilise
  toute la période de la machine, il voit le futur. À vérifier avant toute réutilisation.
- **La règle d'inspection est une hypothèse** (24 h sans nouvelle inspection après une alerte). Elle est à valider
  avec l'atelier ; les chiffres d'inspections en dépendent.
- **Une seule période de validation.** À compléter par une validation croisée temporelle.
- **Pas d'analyse par machine ni par type d'incident** : elle reste à faire, en commençant par les 10 FN (cas
  ratés).
- **Dérive** : réentraîner et réévaluer à chaque nouvelle extraction ; surveiller le nombre d'inspections et le
  Recall par panne.
- **Scores non calibrés** : calibrer avant de les présenter comme des probabilités.
