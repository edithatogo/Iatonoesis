"""T20.009 producer-only fixture envelope, no operational routing."""
import hashlib
import json
from datetime import datetime, timezone

import pytest

from iatonoesis.lfm_health_receiving_fixture import check_fixture

NOW = datetime(2026, 12, 6, tzinfo=timezone.utc)
SCHEMA_BLOB = "60bf5e16ea04404ba53bea86583fa11aa40bff48"


def record(kind="base_only"):
    return {
        "schema_version": "0.1.0",
        "scope": "synthetic_receiving_fixture",
        "artifact_kind": kind,
        "route_eligible": False,
        "consumer_contract": "decision-models/0.1",
        "consumer_schema_blob": SCHEMA_BLOB,
        "fixture_id": "fixture-choice-text",
        "weights_sha256": None,
        "adapter_sha256": None,
        "simulated_adapter_sha256": "a" * 64 if kind == "adapted" else None,
        "expires_at": "2027-01-01T00:00:00Z",
    }


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def check(raw, *, digest=None, now=NOW, revoked=False, schema_blob=SCHEMA_BLOB):
    return check_fixture(raw, expected_sha256=digest or hashlib.sha256(raw).hexdigest(),
                         expected_schema_blob=schema_blob, now=now, revoked=revoked)


@pytest.mark.parametrize("kind", ["base_only", "adapted"])
def test_model_free_fixtures_are_never_route_eligible(kind):
    assert check(encode(record(kind))) == {
        "fixture_id": "fixture-choice-text", "artifact_kind": kind,
        "route_eligible": False, "qualification": "fixture_only",
    }


@pytest.mark.parametrize("field,value", [
    ("schema_version", "0.2.0"), ("scope", "qualified_release"),
    ("route_eligible", True), ("route_eligible", 0),
    ("consumer_contract", "decision-models/0.2"),
    ("consumer_schema_blob", "a" * 40), ("artifact_kind", "other"),
    ("weights_sha256", "a" * 64), ("adapter_sha256", "a" * 64),
    ("simulated_adapter_sha256", "a" * 64), ("fixture_id", "../fixture"),
    ("expires_at", "2026-12-06T00:00:00Z"), ("expires_at", "2027-01-01"),
    ("expires_at", "2027-02-31T00:00:00Z"),
])
def test_invalid_fixture_fields_fail_closed(field, value):
    item = record()
    item[field] = value
    with pytest.raises(ValueError):
        check(encode(item))


def test_adapted_requires_simulated_not_real_digest():
    item = record("adapted")
    item["simulated_adapter_sha256"] = None
    with pytest.raises(ValueError):
        check(encode(item))
    item["simulated_adapter_sha256"] = "not-a-hash"
    with pytest.raises(ValueError):
        check(encode(item))


def test_revocation_and_exact_bytes():
    raw = encode(record())
    with pytest.raises(ValueError, match="revoked"):
        check(raw, revoked=True)
    with pytest.raises(ValueError, match="digest"):
        check(raw + b"\n", digest=hashlib.sha256(raw).hexdigest())
    with pytest.raises(ValueError, match="schema"):
        check(raw, schema_blob="b" * 40)
    with pytest.raises(ValueError, match="UTC"):
        check(raw, now=NOW.replace(tzinfo=None))


@pytest.mark.parametrize("raw", [b'{"x":1,"x":2}', b'{"x":NaN}', b'[]', b'\xff', b'{' , b' ' * 8193])
def test_malformed_duplicate_nonfinite_or_oversized_bytes_rejected(raw):
    with pytest.raises(ValueError):
        check(raw)


def test_unknown_or_missing_fields_rejected():
    item = record()
    item["weights_path"] = "anything"
    with pytest.raises(ValueError):
        check(encode(item))
    del item["weights_path"]
    del item["route_eligible"]
    with pytest.raises(ValueError):
        check(encode(item))


@pytest.mark.parametrize("kind,digest", [
    ("base_only", "ca897a2e8d5c7c5ef17698a59c5b78d8e8a367c5e3f5a3af67804f2198e1c9d2"),
    ("adapted", "89a0f4b6047b783cb119ff35dd2c67fb5103f1554172c3ca6c037edea80e0ad0"),
])
def test_committed_fixture_bytes_match_detached_pin(kind, digest):
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    raw = (root / "contracts" / "fixtures" / "lfm-health" / (kind + ".json")).read_bytes()
    assert check(raw, digest=digest)["artifact_kind"] == kind
