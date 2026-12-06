# T18 — Counterexamples, failure attribution and transportability

Issue [#19](https://github.com/edithatogo/Iatonoesis/issues/19). Stable task IDs; canonical [programme](../../../contracts/programme.v1.json). Cross-track prerequisites: T00 (#1), T11 (#12), T14 (#15). Downstream consumers: T09 (#10), T11 (#12). [Roadmap](../../roadmap.md).

- [x] **T18.001** — Finite-domain counterexample pilot (#19)
  - Depends on: T00.002, T00.003, T11.001.
  - Accept: Toy executable rules, exhaustive oracle, non-equivalent mutants, random/boundary/learned candidate selection at matched budget; exploratory not clinical evidence.
  - Evidence: [6 December hosted receiving replay](../../../research/results/T18.001-receiving-20261206.md), exact checkout `e6cee826778a56e0d7f02afb474440cceef1e977`, both historical raw outputs byte-identical; archive independently verified. Accepted for bounded synthetic exploratory pilot only, subject to protected integration; T18.002–.004 remain held.
- [ ] **T18.002** — Clinical-rule counterexample benchmark (#19)
  - Depends on: T18.001, T14.004, T00.006.
  - Accept: Rights-qualified CQL and synthetic cases; held-out rule/mutation families; independent oracle; distinct defects per budget and invalid cases.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T18.003** — System failure attribution (#19)
  - Depends on: T14.004, T00.006, T11.001.
  - Accept: Synthetic known mechanisms then qualified public reports; compare timelines and process mining; unsupported causal attribution; no culpability inference.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T18.004** — Transportability assessor (#19)
  - Depends on: T14.004, T00.006, T11.001.
  - Accept: Hold out environments, use PhysioNet only if site metadata verified; WILDS/FluSight alternative; estimate target performance vs statistical baseline.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.

## Exploratory pilot evidence (not accepted)

- [PR #26](https://github.com/edithatogo/Iatonoesis/pull/26), [protocol](../../../research/protocols/T18.001-counterexample-pilot.v0.1.0.md), [result and reproducibility receipt](../../../research/results/T18.001-exploratory-v0.1.0.md). Source/test blob identity verified against local execution. Eight-case budget; 36 held-out instances; boundary 83.93%, learned 80.09%, random 76.14%. Negative finding retained. T18.001 remains planned pending T00.002/003, T11.001 and hosted exact-head qualification. No clinical claim.
- [PR #28](https://github.com/edithatogo/Iatonoesis/pull/28) advances CQL and other source metadata; T18.002 requires compatible translator/runtime, actual byte and reference qualification.

- Follow-up [protocol](../../../research/protocols/T18.001-counterexample-followup.v0.2.0.md), [result receipt](../../../research/results/T18.001-exploratory-v0.2.0.md) and [summary](../../../results/exploratory/T18.001-followup-summary.v0.2.0.json). Six fresh held-out rule families, nine new transformations, 54 instances. Boundary/pairwise 97.92%, learned feedback/no-feedback 92.50% at eight tests; oracle ceiling 100%. Learned advantage at one/two tests is exploratory. No acceptance; preserve original result. Next independently freeze new families and compare under low test budgets with compute/resource accounting; CQL runtime and reference qualification separate. Hosted replay artifacts pending.

## 26 November measured-value and integration addendum (not accepted)

[Evidence ledger and next gates](../../research-evidence-20261126-measured.md). T18.002/.004: actual CQL runtime qualification #51 pending; #49 A/B not independently verified sites; separate external environment gate open. Canonical task acceptance unchanged.

## External validation and replication addendum (not accepted)

[Evidence ledger](../../research-evidence-20261126-external.md). T18.002 #61 two failed expanded compiler/runtime cases, 72/72 authored, qualification held. T18.004 #54 real state-disjoint later-season FluSight negative transfer result; no hospital or clinical acceptance. Canonical states unchanged.

## Frontier replication extension (not accepted)

[Role and dataset extension](../../../research/frontier-replication-extension.v0.1.0.md). T18.004: 2012 source replication candidate, A/B not sites and cross-source person overlap unknown; T18.002 #61 failure retained.

## Observation and simulation evidence (not accepted)

[Evidence addendum](../../research-evidence-20261126-observation-simulation.md). T18: CQL semantic failures and dependency retry, 2012 source overlap limitations, no verified independent hospital sites. Canonical task states unchanged.

### B07 optional multi-cohort/outcome and OMOP extension (not accepted)

[Protocol](../../../research/protocols/b07-hospital-outcomes-omop-v0.1.0.md), [machine-readable contract](../../../contracts/b07-hospital-outcomes.v0.1.0.json). T18.004: end-stage independent source-family holdout matrix, local vs frozen transfer vs separately fitted recalibration/adaptation and eligible pooled/hierarchical models; matched target test, source-aware uncertainty and negative results. Aggregate/federated comparison when central pooling not permitted; no unqualified pooling or leaderboard across different estimands. Canonical task states unchanged.

### B07 OMOP preflight receiving boundary (not accepted)

[Contract v0.2.0](../../../contracts/b07-hospital-outcomes.v0.2.0.json) adds source-preserving analytical projection and selected native demo checks. RD27 remains MIMIC family interoperability only; no independent external source or harmonised labels admitted. T18.004 pooling and transportability gate unchanged.

### B07-X matched source-family holdout engineering (not accepted)

[Contract v0.3.0](../../../contracts/b07-hospital-outcomes.v0.3.0.json), [synthetic comparison receipt](../../../results/benchmarks/b07-x-synthetic-comparison-v0.1.0.json). T18.004/T14.002–.004: distinct generated source families and task signatures, equal development group/row budgets, source-local/single-source transfer/leave-one-family-out pooling, additional target calibration budget separately tracked, source-wise and macro metrics, conditional paired uncertainty and subgroup withholding. Four isolated local tests passed; repeat output hash identical. No real cohort pooling, clinical admission or task acceptance. Existing manual UCI/RD27 audit remains pending dispatch; reuse rather than duplicate. Next qualify actual sources and sample/endpoint support before adapting synthetic design; partial pooling and scalable learned arms remain optional.

### B07-X fixed source-intercept partial pooling (synthetic; not accepted)

[Versioned contract](../../../contracts/b07-hospital-outcomes.v0.4.0.json), [aggregate receipt](../../../results/benchmarks/b07-x-partial-pooling-v0.1.0.json). T18.004/T14.002–.004: matched total training budgets, mixed complete vs penalised source-specific intercepts on identical development rows and encoder, target-label allocation explicit. Target-informed mixed arms separate from frozen external transfer; all use same untouched target test, no calibration labels. Three local tests passed (98% coverage), repeated output byte-identical. Retain negative findings and conditional uncertainty. Real-source qualification and manual dispatch unchanged; no clinical admission, pooling or canonical acceptance. Fixed shrinkage deliberately avoids full hierarchical framework until supported by admitted independent sources.

### B07 actual public-source audit receiving evidence (not admitted)

[Contract v0.5.0](../../../contracts/b07-hospital-outcomes.v0.5.0.json), [exact aggregate receipt](../../../results/benchmarks/b07-omop-source-audit-v0.1.0.json), [RD27 v0.2.0](../../../datasets/qualification/b07-rd27.v0.2.0.json), [Hugging Face receipt](https://huggingface.co/datasets/edithatogo/iatonoesis-readmission-sources/blob/45cedba366229c98695e36ca7490e61a04228202/qualification/b07-omop-source-audit-v0.1.0.json). Owner-requested one-time source qualification used an execution-only draft [#108](https://github.com/edithatogo/Iatonoesis/pull/108), fixed branch/base, PR-opened event and two bounded jobs with unchanged audit script; closed unmerged. Main workflow remains manual-only. Run [47592577372](https://github.com/edithatogo/Iatonoesis/actions/runs/47592577372) succeeded for both sources; downloaded both aggregate ZIPs and independently matched SHA-256. UCI original bytes matched, 101,766 encounters / 71,518 patient groups, 94,639 eligible recorded <30-day readmissions, 97,062 eligible for each of the four optional candidate outcomes. Explicitly absent dates and zero mapped standard concepts. RD27 native 5.3.1, 100 persons, 852 visits, 100 observation periods, 16,441 condition records; five selected tables verified, audited key/link/date counts zero. Retain CDM-version-specific migration, vocabulary and task-label gates; demo is not independent validation. No raw records or scientific/clinical fit, pooling, canonical task acceptance or new recurring acquisition trigger.
