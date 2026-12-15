# T14 — Public data, reference standards and comparative benchmark

Issue [#15](https://github.com/edithatogo/Iatonoesis/issues/15). Stable task IDs; canonical [programme](../../../contracts/programme.v1.json). Cross-track prerequisites: T00 (#1), T10 (#11), T12 (#13). Downstream consumers: T01 (#2), T02 (#3), T03 (#4), T04 (#5), T05 (#6), T06 (#7), T07 (#8), T08 (#9), T13 (#14), T15 (#16), T16 (#17), T17 (#18), T18 (#19), T19 (#20). [Roadmap](../../roadmap.md).

- [ ] **T14.001** — Dataset inventory and acquisition qualification (#15)
  - Depends on: T00.002, T10.001.
  - Accept: Source version, rights, access, schema, grain, missingness, provenance and SHA-256; no restricted redistribution.
  - Evidence: [Article rights pilot and independent reference pathway](../../../datasets/qualification/t20-medhallu-independent-reference-protocol-v0.1.0.md); partial, no source admission. [Expanded metadata screen](../../../datasets/qualification/t20-medhallu-rights-screen-v0.2.0.md); 17 explicit CC BY leads, no admission.
- [ ] **T14.002** — Task, reference and grouped split contracts (#15)
  - Depends on: T14.001, T00.004.
  - Accept: Freeze independent reference and grouped holdouts; audit patient, site, time, document and rule-family leakage.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T14.003** — Matched-resource comparison (#15)
  - Depends on: T14.002, T00.005, T12.001.
  - Accept: Human reference only if approved, deterministic/statistical, prompted generalist, dedicated learned, hybrid; matched inputs, budgets, paired effects.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T14.004** — Run and release contracts (#15)
  - Depends on: T14.003, T00.003.
  - Accept: Record exact revision, dataset/model hashes, configuration, seeds, costs, raw outputs, failed/unavailable arms and claim boundary.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.

## Comparative benchmark crosswalk

- T14.001: [B01–B16 register](../../../contracts/benchmark-candidates.v1.json) and [TrialGPT qualification](../../../datasets/qualification/trialgpt.v0.1.0.md); preserve separate R-role candidates in [dataset register](../../../datasets/registry.md).
- T14.002: group and freeze case/trial splits before testing; verify references and contamination.
- T14.003: paired conventional and learned comparisons across two placements per core family; baseline first, no presumption that learned improves performance.
- T14.004: retain exact run receipts, failed arms and release gates. [Design](../../../research/comparative-study.md); publication T13.003/T13.007 (#14). No acceptance yet.

## 26 November measured-value and integration addendum (not accepted)

[Evidence ledger and next gates](../../research-evidence-20261126-measured.md). T14.001–.004: #45 candidate freeze, #49 measured-value source/reference/metric receipts, PubTables image/word and independent admission still open. Canonical task acceptance unchanged.

## External validation and replication addendum (not accepted)

[Evidence ledger](../../research-evidence-20261126-external.md). #56 actual PubTables pairing acquired and replayed; #45 TrialGPT author model-assisted references and training flag still block independent admission; #54/#57 aggregate external/replication receipts; #61 explicit unsupported states. Canonical states unchanged.

## Frontier replication extension (not accepted)

[Role and dataset extension](../../../research/frontier-replication-extension.v0.1.0.md). T14.001–.004: six additional/extended candidate sources XD01–XD06; PhysioNet 2012 bounded full A/B acquisition and partition receipt, no clinical admission.

## Observation and simulation evidence (not accepted)

[Evidence addendum](../../research-evidence-20261126-observation-simulation.md). T14: 2012 duplicate-component quarantine and pinned aggregate result; PubMedQA/BioRED source audit, EBM expansion and biomedical admission unresolved. Canonical task states unchanged.

## B07 diabetes readmission demonstrator (not accepted)

[Protocol and source receipt](../../../research/protocols/b07-diabetes-readmission-v0.1.0.md); T14.001–.004. [Pinned UCI mirror](https://huggingface.co/datasets/edithatogo/uci-diabetes-130-us-hospitals/tree/3fb7f71669f644b0e6bbd2a8069517e0c373c4bf) and [25-record catalogue](https://huggingface.co/datasets/edithatogo/iatonoesis-readmission-sources/tree/a92bd454bb4f8b6e03619e098a4e92412df753d8) are metadata-level receipts, not newly byte-verified or admitted. Patient-grouped split and decision-time contract before evaluation; no clinical records in Git or public artifacts. Restricted sources are pointers only.

### B07 source-dictionary and eligibility audit (candidate)

- T14.001–.002 / #15: independent UCI archive hash comparison, mapping-based candidate cohort, conservative admission/discharge feature allowlists, unknown vs not-measured handling and grouped collision audit. See [B07 protocol](../../../research/protocols/b07-diabetes-readmission-v0.1.0.md). No canonical task acceptance, institutional authorization, frozen evaluation split or fitted model claimed.

#### Official-source execution receipt (candidate only)

[Aggregate receipt](../../../results/benchmarks/b07-official-cohort-audit-v0.1.0.json) (workflow [47492197141](https://github.com/edithatogo/Iatonoesis/actions/runs/47492197141), artifact 15920816934, SHA-256 independently matched). The publisher ZIP matches the mirror digest exactly; dictionary validation passed. Candidate 94,639 encounters, 67,308 patient groups, zero overlap; 212 candidate-feature signatures cross partitions. No canonical task acceptance, evaluation split freeze, model fit or institutional authorization. Next: prespecify encoding and duplicate-signature sensitivity, complete institutional determination and freeze cohort/reference before real fit.

#### B07-P candidate method and synthetic receipt

[Prediction contract](../../../contracts/b07-prediction.v0.1.0.json) and [synthetic smoke receipt](../../../results/benchmarks/b07-synthetic-baseline-v0.1.0.json). T14.002–.004: development-only encoding; prevalence/admission/discharge L2-logistic matched synthetic evaluation; no real model fit, admitted cohort, canonical acceptance or independent clinical reference. Grouped uncertainty and separate institutional determination remain gates.

### B07-P calibration and paired cluster uncertainty (synthetic; not accepted)

[Versioned prediction contract](../../../contracts/b07-prediction.v0.2.0.json) and [synthetic assurance receipt](../../../results/benchmarks/b07-synthetic-assurance-v0.1.0.json). T04/T11.002/T14.002–.004: calibration-only adjustment, descriptive test slope/intercept, paired patient-cluster conditional bootstrap and explicit undefined comparisons. Local tests and preserved prior raw-output hash. No canonical task acceptance, clinical fit, external calls or cohort admission. Full-scale runtime, selective prediction, subgroup safeguards and institutional/privacy determination remain pending.

### B07-P patient-cluster conformal and selective prediction (synthetic; not accepted)

[Versioned contract](../../../contracts/b07-prediction.v0.3.0.json), [aggregate synthetic receipt](../../../results/benchmarks/b07-synthetic-selective-v0.1.0.json). T11.002/T04/T14: patient-max conformal nonconformity on raw development-only scores; group/encounter coverage, singleton error and abstention, confidence curves; no recalibrator/conformal label reuse. Coverage guarantee conditional on exchangeability, no clinical conclusion or task acceptance. Real cohort gates unchanged.

### B07-P subgroup assurance (synthetic; not accepted)

[Candidate contract v0.4.0](../../../contracts/b07-prediction.v0.4.0.json), [subgroup receipt](../../../results/benchmarks/b07-synthetic-subgroups-v0.1.0.json). T11.002/.004, T04 and T14: fixed panels; distinct patient/class support, all-or-nothing withholding, descriptive calibration and paired clustered uncertainty. Both original generated-fixture panels withheld; positive/negative controls pass. No actual subgroup release, clinical fit, disclosure guarantee or canonical acceptance. Independent real-data subgroup/precision/governance gates unchanged.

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

### B07 RD02 independent source qualification (not accepted)

[RD02 candidate qualification](../../../datasets/qualification/b07-rd02.v0.1.0.json): verify two exact public-source files and workbook structure on bounded free CPU workflow; no raw artifact, clinical inference or endpoint equivalence. Six local tests pass, actual source workflow pending. Source licence does not substitute for privacy or institutional review. No canonical acceptance.

#### RD02 receiving evidence and opt-in acquisition

[Source qualification receipt](../../../datasets/qualification/b07-rd02.v0.1.0.json): exact original files matched publisher MD5, independently retained SHA-256 and aggregate workbook dimensions. [Hugging Face catalogue receipt](https://huggingface.co/datasets/edithatogo/iatonoesis-readmission-sources/blob/161976a19029fd62f5ab93092d9bdcf51c6b72c3/qualification/rd02-source-audit-v0.1.0.json). The initial PR run is preserved; future RD02 and Liquid source downloads require explicit workflow dispatch. No raw records retained, no implied cohort count from sheet rows, clinical admission or canonical acceptance.

### B07 optional multi-cohort/outcome and OMOP extension (not accepted)

[Protocol](../../../research/protocols/b07-hospital-outcomes-omop-v0.1.0.md), [machine-readable contract](../../../contracts/b07-hospital-outcomes.v0.1.0.json). T14.001–.004: source matrix covers 27 catalogue records; qualify individual source/rights, native OMOP 5.5 or common 5.4-compatible projection, mapping/vocabulary and time precision, task-specific denominator and outcome sufficiency, split/provenance. First reuse MIMIC OMOP demo; SPARCS and MEPS projections; no invented identities/dates or forced pool. Optional unavailable endpoints do not block original B07. Canonical task states unchanged.

### B07 source projection and OMOP demo subset audit (not accepted)

[Contract v0.2.0](../../../contracts/b07-hospital-outcomes.v0.2.0.json), [engineering receipt](../../../results/benchmarks/b07-omop-projection-engineering-v0.1.0.json), [RD27 qualification](../../../datasets/qualification/b07-rd27.v0.1.0.json). T14.001–.004: internal UCI projection retains original grouped splits, source code/unknown/date semantics and separate endpoint eligibility; manual aggregate-only UCI/RD27 integrity and limited relational/date checks. 17 local synthetic tests passed; actual source dispatch, vocabulary mapping and complete CDM/task qualification pending. No canonical acceptance.

### B07-X matched source-family holdout engineering (not accepted)

[Contract v0.3.0](../../../contracts/b07-hospital-outcomes.v0.3.0.json), [synthetic comparison receipt](../../../results/benchmarks/b07-x-synthetic-comparison-v0.1.0.json). T18.004/T14.002–.004: distinct generated source families and task signatures, equal development group/row budgets, source-local/single-source transfer/leave-one-family-out pooling, additional target calibration budget separately tracked, source-wise and macro metrics, conditional paired uncertainty and subgroup withholding. Four isolated local tests passed; repeat output hash identical. No real cohort pooling, clinical admission or task acceptance. Existing manual UCI/RD27 audit remains pending dispatch; reuse rather than duplicate. Next qualify actual sources and sample/endpoint support before adapting synthetic design; partial pooling and scalable learned arms remain optional.

### B07-X fixed source-intercept partial pooling (synthetic; not accepted)

[Versioned contract](../../../contracts/b07-hospital-outcomes.v0.4.0.json), [aggregate receipt](../../../results/benchmarks/b07-x-partial-pooling-v0.1.0.json). T18.004/T14.002–.004: matched total training budgets, mixed complete vs penalised source-specific intercepts on identical development rows and encoder, target-label allocation explicit. Target-informed mixed arms separate from frozen external transfer; all use same untouched target test, no calibration labels. Three local tests passed (98% coverage), repeated output byte-identical. Retain negative findings and conditional uncertainty. Real-source qualification and manual dispatch unchanged; no clinical admission, pooling or canonical acceptance. Fixed shrinkage deliberately avoids full hierarchical framework until supported by admitted independent sources.

### RD02/RD03 independent source outcome feasibility (not admitted)

[Versioned catalogue evidence](https://huggingface.co/datasets/edithatogo/iatonoesis-readmission-sources/blob/0182cd6afc266945b94b4181d13a5398167c769d/qualification/rd02-rd03-publication-feasibility-v0.1.0.json) retains publication-reported counts and modelling/ascertainment boundaries. T14.001/.002: RD02 Humphries et al., [primary paper](https://doi.org/10.1371/journal.pone.0230438), reports 546 enrolled participants; five-week deaths/readmissions/deterioration 19/33/39 and loss to follow-up 13, eighteen-week 25/69/62 and loss 14. These are reported, not recomputed analytic counts; events can overlap, and no negative label is inferred from death or loss to follow-up. Keep admission and discharge predictor views separate; outcome horizons remain 5/18 weeks. Given limited events, prioritise a low-dimensional penalised logistic/Firth and prevalence comparator after codebook, exact cohort support and governance qualification. Communication recall does not establish medicine access or booked appointments. Optional specialist/subgroup arms may be unavailable without blocking B07.

RD03 [publisher description](https://doi.org/10.5061/dryad.mgqnk9918) and [primary paper](https://doi.org/10.1136/bmjopen-2021-052665) explicitly use collapsed rows with frequency weights, 450 underlying patients, 84 ED returns, 61 hospitalisations, 10 deaths, and 14 missing CT extent measurements. Preserve source-specific 14-day ED return with admission/death composite; component counts may overlap; no reconstructed person identifiers or independent patient-level splits. Reproduce a weighted published-model comparator only after CSV/codebook/checksum/rights qualification, not equivalent to independent individual validation. RD02 exact codebook and RD03 raw files remain inaccessible in the current environment; source bytes and structure previously verified only for RD02. No new raw data, clinical fit, pooling, task acceptance, or modified dispatch gate.

### B07 actual public-source audit receiving evidence (not admitted)

[Contract v0.5.0](../../../contracts/b07-hospital-outcomes.v0.5.0.json), [exact aggregate receipt](../../../results/benchmarks/b07-omop-source-audit-v0.1.0.json), [RD27 v0.2.0](../../../datasets/qualification/b07-rd27.v0.2.0.json), [Hugging Face receipt](https://huggingface.co/datasets/edithatogo/iatonoesis-readmission-sources/blob/45cedba366229c98695e36ca7490e61a04228202/qualification/b07-omop-source-audit-v0.1.0.json). Owner-requested one-time source qualification used an execution-only draft [#108](https://github.com/edithatogo/Iatonoesis/pull/108), fixed branch/base, PR-opened event and two bounded jobs with unchanged audit script; closed unmerged. Main workflow remains manual-only. Run [47592577372](https://github.com/edithatogo/Iatonoesis/actions/runs/47592577372) succeeded for both sources; downloaded both aggregate ZIPs and independently matched SHA-256. UCI original bytes matched, 101,766 encounters / 71,518 patient groups, 94,639 eligible recorded <30-day readmissions, 97,062 eligible for each of the four optional candidate outcomes. Explicitly absent dates and zero mapped standard concepts. RD27 native 5.3.1, 100 persons, 852 visits, 100 observation periods, 16,441 condition records; five selected tables verified, audited key/link/date counts zero. Retain CDM-version-specific migration, vocabulary and task-label gates; demo is not independent validation. No raw records or scientific/clinical fit, pooling, canonical task acceptance or new recurring acquisition trigger.

### RD03 source acquisition attempt (not admitted)

[Verified failed receipt](../../../datasets/qualification/b07-rd03-attempt-v0.1.0.json). Explicit one-time [#111](https://github.com/edithatogo/Iatonoesis/pull/111) closed unmerged. Run [47593538796](https://github.com/edithatogo/Iatonoesis/actions/runs/47593538796) failed with ValueError at publisher_metadata; the exact failed predicate was not captured. No CSV/codebook or weighted denominator verified. Preserve the failure, inspect authoritative metadata or canonical Dryad version, and retain existing rights/identity gate. RD03 is optional, not a B07 prerequisite. No raw records, model fit or pooling. Main manual workflow unchanged.

### Existing calibration and SciFact model replay boundaries (engineering only)

Refs #4, #6, #8, #10, #12, #15 and [repository-standards #460](https://github.com/edithatogo/repository-standards/issues/460). The [T03 engineering and support note](../03-graph-models/plan.md#calibration-boundary-engineering-and-retained-support-audit-not-acceptance) records the shared strict score/boolean preflight, public parameter domains, unchanged valid-input policies and reproducible necessary support bound from the already-retained ontology aggregate. No unknown label is silently treated as confirmed. Neither the input repair nor the 49/107-versus-110 support arithmetic admits a dataset or closes T14.001–.004.

The [existing SciFact executed receipt](../../../research/results/T05-T07-T09-scifact-external-pretrained-v0.1.0.md) requires future replays to use its observed model commits. The cited-pair runner still resolved mutable model names; it now shares the existing descriptor and metadata validator with the open-retrieval runner. Both request the full recorded revisions and reject a different revision, safetensors digest, byte count or card licence before loading. The existing loader still verifies actual weight bytes and disallows remote code/pickle; metadata checks are not a substitute for those checks or source rights.

The descriptor retains `cross-encoder/nli-distilroberta-base` at `b14d131f9d32668a5e6a982729b57ff6ed5dfcbd` (328,499,560 bytes) and `cross-encoder/ms-marco-MiniLM-L6-v2` at `233902d25c440f23af6f7d6e94d2946bac0bee0a` (90,870,598 bytes), with the unchanged safetensors digests in that receipt and the [received summary](../../../results/benchmarks/scifact-external-v0.1.0-summary.json). Each runner's existing output licence label is preserved. This fixes replay drift for the previously executed models; it introduces no new model, library, registry, threshold policy, data acquisition or scientific comparison.

Nine metadata-pin regressions first failed before correction; the final focused suite includes fake-Hub tests for immutable requests and drift rejection before download/loading. The shared-boundary suites and full repository checks are recorded in the T03 note. The [prospective replay amendment](../../../research/protocols/calibration-boundary-replay-20261215.md) sets source-freeze and result-comparison criteria before the existing workflows run; it does not admit a new experiment or widen the synthetic-only recorder.

The original protocols and source/model/data receipts remain authoritative. Before publication triggers the existing ontology and two SciFact PR workflows, freeze the reviewed source including the shared validator, original protocols, workflow/runtime identities and exact prior source/model pins. A new source hash records this engineering revision, not a retrospective change to an earlier experiment freeze. Receive any automatic replay's actual checkout and result/failure separately; do not replace the earlier aggregates or imply independent scientific, clinical or model admission. New retrieval studies, later ontology releases, independent reference work and rights qualification remain separate unexecuted work.
