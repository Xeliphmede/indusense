# ADR-004 — Dédoublonnage silver : une ligne par clé naturelle, la plus complète

- **Statut** : accepté
- **Date** : 2026-11-27, amendé le 2026-11-30 (clé de doublon)

## Contexte

Le bronze garde toutes les lignes du fichier (ADR-002) ; la clé naturelle de chaque table est déclarée dans son
contrat (`target.natural_key`) mais n'y est pas imposée : c'est un contrat pour silver.

Dans `telemetry.csv`, la clé `(machine_id, timestamp)` n'est pas unique : **1 346 lignes en trop** sur 135 626,
réparties sur **1 340 heures** (1 334 heures en double, 6 en triple), sur les quinze machines (158 à 204 lignes
chacune). Les trois autres sources n'ont aucun doublon.

Ces doublons ne sont pas des copies identiques :

| Constat | Valeur |
| --- | --- |
| Position dans le fichier | lignes consécutives (écart de 1, au plus 2) : une ligne réémise aussitôt |
| `pieces_produced` | toujours identique |
| Mesures (`temperature_c`, `pressure_bar`, `voltage_mean_v`, `rotation_mean_rpm`) | différentes dans ~97 % des heures, de 0,016 en moyenne et 0,09 au plus : du bruit de mesure |
| Mesures vides | 67 vides dans les lignes en double, parfois sur une seule des deux lignes |

Exemple (`MACH-01`, `2025-06-01 00:00:00`) :

| `_row_number` | `temperature_c` | `pressure_bar` | `voltage_mean_v` | `rotation_mean_rpm` | `pieces_produced` |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 46.348 | 198.203 | 227.568 | 1541.787 | 4 |
| 2 | 46.332 | 198.206 | 227.57 | 1541.76 | 4 |

Garder les deux lignes donnerait deux mesures pour la même heure : le fenêtrage et les jointures temporelles de
gold compteraient l'heure deux fois.

## Décision

1. **Une ligne par clé naturelle et par batch** en silver, pour toutes les tables qui déclarent une
   `natural_key` (`src/indusense/silver/dedup.py`), garantie par une contrainte d'unicité
   `uq_silver_<table>_natural_key (natural_key..., _batch_id)`.
2. **La ligne gardée est la plus complète** (le moins de valeurs NULL dans les colonnes du contrat) ; à égalité,
   **la première du fichier** (plus petit `_bronze_id`). Une mesure présente dans une seule des lignes n'est
   donc pas perdue par le choix de la ligne.
3. **Rien n'est fusionné** : la ligne gardée est recopiée telle quelle, sans moyenne ni complément pris dans le
   doublon. Chaque valeur silver reste une valeur exacte du bronze, et le contrôle de fidélité (pandera) continue
   de le vérifier.
4. **La clé est comparée sur les valeurs typées** : `2025-06-01 00:00:00` et `2025-06-01 00:00:00+00` sont le même
   instant (ADR-003). Une ligne dont la clé contient un NULL n'est jamais dédoublonnée.
5. **Rien ne disparaît sans trace** : chaque ligne écartée est consignée dans `silver._duplicate` (ligne bronze
   écartée, ligne bronze gardée, clé naturelle, NULL de chacune, règle, `run_id`). Le contrôle de fidélité exige
   que toute ligne bronze absente du silver y figure, que la ligne gardée soit en silver et que leurs clés soient
   identiques.
6. Le nombre de lignes écartées est consigné par exécution (`silver._cast_run.rows_deduplicated`) et détaillé
   dans le rapport des traitements (`artifacts/ingestion/silver/`).
7. La migration `0007` applique la même règle, en SQL, aux batches déjà typés avant elle.

## Conséquences

- `silver.telemetry` a 134 280 lignes par batch au lieu de 135 626 ; `silver._duplicate` en explique la différence,
  ligne à ligne.
- L'écart de mesure entre deux doublons (0,09 au plus) est négligeable devant la dispersion des mesures : le choix
  de la ligne ne change pas l'analyse.
- Une moyenne des doublons aurait été défendable, mais elle aurait produit des valeurs absentes du bronze. Si elle
  devient nécessaire, c'est une nouvelle opération déclarée et documentée, pas un changement silencieux de cette
  règle.
- Le bronze reste intact : changer de règle ne demande que de retyper les batches
  (`uv run indusense silver cast <batch_id>`).

## Amendement du 2026-11-30 — clé de doublon : un même incident déclaré deux fois

### Contexte

Dans `releves_incidents.csv`, `incident_id` est unique (1 245 lignes, 1 245 identifiants) : la clé naturelle
n'écarte rien. Mais **3 paires** d'incidents ont la même machine, le même instant (`date` + `time`) et les mêmes
types (`type_*`), sous deux `incident_id` différents, déclarés par deux opérateurs différents :

| Gardé | Écarté | Machine | Instant | Type | Gravité (gardé / écarté) | Commentaires |
| --- | --- | --- | --- | --- | --- | --- |
| INC-000638 | INC-000639 | MACH-13 | 2025-12-12 01:15 | défaut qualité | 2 / 3 | « chute taux de production anormale » / « non-conformité dimensionnelle » |
| INC-000986 | INC-000987 | MACH-13 | 2026-03-26 15:11 | défaut qualité | 3 / 3 | identiques |
| INC-001052 | INC-001053 | MACH-05 | 2026-04-11 23:38 | arrêt d'urgence | 3 / 3 | « déclenché par opérateur » / « vibration critique » |

Ce sont deux déclarations d'un même événement : les garder toutes deux compterait l'événement deux fois.

### Décision

1. Un contrat peut déclarer, à côté de sa `natural_key`, une **clé de doublon** `target.duplicate_key` : les
   colonnes qui identifient un même fait déclaré sous plusieurs clés naturelles. Elle est validée comme la clé
   naturelle (règle 5 : colonnes déclarées) et facultative.
2. Pour `releves_incidents` : `duplicate_key` = `machine_id`, `date`, `time` et les neuf colonnes `type_*`. Deux
   incidents de types différents au même instant sur la même machine restent deux incidents. La gravité, l'équipe,
   l'opérateur et le commentaire n'en font pas partie : ils peuvent différer d'un déclarant à l'autre. Contrat
   passé en version 2.2.0.
3. **Même règle de choix** qu'en clé naturelle : la ligne la plus complète, puis la première du fichier. La clé
   naturelle est appliquée d'abord, la clé de doublon ensuite, sur les lignes restantes.
4. **Même traçabilité** : la ligne écartée est consignée dans `silver._duplicate`, avec la ligne gardée, le motif
   « même clé de doublon » et, dans la colonne `natural_key`, la clé appliquée (ses colonnes et leurs valeurs).
   Le contrôle de fidélité compare, pour chaque ligne écartée, les colonnes de la clé qui l'a écartée.
5. `incident_id` reste la clé naturelle (contrainte d'unicité inchangée) : c'est l'identifiant référencé par
   `maintenance.related_incident_id`.
6. Migration `0009` : seul le commentaire de `silver._duplicate.natural_key` change. Les batches déjà typés sont
   retypés (`uv run indusense silver cast <batch_id>`) pour appliquer la règle ; c'est fait pour les 8 batches
   existants.

### Conséquences

- `silver.releves_incidents` a **1 242 lignes** par batch au lieu de 1 245 ; `silver._duplicate` explique les 3
  lignes manquantes.
- Rien n'est fusionné : pour INC-000638 / INC-000639, la gravité gardée est 2 alors que la déclaration écartée
  disait 3, et le commentaire écarté est perdu en silver (il reste en bronze). Si la gravité maximale ou les deux
  commentaires deviennent nécessaires, ce sera une opération déclarée, pas un changement de cette règle.
- Aucun des 3 incidents écartés n'est référencé par une maintenance (`related_incident_id`).
- Les cibles du gold (`docs/gold.md`) ne changent pas : elles valent 1 s'il y a au moins un incident dans la
  fenêtre, et chaque incident écarté a son jumeau gardé au même instant.
