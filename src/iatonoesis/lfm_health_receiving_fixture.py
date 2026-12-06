"""Verify a model-free T20 receiving fixture; never admit or load a model."""
import hashlib
import json
import re
from datetime import datetime, timedelta, timezone

FIELDS = {
    "schema_version", "scope", "artifact_kind", "route_eligible",
    "consumer_contract", "consumer_schema_blob", "fixture_id",
    "weights_sha256", "adapter_sha256", "simulated_adapter_sha256", "expires_at",
}


def _hex(value, length):
    return isinstance(value, str) and re.fullmatch(rf"[0-9a-f]{{{length}}}", value) is not None


def _unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate fixture field")
        result[key] = value
    return result


def _reject_constant(_):
    raise ValueError("nonfinite fixture value")


def check_fixture(raw, *, expected_sha256, expected_schema_blob, now, revoked):
    """Check bounded exact bytes against trusted fixture pin/time/revocation.

    This is the producer's fixture manifest, not DM02 wire validation or a
    qualified release schema. No path, network, artifact loading, or runtime call.
    The return value is always non-route-eligible; trusted inputs must be supplied
    independently of the manifest by the receiving test harness.
    """
    if revoked is not False:
        raise ValueError("fixture revoked or revocation unknown")
    if not isinstance(now, datetime) or now.utcoffset() != timedelta(0):
        raise ValueError("trusted UTC time required")
    if type(raw) is not bytes or not 0 < len(raw) <= 8192:
        raise ValueError("invalid fixture byte size or type")
    if not _hex(expected_sha256, 64) or hashlib.sha256(raw).hexdigest() != expected_sha256:
        raise ValueError("fixture digest mismatch")
    try:
        item = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_pairs,
                          parse_constant=_reject_constant)
    except (UnicodeError, RecursionError) as exc:
        raise ValueError("invalid fixture bytes") from exc
    if type(item) is not dict or set(item) != FIELDS:
        raise ValueError("invalid fixture fields")
    if item["schema_version"] != "0.1.0" or item["scope"] != "synthetic_receiving_fixture":
        raise ValueError("unsupported fixture version or scope")
    if item["route_eligible"] is not False:
        raise ValueError("fixture must remain disabled")
    if (item["consumer_contract"] != "decision-models/0.1"
            or not _hex(expected_schema_blob, 40)
            or item["consumer_schema_blob"] != expected_schema_blob):
        raise ValueError("consumer schema identity mismatch")
    fixture_id = item["fixture_id"]
    if not isinstance(fixture_id, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", fixture_id):
        raise ValueError("invalid fixture ID")
    kind = item["artifact_kind"]
    if kind not in ("base_only", "adapted"):
        raise ValueError("unknown fixture artifact kind")
    if item["weights_sha256"] is not None or item["adapter_sha256"] is not None:
        raise ValueError("no actual model artifacts in fixture")
    simulated = item["simulated_adapter_sha256"]
    if (kind == "base_only" and simulated is not None) or (kind == "adapted" and not _hex(simulated, 64)):
        raise ValueError("invalid simulated adapter identity")
    expiry = item["expires_at"]
    if not isinstance(expiry, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", expiry, re.ASCII):
        raise ValueError("invalid fixture expiry")
    expires = datetime.strptime(expiry, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    if expires <= now:
        raise ValueError("fixture expired")
    return {"fixture_id": fixture_id, "artifact_kind": kind,
            "route_eligible": False, "qualification": "fixture_only"}
