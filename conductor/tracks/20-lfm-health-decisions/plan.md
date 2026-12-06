# T20 — Local Foundation Models and Healthcare Decision Gates

Owner [#113](https://github.com/edithatogo/Iatonoesis/issues/113). Canonical [programme](../../../contracts/programme.v1.json). No acceptance receipts yet. Downstream consumers T02/T04/T06/T07/T08/T09/T10/T11/T12/T14/T18 and rcagent Track 17 (#207), only through existing owners. All scientific tasks remain planned.

- [ ] **T20.001** — Reconcile pinned LFM and d1 candidates and B07 runtime evidence (#113)
  - Depends on: T00.002.
  - Accept: Resolve model card, exact revision, licence, source/runtime compatibility, modality and resource budget; reuse B07 integrity and isolation gates; no native loading by default.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.

- [ ] **T20.002** — Qualify Tier 1 data and leakage-safe decision JSONL (#113)
  - Depends on: T20.001, T14.001, T00.004.
  - Accept: Source-specific field/label mappings and provenance; explicit rights, group-disjoint train/calibration/test and source hashes; synthetic-only CI; reject restricted data.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.

- [ ] **T20.003** — Qualify local training toolchains and resource profiles (#113)
  - Depends on: T20.001, T00.006.
  - Accept: Separate d1 decision-head/slot objective and LFM3 generative LoRA; exact trainer/device versions, target-module and gradient checks, one-step native smoke, peak memory; no public CI training.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.

- [ ] **T20.004** — Implement calibrated evaluation and abstention policy (#113)
  - Depends on: T20.002, T00.005, T11.001.
  - Accept: Known-answer metric tests, raw versus separately fitted calibration, group bootstrap, risk-coverage, false acceptance, P50/P95 and hard-hold precedence; no operational thresholds without evidence.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.

- [ ] **T20.005** — Run matched Tier 1 baseline and fine-tuning study (#113)
  - Depends on: T20.003, T20.004, T14.004.
  - Accept: Matched zero-shot and trained models, deterministic and conventional baselines, independently held-out data, revision-bound hardware and result receipts, negative outcomes retained.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.

- [ ] **T20.006** — Prepare credentialed dataset contracts and access gates (#113)
  - Depends on: T20.001, T14.001, T11.001.
  - Accept: Synthetic schemas only for MIMIC-IV-ED, TriageSim, MedNLI, i2b2/n2c2 and OpenDeID v2; no access, ingestion, transfer or release before separate source/institutional approval.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.

- [ ] **T20.007** — Qualify portable local decision-gate release bundle (#113)
  - Depends on: T20.005, T11.001.
  - Accept: Pinned weights/adapter, calibration, task schema, source and licence receipts, SBOM, digest verification, offline acceptance, expiry and rollback; GGUF only with verified decision semantics and redistribution rights.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.

- [ ] **T20.008** — Propose and qualify downstream receiving through existing owners (#113)
  - Depends on: T20.007.
  - Accept: Explicit user approval before any downstream write; map to rcagent DM02 and Track 13 receiving gates, independent consumer validation; default disabled; no clinical deployment.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
