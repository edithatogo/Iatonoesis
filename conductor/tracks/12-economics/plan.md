# T12 — Health economics and implementation science

Issue [#13](https://github.com/edithatogo/Iatonoesis/issues/13). Stable task IDs; canonical [programme](../../../contracts/programme.v1.json). Cross-track prerequisites: T00 (#1), T16 (#17), T17 (#18). Downstream consumers: T13 (#14), T14 (#15). [Roadmap](../../roadmap.md).

- [x] **T12.001** — Create resource-use instrument (#13)
  - Depends on: T00.002.
  - Accept: Measure clinician/administrator time, cost, compute, verification burden and transport separately.
  - Evidence: [Resource-use instrument and actual synthetic compute receipt](../../../research/methods/resource-use-instrument-v0.1.0.md), `68f331f84ee147b41a43260b42013ae0a5bf82fb`; 17 local tests, 69/69 statements, 54 measured template and 54 unavailable specialist cases. Accepted only for bounded engineering after protected integration; no human measurement or health-economic benefit inferred.
- [x] **T12.002** — Specify cost-consequence and workload scenarios (#13)
  - Depends on: T12.001.
  - Accept: Conventional vs assisted workflow, uncertainty and sensitivity; simulated effects labelled.
  - Evidence: [Paired synthetic cost-consequence protocol and actual sensitivity receipt](../../../research/methods/workflow-cost-consequence-v0.1.0.md), `c9dfdfbaaf9c521953a5e7977ed7dcda66da10c5`; 18 tests and 53/53 statements, deterministic 45-scenario grid. Bounded scenario/software acceptance only; no clinical or workforce outcome inference.
- [ ] **T12.003** — Model rural workload, connectivity and capability constraints (#13)
  - Depends on: T12.002.
  - Accept: Scenario sensitivity, patient travel and staffing dependencies; no real service claims.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T12.004** — Develop prospective implementation and health-economic protocol (#13)
  - Depends on: T12.003.
  - Accept: Define perspective, horizon, equity, workflow acceptance and external governance gates.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T12.005** — Cross-role resource and decision utility synthesis (#13)
  - Depends on: T12.003, T16.001, T17.001, T17.003.
  - Accept: Matched-budget acquisition, feasibility and optimisation; separate proxy outcomes from clinical outcomes.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.

## Published workflow time sensitivity (not accepted)

[T12/T16 observation bundle resource-use protocol](../../../research/protocols/T12-bundled-observation-costs-v0.1.0.md), [aggregate receipt](../../../results/benchmarks/physionet-bundle-cost-v0.1.0.json). T12.001 draft prospective resource-use instrument and T12.002 counterfactual arithmetic-mean bundle-time analysis consuming exact #57 receipt. Forced acquisition worsened descriptive MSE; stop improves only 0.05742 squared bpm over none, 132–252 of 252 cases may trigger a bundle. Whole set timing is not marginal measurement time; HR may be collected directly. T12.003/.004 local timing, travel, staffing, governance remain open; T12.005 synthesis remains held. No task acceptance.

### B07 optional multi-cohort/outcome and OMOP extension (not accepted)

[Protocol](../../../research/protocols/b07-hospital-outcomes-omop-v0.1.0.md), [machine-readable contract](../../../contracts/b07-hospital-outcomes.v0.1.0.json). T12.001/.002/.005: optional LOS, utilisation, expenditure and resource outcomes; harmonise currency, price year and perspective, separate charges from costs and observed utilisation from causal benefit. Independent intervention evidence required for policy or economic benefit claims. Canonical task states unchanged.

## 6 December instrument reconciliation

[Versioned measurement instrument](../../../research/methods/resource-use-instrument-v0.1.0.md) implements the bounded synthetic capture missing from the historical prospective draft above. T12.001 accepted for software/instrument only; actual local time-and-motion and service/resource/transport studies remain held. T12.002 becomes dependency-ready; T14.003 retains T14.002 and T00.005. Preserve the previous post-hoc whole-bundle receipt and its limits.

## Matched-workflow sensitivity reconciliation

T12.002 proposes bounded acceptance using the received T12.001 instrument: all cases reviewed, hard holds retained, fallback and shared setup costs included, authored sensitivity assumptions and no clinical equivalence. See [actual receipt](../../../results/benchmarks/workflow-cost-sensitivity-v0.1.0.json). T12.003 becomes dependency-ready after integration; real local capacity and transport measurements remain held.
