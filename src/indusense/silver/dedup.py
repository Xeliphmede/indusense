"""Dédoublonnage silver sur la clé naturelle du contrat, puis sur sa clé de doublon (ADR-004).

Le bronze garde toutes les lignes du fichier ; le silver garde, par batch :

1. **une ligne par clé naturelle** (`natural_key` du contrat) ;
2. puis, si le contrat déclare une `duplicate_key`, **une ligne par clé de doublon** : un même fait déclaré
   plusieurs fois sous des clés naturelles différentes (ex. un incident déclaré par deux opérateurs : deux
   `incident_id`, même machine, même instant, mêmes types).

Dans chaque groupe de lignes typées partageant la même clé :

1. on garde la ligne **la plus complète** (le moins de valeurs NULL dans les colonnes du contrat) ;
2. à égalité, la **première du fichier** (plus petit `_bronze_id`, donc plus petit `_row_number`).

La ligne gardée est recopiée telle quelle : aucune valeur n'est fusionnée ni moyennée, chaque valeur silver reste
une valeur exacte du bronze. Les lignes écartées sont consignées dans `silver._duplicate` (ligne bronze écartée,
ligne bronze gardée, clé appliquée et ses valeurs, motif) : rien ne disparaît sans trace.

La clé est comparée sur les valeurs **typées** : `2025-06-01 00:00:00` et `2025-06-01 00:00:00+00` sont le même
instant, donc la même clé. Une ligne dont la clé contient un NULL n'est jamais dédoublonnée.
"""

import json

RULE = "même clé naturelle : gardée la ligne la plus complète (le moins de NULL), puis la première du fichier"
DUPLICATE_RULE = ("même clé de doublon (un même fait sous plusieurs clés naturelles) : gardée la ligne la plus "
                  "complète (le moins de NULL), puis la première du fichier")


def key_text(key: list[str], values: tuple) -> str:
    """Clé appliquée, en JSON : nom de chaque colonne de la clé et sa valeur typée."""
    return json.dumps(dict(zip(key, values)), default=str, ensure_ascii=False)


def deduplicate_on(key: list[str], columns: list[str], records: list[dict], rule: str) -> tuple[list[dict], list[dict]]:
    """Une ligne par valeur de `key` : (enregistrements gardés, lignes écartées)."""
    if not key:
        return records, []
    missing = [sum(record[c] is None for c in columns) for record in records]
    groups: dict[tuple, list[int]] = {}
    for position, record in enumerate(records):
        values = tuple(record[c] for c in key)
        if None not in values:
            groups.setdefault(values, []).append(position)

    dropped, positions_dropped = [], set()
    for values, positions in groups.items():
        if len(positions) < 2:
            continue
        best = min(positions, key=lambda p: (missing[p], records[p]["_bronze_id"]))
        for position in positions:
            if position != best:
                positions_dropped.add(position)
                dropped.append({
                    "bronze_id": records[position]["_bronze_id"], "kept_bronze_id": records[best]["_bronze_id"],
                    "natural_key": key_text(key, values), "missing_values": missing[position],
                    "kept_missing_values": missing[best], "reason": rule,
                })
    kept = [record for position, record in enumerate(records) if position not in positions_dropped]
    return kept, dropped


def deduplicate(contract: dict, records: list[dict]) -> tuple[list[dict], list[dict]]:
    """(enregistrements gardés, lignes écartées) ; `records` est dans l'ordre du fichier (`_bronze_id`).

    La clé de doublon ne s'applique qu'aux lignes gardées par la clé naturelle. Si elle écartait une ligne gardée à
    la place d'un doublon de clé naturelle, ce doublon pointerait vers une ligne absente du silver : le contrôle de
    fidélité le signale et l'exécution est annulée (rien n'est perdu en silence)."""
    columns = [entry["target_name"] for entry in contract["columns"]]
    target = contract["target"]
    kept, dropped = deduplicate_on(target.get("natural_key") or [], columns, records, RULE)
    kept, dropped_events = deduplicate_on(target.get("duplicate_key") or [], columns, kept, DUPLICATE_RULE)
    return kept, sorted(dropped + dropped_events, key=lambda d: d["bronze_id"])
