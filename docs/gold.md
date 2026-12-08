# Couche gold

Le gold est le **jeu de données d'apprentissage** du modèle qui doit prédire une panne 6, 12, 18 ou 24 heures à
l'avance. Une ligne par heure et par machine (`silver.telemetry`), avec :

- un découpage chronologique train / validation / test ;
- les mesures standardisées et un indicateur de valeur aberrante par capteur ;
- 28 variables calculées sur le seul passé (historique des incidents, tendances des capteurs) ;
- une cible par horizon.

Il est construit par le pipeline, juste après le silver, sous le même `batch_id`.

## Règles

1. **Rien ne regarde le futur.** Les variables d'une ligne (machine, t) n'utilisent que des données d'instant
   <= t ; seules les cibles regardent après t. Un test le vérifie (voir « Test anti-fuite »).
2. **Tout ce qui est ajusté l'est sur le train** (scaler, bornes des valeurs aberrantes), puis appliqué tel quel au
   reste, comme il le sera en production.
3. **NULL plutôt que 0.** Une valeur que les données ne permettent pas de connaître est `NULL`, jamais 0 ni une
   valeur imputée : cible dont la fenêtre dépasse la fin des données, mesure absente, variable dont la fenêtre
   commence avant le début des données. Un 0 est toujours un fait observé (« aucun incident sur 24 h »).
4. **Traçabilité** : chaque ligne garde `_silver_id` (= `silver.telemetry._bronze_id`) et `_batch_id`, donc son
   fichier et son numéro de ligne d'origine.

## Table `gold.ml_classification_features`

| Colonnes | Type | Contenu |
| --- | --- | --- |
| `machine_id`, `timestamp` | TEXT, TIMESTAMPTZ | Machine et heure (clé naturelle, avec `_batch_id`) |
| `split` | TEXT | `train`, `gap`, `validation` ou `test` |
| `<mesure>_scaled` (5) | DOUBLE PRECISION | Température, pression, tension, rotation, pièces produites, standardisées (sans unité) |
| `<capteur>_outlier` (4) | INTEGER | 1 si la mesure est une valeur aberrante, 0 sinon |
| Historique des incidents (5) | DOUBLE PRECISION, INTEGER | Voir « Variables » |
| Tendances des capteurs (23) | DOUBLE PRECISION | Voir « Variables » |
| `target_failure_{6,12,18,24}h` (4) | INTEGER | 1 si un incident est déclaré sur la machine dans les h heures qui suivent l'heure mesurée, 0 sinon |
| `_silver_id` | BIGINT | Clé primaire ; clé étrangère vers `silver.telemetry._bronze_id` (`ON DELETE CASCADE`) |
| `_batch_id`, `_built_at` | UUID, TIMESTAMPTZ | Exécution d'ingestion bronze ; heure de construction |

Les valeurs d'origine des mesures ne sont pas recopiées : elles restent en silver (jointure sur `_silver_id`), et
`valeur = <mesure>_scaled × std + mean`. Les cibles, les indicateurs et `split` sont contraints par `CHECK`.

`gold._scaler` donne, par batch et par mesure, les paramètres ajustés sur le train : `mean`, `std` (z-score),
`outlier_low`, `outlier_high` (bornes des valeurs aberrantes), `train_rows`, `train_end`.

## Cibles

La mesure de la ligne (machine, t) couvre l'heure `[t, t + 1 h[` : elle n'est connue qu'à `t + 1 h`. Un incident
survenu pendant cette heure y est déjà visible ; le compter dans la cible ferait « prédire » une panne en cours.
La fenêtre cible commence donc **après l'heure mesurée** ([ADR-005](adr/005-fenetre-cible-apres-heure-mesuree.md)).
`target_failure_<h>h` vaut, pour la ligne (machine, t) :

| Situation | Valeur |
| --- | --- |
| Un incident de la machine a lieu dans `]t + 1 h, t + 1 h + h]` | 1 |
| Aucun incident dans `]t + 1 h, t + 1 h + h]` | 0 |
| `t + 1 h + h` dépasse la dernière heure de télémétrie du batch | NULL |

L'instant d'un incident est `date` + `time` de `silver.releves_incidents`, lu en UTC
([ADR-003](adr/003-fuseau-horaire.md)). Tous les incidents comptent, quels que soient leur gravité et leur type ;
un incident déclaré deux fois n'est gardé qu'une fois par le silver ([ADR-004](adr/004-dedoublonnage-silver.md)).
Les horizons sont emboîtés : un 1 à 6 h est aussi un 1 à 12, 18 et 24 h.

## Découpage chronologique

Les données sont des séries temporelles : deux heures consécutives d'une machine se ressemblent beaucoup. Un
tirage aléatoire mettrait dans le train les voisines immédiates des heures de test, et le modèle paraîtrait bien
meilleur qu'il ne l'est. Le découpage suit donc le temps :

```
2025-06-01                   2026-01-31 2026-02-01        2026-03-31 2026-04-01          2026-06-08
    |----------- train -----------| gap |--- validation ---| gap |------- test -------|
             8 mois                 25 h       2 mois         25 h   2 mois et 8 jours
```

- **Mêmes dates pour toutes les machines** : sinon le train verrait la période du test.
- **Zone tampon `gap`** : les 25 heures avant chaque coupure. Leur cible regarde jusqu'à 25 h en avant (l'heure
  mesurée, puis 24 h), donc dans la période suivante : elles ne servent ni à apprendre, ni à évaluer, ni à
  ajuster.
- **Les variables peuvent regarder en arrière à travers une coupure** : une heure de validation utilise les 7 jours
  qui précèdent, comme le modèle en production. Ce n'est pas une fuite.
- `train` sert à apprendre, `validation` à régler le modèle (paramètres, seuil d'alerte), `test` à l'évaluation
  finale, regardée une seule fois. Pour comparer des réglages à l'intérieur du train, utiliser une validation
  glissante (`TimeSeriesSplit`), jamais un `KFold` aléatoire.

Dates : `TRAIN_END`, `VALIDATION_END` et `GAP` dans `src/indusense/gold/split.py`.

## Standardisation

`<mesure>_scaled = (valeur - moyenne train) / écart-type train` (z-score, écart-type de population, comme
`StandardScaler`), pour `temperature_c`, `pressure_bar`, `voltage_mean_v`, `rotation_mean_rpm` et
`pieces_produced`. Un seul scaler par mesure, toutes machines confondues. Un `NULL` reste `NULL`.

## Valeurs aberrantes

Une mesure de capteur (température, pression, tension, rotation) est aberrante si elle sort des **bornes extrêmes
de Tukey** calculées sur le train : `[Q1 - 3 IQR, Q3 + 3 IQR]`. `<capteur>_outlier` vaut alors 1 ; 0 sinon ; NULL
si la mesure est absente. La valeur est signalée, jamais modifiée ni retirée.

Le coefficient 3 (au lieu de 1,5) ne retient que les valeurs franchement anormales : à 1,5, la pression aurait
1 521 lignes signalées, dont beaucoup de simples variations. Les valeurs **saturées**, collées à une borne du
capteur (80 °C, 242 V, 1 100 et 1 900 tr/min, 154 lignes), sont toutes hors des bornes et donc signalées.

## Variables

### Historique des incidents

Incidents de la même machine, d'instant <= t.

| Colonne | Contenu | NULL si |
| --- | --- | --- |
| `hours_since_last_incident` | Heures depuis le dernier incident | aucun incident depuis le début des données |
| `incidents_24h`, `incidents_7d` | Nombre d'incidents dans `]t - 24 h, t]`, `]t - 7 j, t]` | la fenêtre commence avant les données |
| `last_incident_severity` | Gravité (1 à 5) du dernier incident | aucun incident depuis le début des données |
| `max_severity_7d` | Gravité maximale dans `]t - 7 j, t]`, 0 s'il n'y en a aucun | la fenêtre commence avant les données |

### Tendances des capteurs

Pour chaque capteur (préfixes `temperature_`, `pressure_`, `voltage_`, `rotation_`), 6 variables calculées sur la
mesure standardisée, donc en écarts-types :

| Colonne | Contenu |
| --- | --- |
| `<capteur>_mean_6h`, `<capteur>_std_6h` | Moyenne et écart-type (d'échantillon) des 6 dernières heures, t compris |
| `<capteur>_mean_24h`, `<capteur>_std_24h` | Idem sur 24 heures |
| `<capteur>_delta_24h` | Valeur à t moins la moyenne des 24 heures précédentes `[t - 24 h, t[` |
| `<capteur>_slope_6h` | Pente des 6 dernières heures (moindres carrés), en écarts-types par heure |

Les mesures absentes d'une fenêtre sont ignorées. Une variable vaut NULL si sa fenêtre commence avant la première
heure de la machine, s'il ne reste aucune mesure (moins de 2 pour l'écart-type et la pente), ou si la mesure à t
est absente (`delta_24h`).

Variables redondantes retirées (corrélation > 0,9 sur le train, migration `0011`) : le minimum et le maximum de
chaque fenêtre, redondants avec la moyenne, et `voltage_mean_6h`, corrélée à 0,93 avec `voltage_mean_v_scaled`. Il
reste 23 tendances, et aucune paire de variables au-dessus de 0,9 (la plus forte : 0,85). Méthode :
[`feature_selection.md`](feature_selection.md).

## Test anti-fuite

`tests/test_gold_leakage.py` recalcule tout le gold sur des données **coupées à une date C**, avec les mêmes
paramètres train. Pour chaque ligne d'instant <= C :

- chaque variable, chaque indicateur et `split` doivent être identiques à ceux du gold complet : sinon, ils
  dépendaient de données postérieures à C ;
- chaque cible dont la fenêtre dépasse C doit être NULL, les autres identiques.

Les coupures sont placées autour des dates du découpage et une minute avant des incidents, là où une variable qui
lirait ne serait-ce qu'une heure d'avance serait prise en défaut. Le test tourne sur un batch synthétique et, en
intégration, sur les vraies données. Il a été validé en introduisant volontairement trois fuites dans le code :
chacune le fait échouer. Il vérifie aussi que modifier la validation, le test ou la zone tampon ne change pas les
paramètres train.

## Résultat sur le batch `dc04cc10-13c2-41f5-a436-72886c642b50`

134 280 lignes : 15 machines, 8 952 heures chacune, sans trou ; 1 242 incidents.

| `split` | Période | Lignes | 1 à 6 h | 1 à 24 h |
| --- | --- | ---: | ---: | ---: |
| `train` | 2025-06-01 → 2026-01-30 22 h | 87 825 | 4,5 % | 16,6 % |
| `gap` | 2026-01-30 23 h → 2026-01-31, 2026-03-30 23 h → 2026-03-31 | 750 | 5,9 % | 19,3 % |
| `validation` | 2026-02-01 → 2026-03-30 22 h | 20 865 | 4,4 % | 15,9 % |
| `test` | 2026-04-01 → 2026-06-08 | 24 840 | 4,9 % | 18,5 % |

| Cible | Lignes à 1 | Part | NULL |
| --- | ---: | ---: | ---: |
| 6 h | 6 098 | 4,5 % | 105 |
| 12 h | 11 858 | 8,8 % | 195 |
| 18 h | 17 364 | 13,0 % | 285 |
| 24 h | 22 545 | 16,8 % | 375 |

| Mesure | Moyenne train | Écart-type train | Bornes des valeurs aberrantes | Lignes signalées |
| --- | ---: | ---: | --- | ---: |
| `temperature_c` | 49,03 °C | 5,17 | 21,83 → 76,18 | 43 |
| `pressure_bar` | 199,78 bar | 2,33 | 190,74 → 209,03 | 768 |
| `voltage_mean_v` | 227,64 V | 2,31 | 216,68 → 238,52 | 76 |
| `rotation_mean_rpm` | 1 589,45 tr/min | 45,44 | 1 374,10 → 1 806,07 | 301 |
| `pieces_produced` | 49,60 pièces/h | 24,57 | non contrôlée | — |

**Premiers signaux** (cible à 6 h, chaque variable prise seule) :

| Variable | Constat |
| --- | --- |
| Au moins une valeur aberrante sur l'heure (1 127 lignes) | incident dans les 6 h dans **57 %** des cas, contre 4,5 % en moyenne (68 % avant l'[ADR-005](adr/005-fenetre-cible-apres-heure-mesuree.md) : 17 % de ces heures contenaient déjà l'incident) |
| `incidents_24h` | 0,82 en moyenne avant un incident, 0,19 sinon (AUC 0,68) : les incidents arrivent en série |
| `temperature_mean_24h`, `voltage_mean_v_scaled` | plus hautes avant un incident (AUC 0,61) |
| `pressure_mean_24h`, `pressure_bar_scaled` | plus basses avant un incident (AUC 0,41 et 0,43, soit environ 0,58 en sens inverse) |
| Variables de rotation | peu informatives (AUC entre 0,48 et 0,60) |

Contrôles : les cibles, les variables d'incidents, celles de pression, les paramètres train et les indicateurs de
valeur aberrante ont été recalculés indépendamment (SQL ou pandas) : aucun écart.

## Utilisation

```shell
uv run indusense pipeline                       # bronze, silver puis gold d'un nouveau batch
uv run indusense gold build [--batch-id <id>]   # (re)construire le gold d'un batch (défaut : le dernier typé)
```

Reconstruire un batch remplace ses lignes gold et ses paramètres. La commande affiche les cibles, le découpage, les
valeurs aberrantes et les paramètres train.

## Notebook `gold.ipynb`

Il reconstruit le gold du dernier batch typé (sans créer de nouveau batch), puis l'examine avant tout entraînement.
Il est versionné avec ses sorties : réexécuter avant de committer
(`uv run --with nbconvert jupyter nbconvert --to notebook --execute --inplace gold.ipynb`).

| Section | Contenu |
| --- | --- |
| 1. Schéma | Migration Alembic et `check` |
| 2. Construction | `build_gold` : volumes, cibles, découpage, paramètres train |
| 3. Traçabilité | Une ligne gold reliée à sa ligne silver et bronze ; mesure relue depuis sa valeur standardisée |
| 4. Découpage chronologique | Frise des périodes et zones tampons ; part de 1 par partie |
| 5. Distribution des classes | Part de lignes à 1 par horizon et par partie |
| 6. Valeurs aberrantes | Histogramme de chaque capteur avec ses bornes ; aberrantes par partie et incidents qui suivent |
| 7. Valeurs NULL | NULL par colonne, première semaine de chaque machine et ensuite, avec leurs trois origines |
| 8. Matrice de corrélation | Corrélations sur le train, contrôle de l'absence de paire redondante (> 0,9), corrélation avec les cibles |
| 9. Pouvoir séparateur | AUC des 20 variables les plus séparatrices pour la cible à 6 h |
| 10. Anti-fuite | Gold recalculé sur les vraies données coupées avant un incident : aucun écart |
| 11. Tests | Tests du gold |

Constats principaux :

- **Aucune paire redondante** : après le retrait des minima, maxima et de `voltage_mean_6h`, la plus forte
  corrélation entre deux variables est 0,85 (`voltage_mean_v_scaled` et `voltage_mean_24h`).
- **Les capteurs bougent ensemble** (température, tension, rotation et production corrélées de 0,4 à 0,7) :
  probablement un effet machine, le scaler étant commun à toutes les machines.
- **Corrélations faibles avec les cibles**, comme attendu pour un événement rare : `incidents_24h` (0,24 à 6 h, 0,44
  à 24 h) et les indicateurs de valeur aberrante arrivent en tête. Les quatre cibles sont fortement corrélées
  entre elles (0,49 entre 6 h et 24 h, 0,86 entre 18 h et 24 h).

## Points d'attention

- **Cible = incident déclaré.** Un incident est une déclaration d'opérateur, pas une panne confirmée.
  L'[ADR-001](adr/001-definition-arret-machine.md) (statut « proposé ») définissait la cible à partir des
  maintenances `reactive` : il est à mettre à jour pour acter ce choix.
- **Incidents en série.** Un incident est souvent suivi d'un autre dans les 24 h : le modèle risque d'apprendre
  surtout « il vient d'y avoir un incident ». Exclure les heures où la machine est déjà en panne reste à décider.
- **Valeurs aberrantes, signal ou symptôme ?** Les deux : 17 % des heures aberrantes contiennent déjà leur
  incident (symptôme, retiré de la cible par l'[ADR-005](adr/005-fenetre-cible-apres-heure-mesuree.md)), et 57 %
  restent suivies d'un incident dans les 6 h qui suivent l'heure mesurée (signal).
- **Sens de `timestamp`.** La mesure de t est lue comme couvrant `[t, t + 1 h[`, et la fenêtre cible commence à
  `t + 1 h` ([ADR-005](adr/005-fenetre-cible-apres-heure-mesuree.md)). Si le métier indique l'inverse (fin de
  l'heure mesurée), passer `MEASURE_SPAN` à 0 dans `labels.py`.
- **Saisonnalité.** Un an de données : la température est plus basse d'un demi-écart-type en validation et en test
  qu'en train. Le modèle sera évalué sur des températures qu'il a moins vues.
- **Classes déséquilibrées** (4,5 % de 1 à 6 h) : évaluer avec le rappel et le F1, pas l'exactitude.
- **Dates en dur** : `TRAIN_END` et `VALIDATION_END` valent pour l'extraction juin 2025 → juin 2026.
- **Sélection des variables** : les redondances sont retirées ; la suite (modèle de référence, ablation par
  famille, importance par permutation) est décrite dans [`feature_selection.md`](feature_selection.md).
- **Variables non encore ajoutées** : maintenance, caractéristiques des machines, production.

## Code

| Module (`src/indusense/gold/`) | Rôle |
| --- | --- |
| `labels.py` | Cibles de panne par horizon |
| `split.py` | Découpage chronologique et zone tampon |
| `scaling.py` | Z-score et bornes des valeurs aberrantes, ajustés sur le train |
| `features.py` | Variables d'historique des incidents et de tendance des capteurs |
| `dataset.py` | Calcul complet des lignes gold, sans accès à la base (utilisé par le test anti-fuite) |
| `analysis.py` | Indicateurs de `gold.ipynb` : familles de colonnes, paires redondantes, AUC, valeurs NULL |
| `schema.py`, `loader.py` | Tables gold ; lecture du silver et écriture du gold |
