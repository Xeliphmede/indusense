"""Dédoublonnage sur la clé naturelle (ADR-004) : la ligne la plus complète, puis la première du fichier."""

from datetime import UTC, datetime

from indusense.silver.dedup import DUPLICATE_RULE, RULE, deduplicate

CONTRACT = {"target": {"natural_key": ["machine_id", "timestamp"]},
            "columns": [{"target_name": c} for c in ("machine_id", "timestamp", "temperature_c", "pressure_bar")]}
T0, T1 = datetime(2025, 6, 1, tzinfo=UTC), datetime(2025, 6, 1, 1, tzinfo=UTC)


def record(bronze_id, machine, ts, temperature, pressure):
    return {"_bronze_id": bronze_id, "_batch_id": None, "machine_id": machine, "timestamp": ts,
            "temperature_c": temperature, "pressure_bar": pressure}


def test_first_row_is_kept_when_equally_complete():
    kept, dropped = deduplicate(CONTRACT, [record(1, "M", T0, 46.348, 198.2), record(2, "M", T0, 46.332, 198.2),
                                           record(3, "M", T1, 40.0, 199.0)])
    assert [r["_bronze_id"] for r in kept] == [1, 3]
    assert dropped == [{"bronze_id": 2, "kept_bronze_id": 1, "natural_key": '{"machine_id": "M", "timestamp": '
                        '"2025-06-01 00:00:00+00:00"}', "missing_values": 0, "kept_missing_values": 0, "reason": RULE}]


def test_most_complete_row_wins_over_the_first():
    kept, dropped = deduplicate(CONTRACT, [record(1, "M", T0, None, 198.2), record(2, "M", T0, 46.3, 198.2),
                                           record(3, "M", T0, None, None)])
    assert [r["_bronze_id"] for r in kept] == [2]
    assert [(d["bronze_id"], d["kept_bronze_id"], d["missing_values"]) for d in dropped] == [(1, 2, 1), (3, 2, 2)]


def test_kept_row_is_copied_unchanged():
    rows = [record(1, "M", T0, 46.348, None), record(2, "M", T0, None, 198.2)]
    kept, _ = deduplicate(CONTRACT, rows)
    assert kept == [rows[0]]  # rien n'est fusionné : la pression du doublon n'est pas reprise


def test_null_key_and_no_key_are_never_deduplicated():
    rows = [record(1, None, T0, 1.0, 1.0), record(2, None, T0, 1.0, 1.0)]
    assert deduplicate(CONTRACT, rows) == (rows, [])
    assert deduplicate({"target": {}, "columns": CONTRACT["columns"]}, rows) == (rows, [])


EVENTS = {"target": {"natural_key": ["incident_id"], "duplicate_key": ["machine_id", "at", "kind"]},
          "columns": [{"target_name": c} for c in ("incident_id", "machine_id", "at", "kind", "severity")]}


def incident(bronze_id, incident_id, machine, at, kind, severity=3):
    return {"_bronze_id": bronze_id, "_batch_id": None, "incident_id": incident_id, "machine_id": machine, "at": at,
            "kind": kind, "severity": severity}


def test_same_event_under_two_natural_keys_is_kept_once():
    rows = [incident(1, "INC-1", "M", T0, "vibration", 2), incident(2, "INC-2", "M", T0, "vibration", 3),
            incident(3, "INC-3", "M", T0, "surchauffe"), incident(4, "INC-4", "N", T0, "vibration")]
    kept, dropped = deduplicate(EVENTS, rows)
    assert [r["_bronze_id"] for r in kept] == [1, 3, 4]  # autre type, autre machine : autres événements
    assert dropped == [{"bronze_id": 2, "kept_bronze_id": 1, "natural_key": '{"machine_id": "M", "at": '
                        '"2025-06-01 00:00:00+00:00", "kind": "vibration"}', "missing_values": 0,
                        "kept_missing_values": 0, "reason": DUPLICATE_RULE}]


def test_natural_key_is_applied_before_the_duplicate_key():
    rows = [incident(1, "INC-1", "M", T0, "vibration"), incident(2, "INC-1", "M", T1, "vibration"),
            incident(3, "INC-2", "M", T0, "vibration")]
    kept, dropped = deduplicate(EVENTS, rows)
    assert [r["_bronze_id"] for r in kept] == [1]
    assert [(d["bronze_id"], d["kept_bronze_id"], d["reason"]) for d in dropped] == [(2, 1, RULE),
                                                                                    (3, 1, DUPLICATE_RULE)]
