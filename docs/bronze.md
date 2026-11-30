# Couche bronze

Le bronze charge les fichiers sources **tels quels** dans le schéma `bronze` de PostgreSQL : c'est la source de
vérité historique, à partir de laquelle silver et gold peuvent être recalculés sans relire les fichiers
([ADR-002](adr/002-doctrine-bronze.md)).

## Principes

| Principe | Mise en œuvre |
| --- | --- |
| Aucune perte | Chaque valeur est copiée en texte, sans conversion : un champ vide reste `''`, `NULL` reste `NULL` |
| Déclaratif | Tout est piloté par un contrat JSON par table (`config/bronze/*.json`), aucune colonne en dur dans le code |
| Vérifié avant d'écrire | Les contrats sont validés contre leur schéma et les fichiers réels avant toute lecture |
| Traçable | Chaque ligne porte son batch, son fichier, son numéro de ligne et son empreinte |
| Tout ou rien | Une exécution est une transaction : au moindre échec, aucune table ne garde le batch |
| Données personnelles protégées | Les colonnes `pseudonymize` ne sont jamais écrites en clair |

## Sources

| Contrat | Source | Table | Lignes |
| --- | --- | --- | ---: |
| `telemetry.json` | `datas/telemetry.csv` | `bronze.telemetry` | 135 626 |
| `releves_incidents.json` | `datas/releves_incidents.csv` | `bronze.releves_incidents` | 1 245 |
| `machine.json` | `datas/machine.sql.txt`, table `machine` | `bronze.machine` | 15 |
| `maintenance.json` | `datas/machine.sql.txt`, table `maintenance` | `bronze.maintenance` | 115 |

## Contrat

Un fichier `config/bronze/<table>.json` par table, validé par le JSON Schema
[`config/schema/bronze.v2.schema.json`](../config/schema/bronze.v2.schema.json). Les contrats sont générés par
`bronze.ipynb` à partir du profil JSON des sources (carte d'identité) et des décisions métier (section 2 du
notebook) : pour les modifier, corriger ces décisions puis régénérer.

| Clé | Rôle |
| --- | --- |
| `version`, `kind` | Version du contrat (`x.y.z`) ; toujours `BRONZE` |
| `timezone` | Horloge des sources : seule valeur acceptée `UTC`, étiquetée, jamais convertie ([ADR-003](adr/003-fuseau-horaire.md)) |
| `source` | `path`, `format` (`CSV` ou `SQL`), `encoding` explicite ; pour un CSV `field_delimiter`, `row_delimiter`, `has_header` ; pour un SQL `table` |
| `target.table` | Table cible (schéma `bronze`) |
| `target.natural_key` | Clé métier : une ligne par clé en silver ([ADR-004](adr/004-dedoublonnage-silver.md)) |
| `target.duplicate_key` | Facultative : colonnes qui identifient un même fait déclaré sous plusieurs clés naturelles ; une seule ligne gardée en silver (ADR-004) |
| `columns[]` | Une entrée par colonne source (ci-dessous) |
| `derived_columns[]` | Colonnes que le silver devra calculer (`MERGE`, `NORM`...) ; déclarées, pas encore produites |

| Clé de colonne | Rôle |
| --- | --- |
| `source_name`, `target_name` | Nom dans la source, nom en base |
| `type` | Type visé : `IDENTIFIER`, `CATEGORY`, `TEXT`, `NUMBER`, `INTEGER`, `BINARY`, `DATE`, `TIME`, `TIMESTAMPTZ` |
| `silver_type` | Type PostgreSQL en silver (`DOUBLE PRECISION`, `VARCHAR(64)`, `NUMERIC(6,2)`...) |
| `unit` | Unité, obligatoire pour un `NUMBER` (`CELSIUS`, `BAR`, `VOLT`, `RPM`, `HOUR`, `PIECE_PER_HOUR`, `PIECE_PER_DAY`) |
| `nullable` | `false` : une valeur absente est une erreur en silver |
| `personal_data`, `pseudonymize` | Donnée personnelle (RGPD) ; pseudonymisée à l'ingestion |
| `description` | Signification, reprise en commentaire de colonne PostgreSQL et dans le dictionnaire silver |

## Validation

`uv run indusense bronze validate` évalue toutes les règles et liste tous les problèmes (code de sortie 1 s'il y en
a). Le chargement refuse de démarrer sur un contrat invalide.

| # | Règle |
| ---: | --- |
| 1 | Conformité au JSON Schema |
| 2 | Unicité des `target_name` (colonnes et dérivées) |
| 3 | `operate_on_columns` référence une colonne déclarée |
| 4 | Pas de collision avec les colonnes ajoutées (`<col>_type`, `hash`, `_batch_id`...) |
| 5 | `natural_key` et `duplicate_key` référencent des colonnes déclarées |
| 6 | Compatibilité `type` / `silver_type` |
| 7 | Chaque `source_name` existe dans le fichier |
| 8 | Chaque `source_name` est réellement fourni par les données |
| 9 | La table SQL contient des lignes |
| 10 | Deux contrats n'écrivent pas la même table |

## Tables

Pour chaque colonne du contrat, deux colonnes `TEXT` :

- `<col>` : la valeur d'origine, intacte ;
- `<col>_type` : le `type` déclaré par le contrat (le typage est fait en silver).

Puis :

| Colonne | Contenu |
| --- | --- |
| `hash` | SHA-256 du tableau JSON des valeurs stockées des colonnes du fichier (`fingerprint.py`) |
| `_batch_id` | Exécution d'ingestion (UUID), commune aux quatre tables |
| `_source_file`, `_source_hash` | Fichier source et SHA-256 de ses octets |
| `_row_number` | Numéro d'enregistrement dans la source (1 = première ligne de données) |
| `_ingested_at` | Heure de l'exécution |
| `_id` | Clé primaire auto-générée |

Le registre `bronze._ingestion_batch` consigne chaque exécution, par contrat : fichier et empreinte utilisés,
statut (`RUNNING`, `SUCCESS`, `FAILED`, `ROLLED_BACK`), volumes, erreur.

## Chargement

- **Un batch par exécution** : toutes les lignes des fichiers sont insérées (historique en ajout seul).
  `WHERE _batch_id = ...` retrouve les lignes d'une exécution dans chaque table.
- **Lecture en flux**, écriture par lots de 5 000 lignes, **une seule transaction** pour les quatre tables. Le
  registre est écrit à part : un échec y reste consigné.
- **Pseudonymisation** : `operator_name` et `operator_badge` reçoivent `HMAC-SHA256(ANONYMISATION_SALT, valeur)`.
  Un même opérateur garde le même pseudonyme sans que son nom soit stocké. Le sel (`.env`) est un secret : sans
  lui le chargement échoue, le changer change tous les pseudonymes.
- **Schéma** : le DDL est construit à partir des contrats et appliqué par Alembic. Si un contrat change le DDL,
  `alembic check` échoue : générer la migration (`uv run alembic revision --autogenerate -m "..."`), la relire,
  la committer, puis `uv run alembic upgrade head`.

## Utilisation

```shell
cp .env.example .env                    # puis remplacer chaque change-me
sudo docker compose up -d db admin      # PostgreSQL, et pgAdmin sur http://localhost:8081
uv run alembic upgrade head
uv run indusense bronze validate
uv run indusense pipeline               # bronze, puis silver et gold du même batch
```

`bronze.ipynb` déroule l'ingestion pas à pas (profils, décisions, contrats, validation, migration, chargement,
contrôles SQL) et écrit, pour chaque table, un rapport d'ingestion et un dictionnaire de données JSON dans
`artifacts/ingestion/bronze/<AAAAMMJJ>/`, avec une section `transformations` obligatoire.

## Code

| Module (`src/indusense/bronze/`) | Rôle |
| --- | --- |
| `contract.py` | Brouillon de contrat depuis le profil, lecture et écriture |
| `validation.py`, `probes.py` | Les 10 règles ; description de la source réelle |
| `schema.py` | Métadonnée SQLAlchemy du schéma bronze, configuration Alembic |
| `readers.py`, `loader.py` | Lecture en flux ; chargement d'un batch et registre |
| `pseudonymization.py`, `fingerprint.py` | Pseudonymes HMAC ; empreinte des lignes |
| `reports.py` | Rapport d'ingestion et dictionnaire de données |
