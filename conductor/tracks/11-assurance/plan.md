# T11 — Safety, equity and model assurance

Issue [#12](https://github.com/edithatogo/Iatonoesis/issues/12). Stable task IDs; canonical [programme](../../../contracts/programme.v1.json). Cross-track prerequisites: T00 (#1), T17 (#18), T18 (#19), T19 (#20). Downstream consumers: T01 (#2), T02 (#3), T03 (#4), T04 (#5), T05 (#6), T06 (#7), T07 (#8), T08 (#9), T13 (#14), T15 (#16), T17 (#18), T18 (#19), T19 (#20). [Roadmap](../../roadmap.md).

- [ ] **T11.001** — Create hazard register and intended-use boundaries (#12)
  - Depends on: T00.002.
  - Accept: Explicit clinical responsibility, no live decisions, unsafe completion/under-triage controls.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T11.002** — Implement selective prediction and calibration protocol (#12)
  - Depends on: T11.001.
  - Accept: Reliability curves, risk–coverage, group/site error, confidence intervals; frozen calibration.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T11.003** — Test counterfactuals, missingness, OOD, prompt injection and leakage (#12)
  - Depends on: T11.002.
  - Accept: Source-bound outputs, explicit abstentions; holdout invariance and adversarial fixtures.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T11.004** — Assess rural, regional and underserved setting performance (#12)
  - Depends on: T11.003.
  - Accept: Predefined subgroup denominators and uncertainty; no invented demographic identity.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T11.005** — Verify privacy, supply chain, licensing and model/dataset provenance (#12)
  - Depends on: T11.004.
  - Accept: Hosted scans and actual receipts, rights ledger, no secrets or real records.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T11.006** — Define separate deployment and publication gates (#12)
  - Depends on: T11.005.
  - Accept: Scientific evidence, ethics, independent reference and institutional permissions remain unfulfilled until observed.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T11.007** — Cross-role assurance and transportability (#12)
  - Depends on: T11.004, T18.004, T17.001, T19.002.
  - Accept: Compare false feasibility, false closure, uncertainty, missingness and site shift; abstention and equity.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.

### B07-P calibration and paired cluster uncertainty (synthetic; not accepted)

[Versioned prediction contract](../../../contracts/b07-prediction.v0.2.0.json) and [synthetic assurance receipt](../../../results/benchmarks/b07-synthetic-assurance-v0.1.0.json). T04/T11.002/T14.002–.004: calibration-only adjustment, descriptive test slope/intercept, paired patient-cluster conditional bootstrap and explicit undefined comparisons. Local tests and preserved prior raw-output hash. No canonical task acceptance, clinical fit, external calls or cohort admission. Full-scale runtime, selective prediction, subgroup safeguards and institutional/privacy determination remain pending.

### B07-P patient-cluster conformal and selective prediction (synthetic; not accepted)

[Versioned contract](../../../contracts/b07-prediction.v0.3.0.json), [aggregate synthetic receipt](../../../results/benchmarks/b07-synthetic-selective-v0.1.0.json). T11.002/T04/T14: patient-max conformal nonconformity on raw development-only scores; group/encounter coverage, singleton error and abstention, confidence curves; no recalibrator/conformal label reuse. Coverage guarantee conditional on exchangeability, no clinical conclusion or task acceptance. Real cohort gates unchanged.

### B07-P subgroup assurance (synthetic; not accepted)

[Candidate contract v0.4.0](../../../contracts/b07-prediction.v0.4.0.json), [subgroup receipt](../../../results/benchmarks/b07-synthetic-subgroups-v0.1.0.json). T11.002/.004, T04 and T14: fixed panels; distinct patient/class support, all-or-nothing withholding, descriptive calibration and paired clustered uncertainty. Both original generated-fixture panels withheld; positive/negative controls pass. No actual subgroup release, clinical fit, disclosure guarantee or canonical acceptance. Independent real-data subgroup/precision/governance gates unchanged.
