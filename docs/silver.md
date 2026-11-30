# Couche silver

Le silver **type** chaque batch bronze selon son contrat, dans le schéma `silver` : une table par contrat, une
ligne par clé, chaque valeur convertie sans aucune perte par rapport au bronze. Il est construit par le pipeline,
juste après le bronze, sous le même `batch_id`.

## Tables

Pour chaque colonne du contrat, une colonne du `silver_type` (`NOT NULL` si `nullable: false`), commentée avec sa
description et son unité. Puis la traçabilité :

| Colonne | Contenu |
| --- | --- |
| `_batch_id` | Exécution d'ingestion bronze dont vient la ligne |
| `_bronze_id` | Clé primaire, et clé étrangère vers `bronze.<table>._id` : fichier, numéro de ligne, valeur brute |
| `_cast_at` | Heure du typage |

Une contrainte d'unicité `(natural_key..., _batch_id)` garantit une ligne par clé et par batch.

| Table technique | Contenu |
| --- | --- |
| `silver._cast_run` | Registre des exécutions : batch typé, statut par contrat (`SUCCESS`, `FAILED`, `ROLLED_BACK`), volumes, doublons écartés, erreurs |
| `silver._duplicate` | Chaque ligne bronze écartée par le dédoublonnage, avec la ligne gardée à sa place, la clé appliquée et la règle |

Le [dictionnaire de données](silver_dictionary.md) décrit chaque colonne : signification, type, unité, caractère
obligatoire, donnée personnelle et statistiques du dernier batch.

## Traitements

Une exécution traite toutes les tables d'un batch, dans cet ordre :

1. **Typage** de toutes les lignes en mémoire, avant toute écriture. Chaque valeur texte est convertie vers le
   `type` du contrat, puis contrôlée contre le `silver_type` : longueur des `VARCHAR`, précision des `NUMERIC` et
   des flottants, bornes des entiers. Un vide devient `NULL` ; un horodatage sans fuseau est étiqueté UTC, jamais
   converti ([ADR-003](adr/003-fuseau-horaire.md)).
2. **Dédoublonnage** ([ADR-004](adr/004-dedoublonnage-silver.md)) : une ligne par `natural_key`, puis une ligne
   par `duplicate_key` si le contrat en déclare une. Dans chaque groupe, la ligne la plus complète (le moins de
   `NULL`), puis la première du fichier, recopiée telle quelle : rien n'est fusionné ni moyenné.
3. **Écriture** en une seule transaction pour toutes les tables, par lots de 5 000 lignes. Les lignes déjà issues
   du batch sont remplacées : retyper un batch ne crée pas de doublon.
4. **Contrôle de fidélité**, avant le commit : chaque table est relue telle que PostgreSQL l'a stockée et
   rapprochée du bronze par un schéma [pandera](https://pandera.readthedocs.io/). Chaque ligne bronze doit avoir
   sa ligne silver (ou être consignée comme doublon d'une ligne présente), et chaque valeur doit restituer
   exactement la valeur bronze : texte caractère pour caractère, nombre égal à son décimal exact, `NULL` si et
   seulement si vide.

**Tout ou rien** : une seule erreur de cast ou de fidélité et rien n'est écrit. Chaque erreur est loguée (logger
`indusense.silver`) avec sa table, sa colonne, sa ligne bronze et son motif ; le registre indique `FAILED` pour le
contrat fautif, `ROLLED_BACK` pour les autres. Le batch bronze est conservé : corriger le contrat, puis retyper.

## Résultat sur le batch actuel

| Table | Lignes bronze | Doublons écartés | Lignes silver |
| --- | ---: | ---: | ---: |
| `silver.telemetry` | 135 626 | 1 346 (même machine et même heure, mesures réémises) | 134 280 |
| `silver.releves_incidents` | 1 245 | 3 (même incident déclaré par deux opérateurs) | 1 242 |
| `silver.machine` | 15 | 0 | 15 |
| `silver.maintenance` | 115 | 0 | 115 |

## Utilisation

```shell
uv run indusense pipeline                # bronze, silver puis gold d'un nouveau batch
uv run indusense silver cast <batch_id>  # retyper un batch bronze existant (après correction d'un contrat)
uv run indusense silver dictionary       # régénérer docs/silver_dictionary.md
```

Retyper un batch supprime ses lignes gold : relancer ensuite `uv run indusense gold build --batch-id <batch_id>`.

Chaque exécution, réussie ou non, écrit un **rapport des traitements** :
`artifacts/ingestion/silver/<AAAAMMJJ>/silver_<HHMMSS>_<run_id>.md`. Il donne le batch, les dates, le commit du
code, la version et l'empreinte de chaque contrat, les traitements appliqués à chaque colonne, les volumes et les
erreurs.

`silver.ipynb` lance le pipeline puis contrôle le résultat : volumes, valeurs absentes, traçabilité, types, et
l'état des lieux des anomalies (histogrammes, boîtes à moustaches par machine, valeurs aberrantes de Tukey,
valeurs collées aux bornes). Rien n'y est corrigé : la détection exploitée par le modèle est faite en gold.

## Limites

- Les colonnes dérivées déclarées par les contrats (`date_time`, `comment_normalized`) ne sont pas encore
  produites. Le gold reconstitue l'instant d'un incident à partir de `date` et `time`.
- Un batch typé avant la règle `duplicate_key` garde ses doublons d'incidents jusqu'à son retypage.

## Code

| Module (`src/indusense/silver/`) | Rôle |
| --- | --- |
| `casting.py` | Conversion d'une valeur texte vers le type du contrat |
| `schema.py` | Métadonnée SQLAlchemy du schéma silver |
| `loader.py` | Typage d'un batch, tout ou rien |
| `dedup.py` | Dédoublonnage sur `natural_key` puis `duplicate_key` |
| `fidelity.py` | Relecture et rapprochement avec le bronze (pandera) |
| `report.py`, `dictionary.py` | Rapport d'exécution ; dictionnaire de données |
| `anomalies.py` | Indicateurs d'anomalies pour `silver.ipynb` |
