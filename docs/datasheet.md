# Datasheet — gold InduSense : prédiction de panne

Fiche du jeu de données utilisé par `machine-learning.ipynb`, selon le cadre *Datasheets for Datasets* (Gebru et
al., 2021). Elle décrit le gold publié sur Hugging Face et les transformations faites avant l'entraînement. Le gold
construit par le pipeline du projet, issu des mêmes sources, est documenté dans [`gold.md`](gold.md).

| | |
| --- | --- |
| Jeu | `dacodemaniak/indusense`, fichier `gold_dataset_20260622-080603.parquet` ([Hugging Face](https://huggingface.co/datasets/dacodemaniak/indusense)) |
| Licence | MIT |
| Statut déclaré | « only for learning purpose — **do not use in production** » |
| Taille | 134 280 lignes × 100 colonnes |
| Fiche rédigée le | 2026-12-08 |

## 1. Motivation

- **Pourquoi ce jeu ?** Entraîner et évaluer un modèle qui prédit une panne de machine à l'avance, à partir de la
  télémétrie et de l'historique des incidents, dans le cadre de la formation IA InduSense (module B5).
- **Qui l'a créé ?** Le gold a été construit et publié par le formateur à partir des données sources InduSense.
  Les transformations de la section 4 sont faites dans ce dépôt.
- **Financement** : sans objet (jeu pédagogique).

## 2. Composition

**Une ligne = une machine × une heure.** 15 machines (`MACH-01` à `MACH-15`), 8 952 heures chacune, sans trou,
du 2025-06-01 00:00 au 2026-06-08 23:00. La mesure d'une ligne couvre la fenêtre `[window_start, window_end[`.

| Famille | Colonnes | Nombre |
| --- | --- | ---: |
| Identifiants | `machine_id_std`, `window_start`, `window_end`, `split_set` | 4 |
| Capteurs, heure courante | moyenne et maximum de température, pression, tension, rotation ; `pieces_produced_sum_1h` | 9 |
| Fenêtres glissantes | moyenne, maximum, écart-type des 4 capteurs sur 6, 12 et 24 h | 36 |
| Tendances | `*_trend_6h`, `*_delta_1h`, `*_delta_3h`, `temp_zscore_24h`, `temp_zscore_machine`, `pressure_zscore_machine` | 15 |
| Production | `pieces_produced_sum_24h`, `capacity_utilization_pct` | 2 |
| Incidents | nombre et gravité maximale sur l'heure et sur 24 h, nombre sur 7 jours, `hours_since_last_incident` | 6 |
| Types d'incident | 9 indicateurs `type_*` (heure courante) et leurs comptes sur 24 h | 18 |
| Maintenance | `days_since_last_maintenance`, `maintenance_count_prev_30d` | 2 |
| Comptes futurs | `future_incident_count_{6,12,24,48}h` | 4 |
| Labels | `label_failure_next_{6,12,24,48}h` | 4 |

Les 88 colonnes des familles « capteurs » à « maintenance » sont les **features** : 67 réelles et 21 entières, en
unités physiques (non standardisées). Les comptes futurs et les labels regardent après la fenêtre : ce ne sont
jamais des features.

**Labels fournis** (part de lignes à 1) : 4,5 % à 6 h, 8,8 % à 12 h, 16,8 % à 24 h, 25,5 % à 48 h. Les pannes
sont rares, d'où le déséquilibre.

**Pannes** : 1 042 heures contiennent au moins un incident (1 245 incidents au total, jusqu'à 3 dans la même
heure). Chaque heure avec un incident est traitée comme une panne.

**Valeurs manquantes** (sur le train) : `incident_max_severity_1h` 99,2 %, `incident_max_severity_prev_24h`
83,4 % (pas d'incident = pas de gravité), `hours_since_last_incident` 4,3 %, `days_since_last_maintenance` 3,7 %,
capteurs de rotation jusqu'à 1,3 %. Le manque est souvent porteur de sens (« aucun incident récent »).

**Découpage fourni** (`split_set`, chronologique, mêmes dates pour toutes les machines) :

| Partie | Période | Lignes | Pannes |
| --- | --- | ---: | ---: |
| `train` | 2025-06-01 00:00 → 2026-02-17 01:00 | 93 990 | 726 |
| `validation` | 2026-02-17 02:00 → 2026-04-14 00:00 | 20 145 | 159 |
| `test` | 2026-04-14 01:00 → 2026-06-08 23:00 | 20 145 (19 785 utilisées, voir section 4) | 156 |

**Données personnelles** : aucune. Les sources d'incidents contiennent le nom et le badge des opérateurs ; le gold
n'en garde rien (pseudonymisation dès le bronze dans le pipeline du projet, voir
[`13_RGPD_7_principes_Indusense.md`](13_RGPD_7_principes_Indusense.md)).

## 3. Collecte

- **Télémétrie** (`telemetry.csv`) : une mesure par machine et par heure. Le fichier brut contient 1 346 lignes en
  double, écartées en silver ([ADR-004](adr/004-dedoublonnage-silver.md)).
- **Incidents** (`releves_incidents.csv`) : **déclarations d'opérateurs**, horodatées à la minute, avec gravité
  (1 à 5) et type. Un incident n'est pas une panne confirmée : la cible hérite des habitudes de déclaration
  (oublis, différences entre équipes).
- **Maintenances et machines** : fichiers sources du projet, utilisés pour les variables de maintenance.
- **Horloge** : heures lues en UTC, sans conversion ([ADR-003](adr/003-fuseau-horaire.md)).

## 4. Prétraitements faits avant l'entraînement

Dans `machine-learning.ipynb` et le pipeline `scripts/run_maintenance_pipeline.py` (qui rejoue la cible 1-24 h retenue), sur le
gold tel que publié :

1. **Cible reconstruite sans fuite** ([ADR-005](adr/005-fenetre-cible-apres-heure-mesuree.md)). Le label fourni
   compte l'incident de la fenêtre courante, que `incident_count_1h` contient déjà : dès que la fenêtre contient un
   incident, il vaut 1 dans 100 % des cas. La cible est recalculée à partir de `incident_count_1h` :
   - 1-24 h : une panne dans les fenêtres `t+1` à `t+24` (sections 3 à 6) ;
   - 12-36 h : une panne dans les fenêtres `t+13` à `t+36`, soit au moins 12 h d'avance (sections 7 et 8).

   Les 360 dernières heures (24 par machine), dont la fenêtre dépasse la fin des données, sont écartées : cible
   inconnue, pas 0.
2. **Colonnes exclues des features** : identifiants, `split_set`, comptes futurs, labels.
3. **Imputation et standardisation** (régression logistique) : médiane, moyenne et écart-type ajustés sur le train
   seul, puis appliqués à la validation et au test. XGBoost reçoit les données brutes, `NaN` compris.
4. **17 features dérivées** (section 7.2), par machine et à partir du passé uniquement : écart à la référence de la
   semaine précédente, tendances sur 48 h et 7 jours, ratio d'instabilité, incidents sur 30 jours.

Le gold publié n'est pas modifié : ces étapes sont rejouées à chaque exécution du notebook.

## 5. Usages

- **Prévu** : apprendre et comparer des modèles de prédiction de panne ; étudier la fuite temporelle, le
  déséquilibre et l'évaluation par panne.
- **Possible avec précaution** : prototyper une règle d'inspection préventive, à revalider sur des données réelles
  du site.
- **À ne pas faire** : déployer en production (interdit par la fiche du jeu) ; prendre une décision de sécurité ou
  d'arrêt machine sur sa seule base ; évaluer des opérateurs ou des équipes ; transposer les résultats à d'autres
  machines ou sites sans nouvelle évaluation.

## 6. Limites connues

- **Fuite du label fourni** : corrigée par la cible reconstruite (section 4). Les `type_*` de l'heure courante
  décrivent aussi l'incident de la fenêtre ; ils restent des features légitimes une fois la fenêtre courante
  exclue de la cible.
- **Pas de zone tampon entre les parties** : la cible des dernières heures du train regarde dans la validation
  (24 h × 15 machines pour la cible 1-24 h, 36 h pour la cible 12-36 h). L'effet est faible, mais le gold du
  projet, lui, a une zone tampon ([`gold.md`](gold.md)).
- **`temp_zscore_machine` et `pressure_zscore_machine`** : leur mode de calcul n'est pas documenté par le jeu, mais
  a été retrouvé le 16/12/2026 : écart à la moyenne de la machine, divisé par son écart-type, tous deux calculés **sur le
  `train` seul** ; la pression est plafonnée à ±10 (160 lignes). Pas de fuite depuis la validation ou le test. Dans le
  `train` lui-même, la moyenne couvre toute la période : une ligne y tient compte des mois suivants.
- **Incidents en série** : un incident est souvent suivi d'un autre dans les 24 h ; les variables d'incidents
  dominent les modèles.
- **Saisonnalité** : un an de données ; la validation et le test (février à juin) sont plus frais que le train.
- **Un seul site, 15 machines** : pas de diversité de parc ni de capteurs.

## 7. Distribution et maintenance

- **Diffusion** : Hugging Face, licence MIT, aussi en CSV (`gold_dataset_20260622-080603.csv`).
- **Mainteneur** : le formateur (compte `dacodemaniak`). Le suffixe du fichier (`20260622-080603`) date
  l'extraction ; une nouvelle extraction est un nouveau fichier.
- **Suivi dans ce dépôt** : toute nouvelle version du gold doit être relue avec cette fiche (colonnes, taux de
  panne, découpage), et le notebook réexécuté.
