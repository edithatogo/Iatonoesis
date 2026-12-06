# T10 — Emerging models and literature discovery

Issue [#11](https://github.com/edithatogo/Iatonoesis/issues/11). Stable task IDs; canonical [programme](../../../contracts/programme.v1.json). Cross-track prerequisites: T00 (#1). Downstream consumers: T13 (#14), T14 (#15). [Roadmap](../../roadmap.md).

- [ ] **T10.001** — Freeze systematic search protocol and taxonomy (#11)
  - Depends on: T00.002.
  - Accept: Record databases, dates, search strings, inclusion/exclusion, PRISMA-style counts and deduplication.
  - Evidence: [Search protocol and bounded PubMed pilot](../../../literature/search-protocol-v0.1.0.md), #121 received; no screening or full taxonomy search. [v0.2 retrieval and prospective role-query freeze](../../../literature/search-protocol-v0.2.0.md): all 84 selective-prediction records, one DOI collision group, 22 role queries frozen but not executed; no task acceptance. [First screening batch](../../../literature/search-screening-v0.3.0.md): 10/84 title/abstract screens, ten full-text candidates; no full text or independent screening, no acceptance.
- [ ] **T10.002** — Extract author-proposed roles from LeCun and COLING review (#11)
  - Depends on: T10.001.
  - Accept: Verify primary source, exact inputs/outputs, built versus proposed and model versus prompted role.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T10.003** — Map new model families (world models, planners, simulators, uncertainty, causal) (#11)
  - Depends on: T10.002.
  - Accept: Record revision, licence, architecture, model artifact and evidence; no claimed exhaustiveness.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T10.004** — Select one meaningfully distinct role for small experiment (#11)
  - Depends on: T10.003.
  - Accept: Define labelled output, comparator, error, bounded task and falsifiable outcome before inference.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T10.005** — Maintain documented uses and exactly labelled original hypotheses (#11)
  - Depends on: T10.004.
  - Accept: Primary-source claim links, contradictory and negative results, missing coverage.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T10.006** — Qualify 22-role taxonomy and primary precedents (#11)
  - Depends on: T10.003.
  - Accept: Verify citations and author proposals, learned prototypes, prompted/deterministic implementations; role boundaries and no first-ever claim.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.

## 26 November measured-value and integration addendum (not accepted)

[Evidence ledger and next gates](../../research-evidence-20261126-measured.md). T10.003/.004/.005: registry #43, neural/hybrid findings #44, SciFact #50 and still-pending six-frame independent comparisons. Canonical task acceptance unchanged.

## External validation and replication addendum (not accepted)

[Evidence ledger](../../research-evidence-20261126-external.md). #61 actual SmolLM2 six-frame cross on 24 external formal cases; second model initially blocked, licence-bearing pin corrected before inference; no clinical admission. Canonical states unchanged.

## Frontier replication extension (not accepted)

[Role and dataset extension](../../../research/frontier-replication-extension.v0.1.0.md). T10.003–.006: structured new method variants X01–X05 and primary precedents; existing roles preserved; actual frontier inference remains gated.

## Observation and simulation evidence (not accepted)

[Evidence addendum](../../research-evidence-20261126-observation-simulation.md). T10: six framing results preserved, independently admitted biomedical cross still held; source qualification #66 and concurrent ontology #67. Canonical task states unchanged.

### B07-P CatBoost CPU challenger (synthetic; not accepted)

[Candidate contract v0.5.0](../../../contracts/b07-prediction.v0.5.0.json), [native local receipt](../../../results/benchmarks/b07-synthetic-catboost-v0.1.0.json). T04/T10/T14: actual pinned local CatBoost native synthetic run, matched field views, fixed parameters, paired grouped comparisons and repeated output identity. Optional isolated free-runner qualification pending; no core dependency change, clinical fit, scientific superiority, rights admission or canonical task acceptance. Next TabICL/TabPFN and dedicated local model qualification; keep actual source gate blocked.

### B07-P TabICLv2 CPU and TabPFN candidate rights (not accepted)

[Versioned candidate contract v0.6.0](../../../contracts/b07-prediction.v0.6.0.json); [adapter receipt](../../../results/benchmarks/b07-tabicl-adapter-v0.1.0.json). T04/T10/T14: CatBoost hosted CPU receipt reconciled, TabICLv2 author checkpoint/version/hash and weights-only source pinned, eight isolated adapter tests passed; native workflow pending. TabPFN v3.5 Fast explicitly rights-gated; v2 separate attribution-licensed candidate. No clinical fit, checkpoint redistribution, hosted AI calls, canonical task acceptance or scientific superiority. Preserve unavailable arms and qualify actual runtime before comparison.

### B07-P TabPFN v2 CPU comparator (candidate, not accepted)

[Contract v0.7.0](../../../contracts/b07-prediction.v0.7.0.json); [adapter receipt](../../../results/benchmarks/b07-tabpfn-v2-adapter-v0.1.0.json). T04/T10/T14: reconcile TabICLv2 native repeatability, pin distinct v2 model and code/weight licence, reuse dense development-only encoding, metrics and repeatability; weights-only loading and reject unsafe globals. Seven isolated adapter tests passed, native workflow pending. Preserve failures without unsafe fallback. No v3.5 licence acceptance/download, model redistribution, clinical fit or canonical acceptance.

### B07-P receiving evidence and B07-J typed decision engineering (not accepted)

[Prediction v0.8.0](../../../contracts/b07-prediction.v0.8.0.json), [TabPFN v2 native receipt](../../../results/benchmarks/b07-synthetic-tabpfn-v2-v0.1.0.json): actual free CPU execution, verified weights-only, byte-identical repeats; all selected paired uncertainty intervals include zero. [B07-J contract](../../../contracts/b07-decision.v0.1.0.json) and [synthetic template control](../../../results/benchmarks/b07-j-template-control-v0.1.0.json): T04/T10/T11/T14, frozen 27 families/54 renderings, four native typed evidence-state questions, probability/usage validation, availability and unsupported assurance, joint rendering sensitivity. Five local tests passed. Native Liquid/Bison execution and model rights/custom-code/resource qualification remain pending; no clinical records, model calls, canonical task acceptance or clinical claim.

### B07-J native request/replay and source preflight (not accepted)

[Contract v0.2.0](../../../contracts/b07-decision.v0.2.0.json), [local receipt](../../../results/benchmarks/b07-j-transport-preflight-v0.1.0.json). One offline path for Liquid d1.3-ultra and Bison 1, exact fixture/ordered request hashes, unverified saved response replay, no live HTTP. Pinned Liquid d1-2B metadata manifest and bounded raw-pointer workflow; execution blocked pending complete rights/custom-code/dependency/weight/resource qualification. Five isolated local tests passed. No inference, patient records, canonical task acceptance or new core dependency.

### B07-J d1-2B full snapshot verification and partial review (not accepted)

[Contract v0.4.0](../../../contracts/b07-decision.v0.4.0.json), [review](../../../research/runtime/b07-d1-2b-code-review-v0.1.0.md), [local receipt](../../../results/benchmarks/b07-d1-full-snapshot-engineering-v0.1.0.json). Exact 26 source Python blobs matched; targeted static risk review, not execution clearance. Tested offline full-payload verifier reuses pinned evidence and existing streaming digests, no import/execution, reports installed versions. Actual snapshot acquisition, dependency/rights/security and resource approval, isolated native one-case/full fixture execution remain open. No clinical data, hosted calls, paid compute or canonical acceptance.

### B07-J actual full Liquid snapshot integrity (not admitted)

[Decision contract v0.5.0](../../../contracts/b07-decision.v0.5.0.json), [actual integrity receipt](../../../results/benchmarks/b07-d1-full-snapshot-actual-v0.1.0.json). Explicit one-time execution draft [#110](https://github.com/edithatogo/Iatonoesis/pull/110), closed unmerged; run [47593261069](https://github.com/edithatogo/Iatonoesis/actions/runs/47593261069) passed with 36 members / 3,854,728,008 bytes; actual safetensors and tokenizer payloads match pinned SHA-256. Independently verified aggregate ZIP and JSON digest; no retained snapshot or model code import. Receiving main manual-only workflow unchanged. Native runtime packages absent on runner; fresh snapshot, package lock, security/isolation, applicable licence/use and resource qualification still required. No native inference, clinical fit or canonical acceptance.

### T10.001 search protocol and bounded pilot — 6 December

[Prospective search protocol](../../../literature/search-protocol-v0.1.0.md) and [actual PubMed first-page receipt](../../../literature/search-pilot-20261206.json). Exact query/date/filter and retrieval/dedup counts retained, screening and full taxonomy search remain open. No canonical acceptance or source/model qualification.
