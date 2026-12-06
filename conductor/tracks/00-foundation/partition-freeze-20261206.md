# T00.004 — partition and rights freeze: synthetic engineering increment

Refs [#1](https://github.com/edithatogo/Iatonoesis/issues/1), [#15](https://github.com/edithatogo/Iatonoesis/issues/15), [#113](https://github.com/edithatogo/Iatonoesis/issues/113). Base d6dbff3b0515dbcea209f2609ec2267ed80f0ebb. This supplements the common run-contract validator; it does not implement a second data-admission engine or qualify an external reference.

The [fixture](../../../datasets/fixtures/t00-partition-freeze-v0.1.0/manifest.json) contains three authored synthetic rows, separately stored inputs and illustrative reference labels, an explicit rights assertion and disjoint family/site groups with increasing dates. Placeholder revision strings and the synthetic reference-origin field are test data, not actual source/adjudicator identities. The dates and sites are fictitious. The published fixture is never confirmatory-eligible. No protected data or raw external records.

The validator binds exact canonical payload hashes, row identities, the ledger's dataset identity and rights assertion, declared grouping keys, and an explicit temporal policy. It rejects public inputs, missing or mismatched ledger fields, group leakage, changed payloads, noncanonical dates and temporal overlap. The returned receipt binds the manifest and ledger; a caller must independently pin those digests before use. A caller-supplied rights assertion is not a licence determination. Matching hashes do not prove reference independence or prove that a synthetic declaration is true. No clinical-use eligibility is returned.

Local verification: Python 3.13.5. RED collection failed with ModuleNotFoundError for partition_freeze. Reconstructed run_contracts.py at Git blob 1dcaccddaeceec89330460f5b67f1bc64803f510. GREEN: PYTHONPATH=src python -m pytest -q --cov=iatonoesis.partition_freeze --cov-report=term-missing tests/test_partition_freeze.py — 18 passed, 50/50 statements covered, including the committed fixture and fixed receipt digests. Direct clone unavailable (DNS); isolated exact-source test, not full checkout. The following locally tested Git blobs are verified against the proposed tree before updating the branch:

- `src/iatonoesis/partition_freeze.py` — `87811c0b4be6adccac5f227cd58996a907a26137`
- `tests/test_partition_freeze.py` — `daa620d9f2cc47e8b2d23ae7dd338c09b1c51d38`
- `datasets/fixtures/t00-partition-freeze-v0.1.0/inputs.json` — `09cf41393e7c91c0f880ff47afff788d65a3f820`
- `datasets/fixtures/t00-partition-freeze-v0.1.0/manifest.json` — `56a86252bfb2a9bb3ce2f5e40fbed6a695b3ce39`
- `datasets/fixtures/t00-partition-freeze-v0.1.0/receipt.json` — `23d44568461f63464feaaa588466b7d62db2f359`
- `datasets/fixtures/t00-partition-freeze-v0.1.0/references.json` — `51d495c53d82a28e7a9f9513cfc16db86e43b6a2`
- `datasets/fixtures/t00-partition-freeze-v0.1.0/rights-ledger.json` — `e848488f7ac7730fa1bdf4a21484bbdff2d24e66`

## External acceptance still open

Existing [external admission protocol](../../../research/methods/core-external-admission-v0.1.0.md) remains authoritative. The [TrialGPT partition](../../../datasets/qualification/trialgpt-candidate-partition-v0.1.0.md) is an unauthorised candidate split with unresolved annotation/exposure; the [CQL fixture](../../../datasets/fixtures/cql-external-holdout-v0.1.0/manifest.json) has visible expected values and its replay is exploratory. The [PhysioNet grouped protocol](../../../research/protocols/physionet2012-grouped-v0.2.0.md) documents exact duplicate quarantine but not independent clinical labels or site identity. Do not promote any to confirmatory status.

Before any external benchmark: source-specific rights and actual-byte verification, independent label provenance, source/patient/document grouping as applicable, cross-source overlap audit, locked assignment and exposure record, separate development/calibration/test, and no test-based tuning. Where independent holdout cannot be established, retain exploratory or held status. Do not place restricted data in public Git. T00.004 remains partial; T14.001 and T20.002 retain their separate requirements. No model or data download.
