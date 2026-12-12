# T00 — Research infrastructure

Issue [#1](https://github.com/edithatogo/Iatonoesis/issues/1). Stable task IDs; canonical [programme](../../../contracts/programme.v1.json). Cross-track prerequisites: none. Downstream consumers: T01 (#2), T02 (#3), T03 (#4), T04 (#5), T05 (#6), T06 (#7), T07 (#8), T08 (#9), T09 (#10), T10 (#11), T11 (#12), T12 (#13), T13 (#14), T14 (#15), T15 (#16), T16 (#17), T17 (#18), T18 (#19), T19 (#20), T20 (#113). [Roadmap](../../roadmap.md).

- [x] **T00.001** — Reconcile starter, gitlink, community policy and solo-maintainer settings (#1)
  - Depends on: none.
  - Accept: Verify exact gitlink, provider status, actual protected checks, audit receipt; record unobserved settings.
  - Evidence: [6 December reconciliation](evidence-reconciliation-20261206.md), `2a792fbdd23f7ad41366f2ed6d999c5df2d1e51c`; bounded repository and provider-status reconciliation; unobserved controls retained.
- [x] **T00.002** — Define experiment/data/result contracts and validation (#1)
  - Depends on: T00.001.
  - Accept: Schema rejects missing provenance, unknown state, inconsistent metric denominator and leakage.
  - Evidence: [6 December reconciliation](evidence-reconciliation-20261206.md), `2a792fbdd23f7ad41366f2ed6d999c5df2d1e51c`; 12 executed run-contract tests; structural schema only.
- [x] **T00.003** — Build deterministic run harness and synthetic dataset manifest (#1)
  - Depends on: T00.002.
  - Accept: Two same-seed runs produce identical canonical outputs; record hash, runtime, failures.
  - Evidence: [two-run receipt](runner-replay-20261206.md), `a60ec2c47b894f85b577cdbf7d6fbdb68e0cf9f7`; same seed and identical prediction/failure hashes, observed elapsed times, explicit failure and unavailable arms.
- [ ] **T00.004** — Freeze calibration/development/test partitions and rights ledger (#1)
  - Depends on: T00.003.
  - Accept: Independent holdouts, site/temporal split where appropriate; no protected data in Git.
  - Evidence: [Synthetic freeze](partition-freeze-20261206.md), #120 received; external independent reference and rights held. [Article rights pilot and independent reference pathway](../../../datasets/qualification/t20-medhallu-independent-reference-protocol-v0.1.0.md); no reference or source admission. [Expanded metadata screen](../../../datasets/qualification/t20-medhallu-rights-screen-v0.2.0.md); 17 explicit CC BY leads, no admission.
- [x] **T00.005** — Implement common metrics and confidence intervals (#1)
  - Depends on: T00.003.
  - Accept: Known analytic fixtures, denominator/abstention tests and seeded bootstrap; differential reference.
  - Evidence: [6 December engineering gate reconciliation](../../decisions/20261206-t20-engineering-and-scientific-gates.md); fresh 94 focused /129 total local regression tests, exact differential receipt and rational interval oracle; accepted for bounded common metric software only.
- [ ] **T00.006** — Qualify CPU-first model adapter and optional HF runtime (#1)
  - Depends on: T00.005.
  - Accept: Exact model revision, licence, memory/latency budget, offline fail-closed; no default network.
  - Evidence: [B07 runtime and explicit-dispatch reconciliation](b07-runtime-reconciliation-20261206.md); partial, historical CPU results and opt-in workflow correction; exact resource and isolation qualification remain open.
- [ ] **T00.007** — Enable CI, one-command assurance, results storage and issue reconciliation (#1)
  - Depends on: T00.006, T00.004.
  - Accept: Required hosted checks, exact-head receipt and bidirectional plan/issue check; no false success on skip.
  - Evidence: [Versioned experiment evidence](../../../contracts/experiment-evidence.v0.1.0.md): partial content-addressed input/pipeline/output capture, synthetic bundle retention and generated views; original T00.004/.006 prerequisites and full T00.007 acceptance remain held.

## 26 November measured-value and integration addendum (not accepted)

[Evidence ledger and next gates](../../research-evidence-20261126-measured.md). T00.001/.002/.005/.006/.007: central registration, coverage remediation, typed envelope #47, exact-head and protection gates. Canonical task acceptance unchanged.

## External validation and replication addendum (not accepted)

[Evidence ledger](../../research-evidence-20261126-external.md). T00.001/.007: #40/#52 qualified and merged, #54/#56/#57 actual hosted gates passed; main protection still administratively blocked. Canonical states unchanged.

## Observation and simulation evidence (not accepted)

[Evidence addendum](../../research-evidence-20261126-observation-simulation.md). T00: exact-head #63/#71 and receiving-main checks, administrative protection still unconfigured. Canonical task states unchanged.

## 6 December evidence reconciliation

[Exact audit and execution receipts](evidence-reconciliation-20261206.md): T00.001 and .002 accepted for their stated engineering scope. T00.003–.007 remain open. This is not model, dataset or clinical qualification. Historical administrative blocks are retained above as historical observations, not current state.

## T00.003 replay follow-up — 6 December

[Execution receipt](runner-replay-20261206.md) accepts the existing runner for bounded synthetic repeatability. T00.004–.007 remain open; no native model or clinical acceptance.

## T00.004 synthetic freeze follow-up — 6 December

[Partition freeze and rights-ledger increment](partition-freeze-20261206.md): tested synthetic payload/ledger binding, disjoint groups, temporal separation and explicit non-confirmatory scope. External reference/rights admission still held; no canonical acceptance or dependency bypass.

## Independent engineering dispatch amendment

[Gate reconciliation](../../decisions/20261206-t20-engineering-and-scientific-gates.md): T00.005 proposed accepted for bounded metric software after T00.003; T00.004 remains open, T00.007 retains it explicitly. T00.006 now dependency-ready for adapter engineering; actual native execution remains separately gated.
