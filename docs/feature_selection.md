# Sélection des variables

Comment choisir, parmi les variables explicatives du gold, celles que le modèle utilisera. Le but : garder assez de
variables pour capter le signal, et pas plus. Une variable redondante ou bruitée ralentit le modèle, le rend
instable et favorise le surapprentissage.

Variables candidates ([`gold.md`](gold.md)) : 37 après le retrait des redondances (étape 1, faite) : 5 mesures
standardisées, 4 indicateurs de valeur aberrante, 5 variables d'historique des incidents et 23 tendances des
capteurs. Les 4 cibles `target_failure_*` n'en font jamais partie.

## Règles

1. **Sélectionner sur train et validation, jamais sur test.** La sélection fait partie de l'apprentissage :
   choisir ses variables d'après le test rend le score final trop optimiste (fuite d'information, comme un scaler
   ajusté sur tout le jeu). Le test sert une seule fois, à la fin.
2. **Respecter le temps.** Toute validation croisée utilise `TimeSeriesSplit` (chaque pli apprend sur le passé et
   valide sur la période suivante), jamais `KFold` ni un tirage aléatoire.
3. **Mesurer avec une métrique adaptée aux classes rares.** Avec 4,5 % de 1 à 6 h, l'exactitude n'a pas de sens :
   utiliser la **PR-AUC** (aire sous la courbe précision-rappel) ou le **rappel à budget d'alertes fixé**
   (`ALERT_BUDGET_PER_MACHINE_WEEK` dans `.env.example` : 1 alerte par machine et par semaine).

## Les quatre questions à poser à chaque variable

Dans cet ordre ; une seule réponse négative suffit à écarter la variable.

| # | Question | Comment y répondre | Dans le gold |
| ---: | --- | --- | --- |
| 1 | L'aurai-je au moment de prédire ? | Une variable qui utilise le futur est éliminatoire | Garanti par le test anti-fuite |
| 2 | Annonce-t-elle la panne, ou la constate-t-elle ? | Mesurer combien d'heures avant l'incident elle s'allume : presque toujours dans l'heure qui précède, elle constate plus qu'elle n'annonce | Suspectes : valeurs aberrantes (incident dans les 6 h dans 68 % des cas), `incidents_24h` (incidents en série) |
| 3 | Apporte-t-elle quelque chose que les autres n'apportent pas ? | Redondance (corrélation > 0,9), puis apport **dans le modèle** : ablation par famille | Redondances retirées ; apport à mesurer |
| 4 | Reste-t-elle fiable dans le temps ? | Comparer son comportement sur train et sur validation | La température dérive d'un demi-écart-type (saison) |

La question 2 est la plus importante ici. Une variable qui constate une panne déjà en cours a un excellent score à
l'entraînement et ne sert à rien en production : l'alerte arrive trop tard pour intervenir.

La question 3 ne se tranche pas avec l'AUC d'une variable seule : `rotation_std_6h` est faible seule (0,58) mais peut
compter combinée à d'autres. C'est le score du modèle avec et sans elle qui décide.

## Premier avis sur les 37 variables

Avis a priori, d'après `gold.ipynb` ; seules les étapes 2 à 5 du plan permettent de décider.

| Famille | Avis a priori | À vérifier |
| --- | --- | --- |
| Historique des incidents (5) | Signal le plus fort (`incidents_24h` : AUC 0,68) | Que le modèle ne prédise pas seulement « un incident en suit un autre » |
| Tendances pression (6) et tension (5) | Bon signal, plausible métier (chute de pression, surtension) | Leur apport dans le modèle |
| Tendances température (6) | Signal correct | La dérive saisonnière |
| Valeurs aberrantes (4) | Signal très fort, mais suspect | Annoncent-elles la panne ou la constatent-elles (question 2) ? |
| Tendances rotation (6) | Signal faible (AUC de 0,50 à 0,58) | Candidates au retrait si l'ablation le confirme |
| Mesures de l'heure (5) | Base de tout | `pieces_produced_scaled` : une machine à l'arrêt produit 0, ce qui constate un arrêt plutôt qu'il ne l'annonce |

**Règle d'or** : on ne décide ni sur une intuition ni sur une corrélation, mais sur le **score de validation**
(PR-AUC, `TimeSeriesSplit`). Et on garde la plus petite liste qui fait aussi bien que la grande.

## Les trois familles de méthodes

Du moins coûteux au plus coûteux : on les enchaîne dans cet ordre.

### 1. Filtres : avant tout modèle

| Filtre | Principe | Application au gold |
| --- | --- | --- |
| Variables vides ou constantes | Trop de NULL, ou une variance quasi nulle | Aucune aujourd'hui |
| Redondance | Dans un groupe corrélé à plus de 0,9, n'en garder qu'une | Fait : 13 paires au-dessus de 0,9 ; `min` et `max` de chaque fenêtre et `voltage_mean_6h` retirés, de 54 à 37 variables |
| Pertinence univariée | AUC ou information mutuelle (`mutual_info_classif`, qui capte aussi le non linéaire) de chaque variable seule | En tête : `incidents_24h` (AUC 0,68), `hours_since_last_incident` (0,35, sens inverse), `incidents_7d` (0,63) |

Le filtre univarié sert à **repérer**, pas à éliminer : une variable faible seule peut être utile combinée à une
autre.

### 2. Méthodes embarquées : le modèle choisit en apprenant

- **Régression logistique avec pénalité L1** : elle met à zéro les coefficients des variables inutiles. Elle
  demande des variables sans NULL et peu corrélées.
- **Gradient boosting** (`HistGradientBoostingClassifier`, qui gère les NULL nativement) :
  - **importance par permutation** (`sklearn.inspection.permutation_importance`), calculée sur la validation : on
    mélange une colonne et on mesure la perte de score ;
  - **valeurs SHAP** : l'importance de chaque variable, et le sens de son effet.
  - Éviter l'importance par défaut (par impureté), biaisée en faveur des variables continues à nombreuses valeurs.

Piège : deux variables corrélées se masquent mutuellement. Si on permute `temperature_mean_6h` alors que
`temperature_c_scaled` (corrélée à 0,84) reste disponible, le modèle compense et les deux paraissent moins utiles
qu'elles ne le sont. D'où le filtre de redondance **avant** ces méthodes, et l'intérêt de permuter aussi par
famille.

### 3. Méthodes enveloppantes : essayer des combinaisons

- `SequentialFeatureSelector` (ajout ou retrait d'une variable à la fois) ou `RFECV`, avec
  `cv=TimeSeriesSplit(...)`. Les plus fiables, mais coûteuses : un entraînement par combinaison essayée.
- **Plus efficace ici : l'ablation par famille.** Entraîner avec toutes les familles, puis retirer une famille à la
  fois et mesurer la perte sur la validation :

| Famille | Colonnes |
| --- | --- |
| Mesures de l'heure | `<mesure>_scaled` (5) |
| Valeurs aberrantes | `<capteur>_outlier` (4) |
| Historique des incidents | `hours_since_last_incident`, `incidents_24h`, `incidents_7d`, `last_incident_severity`, `max_severity_7d` |
| Tendances de chaque capteur | `temperature_*`, `pressure_*`, `rotation_*` (6 chacun), `voltage_*` (5) |

Sept entraînements suffisent à savoir quelle famille compte vraiment.

## Décider

- **Stabilité** : une variable importante dans un seul pli de `TimeSeriesSplit` est suspecte. Garder celles qui le
  sont dans tous les plis.
- **Parcimonie** : si 20 variables font aussi bien que 37 à 0,01 près de PR-AUC, garder les 20. Le modèle sera plus
  robuste à la dérive et plus facile à expliquer.
- **Une variable trop belle est suspecte.** Les valeurs aberrantes (incident dans les 6 h dans 68 % des cas) et
  `incidents_24h` peuvent signaler une panne déjà en cours plutôt que l'annoncer. Vérifier leur importance sur les
  seules heures de fonctionnement normal avant de s'y fier.
- **Par horizon** : la sélection peut différer entre la cible à 6 h et celle à 24 h. Traiter au moins ces deux-là
  (les cibles à 12 et 18 h en sont très corrélées).

## Plan

| Étape | Action | Données | Résultat attendu |
| ---: | --- | --- | --- |
| 1 | Filtre de redondance : retirer `min` et `max` des fenêtres et `voltage_mean_6h` (**fait**, migration `0011`) | train | 37 variables |
| 2 | Modèle de référence `HistGradientBoostingClassifier`, cibles à 6 h et à 24 h | train → validation | Une PR-AUC de référence |
| 3 | Ablation par famille, `TimeSeriesSplit` dans le train | train, validation | Les familles utiles |
| 4 | Importance par permutation et SHAP | validation | Le classement des variables restantes |
| 5 | Sélection finale (stabilité, parcimonie, plausibilité métier) | train, validation | La liste retenue |
| 6 | Évaluation finale, une seule fois | test | Le score à annoncer |

Les lignes `gap` sont exclues à chaque étape. Ce plan demande d'ajouter `scikit-learn` (et `shap`) aux dépendances ;
le scaling du gold pourra alors s'appuyer sur `StandardScaler`, les paramètres restant consignés dans `gold._scaler`.
