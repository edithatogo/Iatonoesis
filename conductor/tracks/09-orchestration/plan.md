# T09 — Integrated multi-model workflows

Issue [#10](https://github.com/edithatogo/Iatonoesis/issues/10). Stable task IDs; canonical [programme](../../../contracts/programme.v1.json). Cross-track prerequisites: T00 (#1), T01 (#2), T02 (#3), T03 (#4), T04 (#5), T05 (#6), T06 (#7), T07 (#8), T08 (#9), T15 (#16), T17 (#18), T18 (#19), T19 (#20). Downstream consumers: T13 (#14). [Roadmap](../../roadmap.md).

- [x] **T09.001** — Specify component interfaces and abstention propagation (#10)
  - Depends on: T00.002.
  - Accept: Versioned input/output schemas and rejected incompatible versions.
  - Evidence: [Versioned component exchange and hosted receipt](../../../contracts/component-exchange.v0.1.0.md), `4703136fa16d342e5cebca11f8efb3b35ba80a50`; 44 local tests, 69/69 statements, hosted 734 passed/6 skipped. Accepted for bounded structural interface only, subject to protected integration; T09.002–.007 still held.
- [ ] **T09.002** — Replay regional referral and transfer workflow (A) (#10)
  - Depends on: T09.001, T01.005, T02.005, T03.005, T04.005, T05.005, T06.005, T08.005.
  - Accept: Reference and corrupted upstream inputs, per-component replacements, appropriate destination, time and unresolved obligations.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T09.003** — Replay clinical governance and learning workflow (B) (#10)
  - Depends on: T09.002, T07.005.
  - Accept: Conventional audit/process mining versus hybrid; actionable findings per reviewer hour, false alerts.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T09.004** — Run fixed-pool and factorial ablations across both workflows (#10)
  - Depends on: T09.003.
  - Accept: Report standalone versus pipeline performance, interactions, paired uncertainty and costs.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T09.005** — Simulate rural disruption, missing data and connectivity failure (#10)
  - Depends on: T09.004.
  - Accept: Unsafe route, false closure and recovery tests; no live action.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T09.006** — Qualify external adapters to standards_check and CareOps (#10)
  - Depends on: T09.005.
  - Accept: Exact pinned consumer fixtures, ownership, rollback and no copied business logic.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T09.007** — Compare extended specialist compositions (#10)
  - Depends on: T09.004, T15.001, T15.003, T17.001, T18.002, T18.003, T19.002.
  - Accept: State, affordance, recoverability, commitment, counterexamples and attribution substitutions; component ablations and simulated workflow outcomes.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
