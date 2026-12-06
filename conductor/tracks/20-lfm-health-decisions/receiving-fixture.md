# T20.009 — model-free receiving fixture, producer increment

Owner [#113](https://github.com/edithatogo/Iatonoesis/issues/113). Downstream [rcagent #207](https://github.com/edithatogo/rcagent/issues/207) / [#125](https://github.com/edithatogo/rcagent/issues/125); handoff [#248](https://github.com/edithatogo/rcagent/pull/248) received at `01fdbfbdea95e68ad1d5358164fdc224ac25a11f`. This is early engineering preparation only, not T20.009 acceptance, DM02.3 shared allocation, runtime eligibility, or release qualification.

Use the existing [DM02 schema](https://github.com/edithatogo/rcagent/blob/c1284ddeda295b4fa389251c0bfc7d440a8ed9d7/conductor/schemas/decision-models-0.1.schema.json) at Git blob `60bf5e16ea04404ba53bea86583fa11aa40bff48`. It remains the sole normative request/result/capability schema. This producer-only fixture does not implement or duplicate DM02 wire validation. Actual consumer compatibility tests belong to allocated DM03/DM04 paths and must reuse the existing validator. No shared rcagent files changed.

## Fixture semantics

- `contracts/fixtures/lfm-health/base_only.json`: exact-byte SHA-256 `ca897a2e8d5c7c5ef17698a59c5b78d8e8a367c5e3f5a3af67804f2198e1c9d2`.
- `contracts/fixtures/lfm-health/adapted.json`: exact-byte SHA-256 `89a0f4b6047b783cb119ff35dd2c67fb5103f1554172c3ca6c037edea80e0ad0`.

These contain no model, weights, adapters, patient data, inference, or rights assertions. Both real artifact hash fields are null; adapted fixture uses a labelled fictional digest only to exercise conditional shape. The trusted test harness supplies expected detached exact-byte digest, schema Git blob, UTC clock and independently determined revocation status. No self-hash, no claim that hash proves trust, and no dynamic retrieval. Explicit expiry, version, closed field set, duplicate key, malformed UTF-8, nonfinite constants, disabled status, path-free fixture ID, no real artifact hash, and base/adapted distinction are checked. A successful check ALWAYS returns route_eligible=false and qualification=fixture_only. Never use it for actual artifact or routing admission. Expiry is frozen for deterministic tests; do not silently extend it or use a historical fixture time for real release admission.

## Test-first receipt (isolated, not full checkout)

Local Python 3.13.5: initial test collection failed (new module absent); implemented smallest pure verifier, 25 passed. Added fixture-byte tests first, 2 failed on missing fixtures, then added both exact byte records: 27 passed, 100% line coverage (55 statements, 0 missing) in 0.08s. Command: `PYTHONPATH=src python -m pytest -q --cov=iatonoesis.lfm_health_receiving_fixture --cov-report=term-missing tests/test_lfm_health_receiving_fixture.py`. Direct git clone unavailable (DNS). Git blob identities of tested files: source `17fd33db6fa93b466e326214bbaee919ba2ba155`; tests `3caaccface24f3c6501c1c7918c1d55d92dc8d6f`; adapted JSON `94b8195f7b8a535ad6de8445c9272bc92f603643`; base JSON `d7f05eeb1e7f53b7f08b60c7269fcef647c08c69`. Hosted full suite and receiving-main checks still required. This is no model training, native execution, clinical or real release evidence.

Next: T11.001 prerequisite hazard reconciliation; receiving-owner path allocation; independent DM02 semantic/zero-provider-call, timeout, source binding, and rollback controls. Do not mark T20.009 accepted solely on the producer fixture. T20.007 exact release verification and qualified artifact semantics remain distinct.
