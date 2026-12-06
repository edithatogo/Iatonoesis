# T11 — Safety, equity and model assurance

Issue [#12](https://github.com/edithatogo/Iatonoesis/issues/12). Stable task IDs; canonical [programme](../../../contracts/programme.v1.json). Cross-track prerequisites: T00 (#1), T17 (#18), T18 (#19), T19 (#20). Downstream consumers: T01 (#2), T02 (#3), T03 (#4), T04 (#5), T05 (#6), T06 (#7), T07 (#8), T08 (#9), T13 (#14), T15 (#16), T17 (#18), T18 (#19), T19 (#20). [Roadmap](../../roadmap.md).

- [x] **T11.001** — Create hazard register and intended-use boundaries (#12)
  - Depends on: T00.002.
  - Accept: Explicit clinical responsibility, no live decisions, unsafe completion/under-triage controls.
  - Evidence: [hazard design and intended-use register](hazard-register-20261206.md); exact reviewed revision `def8cdb0cd51a6c3ff6a74b54973bc1a07b17092`; 13 unique hazard domains, explicit responsibility and no-live-decision boundary, unsafe completion and under-triage controls. Design acceptance only, not clinical qualification.
- [x] **T11.002** — Implement selective prediction and calibration protocol (#12)
  - Depends on: T11.001.
  - Accept: Reliability curves, risk–coverage, group/site error, confidence intervals; frozen calibration.
  - Evidence: [Binary protocol](../../../research/methods/selective-binary-assurance-v0.1.0.md), [exclusive Choice](../../../research/methods/selective-choice-assurance-v0.1.0.md), [exact rational interval oracle](../../../research/methods/selective-interval-oracle-v0.1.0.md); received #122/#124, 22 new local tests, exact receipt revision `cf9618d35b487f8e9168b75ff9a39ebed836d796`. Accepted for bounded synthetic software/protocol only; no empirical clinical calibration or authority.
- [ ] **T11.003** — Test counterfactuals, missingness, OOD, prompt injection and leakage (#12)
  - Depends on: T11.002.
  - Accept: Source-bound outputs, explicit abstentions; holdout invariance and adversarial fixtures.
  - Evidence: [Frozen source and complete-attempt binding](../../../research/methods/selective-source-binding-v0.1.0.md); 17 local tests and exact source/test blobs; partial engineering only, actual model counterfactual/OOD/adversarial robustness remains held. [Executed B07 perturbation matrix](../../../research/methods/b07-counterfactual-matrix-v0.1.0.md): 513 constructed deterministic baseline attempts; negative results retained, including 117 false-assurance questions on quoted examples.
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

### B07-P receiving evidence and B07-J typed decision engineering (not accepted)

[Prediction v0.8.0](../../../contracts/b07-prediction.v0.8.0.json), [TabPFN v2 native receipt](../../../results/benchmarks/b07-synthetic-tabpfn-v2-v0.1.0.json): actual free CPU execution, verified weights-only, byte-identical repeats; all selected paired uncertainty intervals include zero. [B07-J contract](../../../contracts/b07-decision.v0.1.0.json) and [synthetic template control](../../../results/benchmarks/b07-j-template-control-v0.1.0.json): T04/T10/T11/T14, frozen 27 families/54 renderings, four native typed evidence-state questions, probability/usage validation, availability and unsupported assurance, joint rendering sensitivity. Five local tests passed. Native Liquid/Bison execution and model rights/custom-code/resource qualification remain pending; no clinical records, model calls, canonical task acceptance or clinical claim.

### B07 optional multi-cohort/outcome and OMOP extension (not accepted)

[Protocol](../../../research/protocols/b07-hospital-outcomes-omop-v0.1.0.md), [machine-readable contract](../../../contracts/b07-hospital-outcomes.v0.1.0.json). T11.002/.003/.004/.005/.007: task-specific calibration, group/source shift, missingness/ascertainment, sparse-cell safety and matched uncertainty. Diabetes positive/negative/unknown only with appropriate ascertainment; no negative inference from absent records or no secondary diagnosis. Rights/clinical gates unchanged. Canonical task states unchanged.

### B07-J d1-2B full snapshot verification and partial review (not accepted)

[Contract v0.4.0](../../../contracts/b07-decision.v0.4.0.json), [review](../../../research/runtime/b07-d1-2b-code-review-v0.1.0.md), [local receipt](../../../results/benchmarks/b07-d1-full-snapshot-engineering-v0.1.0.json). Exact 26 source Python blobs matched; targeted static risk review, not execution clearance. Tested offline full-payload verifier reuses pinned evidence and existing streaming digests, no import/execution, reports installed versions. Actual snapshot acquisition, dependency/rights/security and resource approval, isolated native one-case/full fixture execution remain open. No clinical data, hosted calls, paid compute or canonical acceptance.

### B07-J actual full Liquid snapshot integrity (not admitted)

[Decision contract v0.5.0](../../../contracts/b07-decision.v0.5.0.json), [actual integrity receipt](../../../results/benchmarks/b07-d1-full-snapshot-actual-v0.1.0.json). Explicit one-time execution draft [#110](https://github.com/edithatogo/Iatonoesis/pull/110), closed unmerged; run [47593261069](https://github.com/edithatogo/Iatonoesis/actions/runs/47593261069) passed with 36 members / 3,854,728,008 bytes; actual safetensors and tokenizer payloads match pinned SHA-256. Independently verified aggregate ZIP and JSON digest; no retained snapshot or model code import. Receiving main manual-only workflow unchanged. Native runtime packages absent on runner; fresh snapshot, package lock, security/isolation, applicable licence/use and resource qualification still required. No native inference, clinical fit or canonical acceptance.

### T11.001 hazard register preparation — 6 December

[Hazard design and intended-use boundaries](hazard-register-20261206.md), [machine-readable register](../../../contracts/research-hazards.v0.1.0.json). Explicit clinical responsibility, no live decisions, unsafe completion/under-triage controls, and eleven other risk domains; design only. T11.001 design acceptance is recorded in the canonical programme on this branch, subject to exact-head review and receiving integration. No empirically qualified control or residual-risk acceptance.

### T11.002 frozen binary calibration increment — 6 December

[Protocol and actual local verification](../../../research/methods/selective-binary-assurance-v0.1.0.md): prespecified calibration-only temperature grid, independent tuple/digest, scored reliability, complete attempted denominators, risk–coverage, group/site point summaries and conditional grouped bootstrap. Initial synthetic binary scope only; full hosted and receiving checks required. No canonical acceptance, clinical threshold or empirical control effectiveness.
