# T04 — Decision models

Issue [#5](https://github.com/edithatogo/Iatonoesis/issues/5). Stable task IDs; canonical [programme](../../../contracts/programme.v1.json). Cross-track prerequisites: T00 (#1), T11 (#12), T14 (#15). Downstream consumers: T09 (#10). [Roadmap](../../roadmap.md).

- [ ] **T04.001** — Verify primary-source claims, rights and model candidates (#5)
  - Depends on: T00.002.
  - Accept: Record source links, capability/setting distinction, licence, exact revisions, no novelty claim.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T04.002** — E10: freeze protocol, dataset and reference (#5)
  - Depends on: T04.001, T00.004, T14.002.
  - Accept: 300 scenarios; label urgency, supporting criteria and abstention; provenance, independent reference, frozen split and error taxonomy.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T04.003** — E10: implement and run conventional baseline (#5)
  - Depends on: T04.002, T00.003, T00.005, T14.004.
  - Accept: deterministic criteria and clinician comparator; weighted kappa and serious under-triage; retain predictions, denominators, runtime and negative fixtures.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T04.004** — E10: qualify and run learned challenger (#5)
  - Depends on: T04.003, T00.006.
  - Accept: Exact-pinned task-specific model; same fixed test cases; report actual error or unavailable runtime; no prompted role mislabelled as trained model.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T04.005** — E10: evaluate incremental value and failure modes (#5)
  - Depends on: T04.004, T11.001.
  - Accept: serious under-triage; clinician retains decision; paired uncertainty, calibration/abstentions, triage minutes and appropriate timing; retain negative findings.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T04.006** — E11: freeze protocol, dataset and reference (#5)
  - Depends on: T04.001, T00.004, T14.002.
  - Accept: 80 synthetic portfolios; label supported/unsupported/conditional/insufficient; provenance, independent reference, frozen split and error taxonomy.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T04.007** — E11: implement and run conventional baseline (#5)
  - Depends on: T04.006, T00.003, T00.005, T14.004.
  - Accept: mandatory-field and explicit rules; false equivalence and selective accuracy; retain predictions, denominators, runtime and negative fixtures.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T04.008** — E11: qualify and run learned challenger (#5)
  - Depends on: T04.007, T00.006.
  - Accept: Exact-pinned task-specific model; same fixed test cases; report actual error or unavailable runtime; no prompted role mislabelled as trained model.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T04.009** — E11: evaluate incremental value and failure modes (#5)
  - Depends on: T04.008, T11.001.
  - Accept: false competency equivalence; specialty reviewer checks; paired uncertainty, calibration/abstentions, review time and rework; retain negative findings.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T04.010** — E12: freeze protocol, dataset and reference (#5)
  - Depends on: T04.001, T00.004, T14.002.
  - Accept: 100 counterfactual pairs; label appropriate variation/potential deficiency/unresolved; provenance, independent reference, frozen split and error taxonomy.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T04.011** — E12: implement and run conventional baseline (#5)
  - Depends on: T04.010, T00.003, T00.005, T14.004.
  - Accept: binary compliance rules; false exoneration and exception F1; retain predictions, denominators, runtime and negative fixtures.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T04.012** — E12: qualify and run learned challenger (#5)
  - Depends on: T04.011, T00.006.
  - Accept: Exact-pinned task-specific model; same fixed test cases; report actual error or unavailable runtime; no prompted role mislabelled as trained model.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T04.013** — E12: evaluate incremental value and failure modes (#5)
  - Depends on: T04.012, T11.001.
  - Accept: unsupported exoneration; clinical reviewer checks contemporaneous evidence; paired uncertainty, calibration/abstentions, review effort and actionable findings; retain negative findings.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.

## B07 diabetes readmission demonstrator (not accepted)

[Protocol](../../../research/protocols/b07-diabetes-readmission-v0.1.0.md). T04.001: M15–M18 candidates; T04.002–.005: methodological B07 extension only, not E10 urgency gold; independent grouped validation and abstention/calibration. No original task acceptance changed. T12/T17 causal and economic experiments require separate intervention evidence.

## 5 December 2026 — paired specialist decision-model challenger amendment

T04/#5 with T11/#12 and T14/#15: retain canonical E10–E12 task IDs
and dependency gates. Add native specialist decision models as planned
matched comparison arms, not a claim of accepted scientific results.
Use deterministic criteria, conventional encoder/statistical classifier,
local d1-2B, d1.2-ultra, Liquid d1.3-ultra, Base Labs Bison 31B, a
task-matched generative model and a bounded hybrid cascade. Both hosted
model identifiers `liquid/d1.3-ultra` and `baseten/bison-1` are
documented at https://openrouter.ai/liquid/d1.3-ultra and
https://openrouter.ai/baseten/bison-1; local Bison weights at
https://huggingface.co/baselabs/bison-1 need independent rights,
exact revision, runtime/resource qualification. No model version
substitution, new paid calls or data egress in this planning increment.

- E10 / T04.003–004: referral priority classification and abstention;
  preserve serious under-triage as a noncompensable error and clinician
  review. Distinguish evidence/urgency recommendation from clinical action.
- E11 / T04.007–008: credentialing support, conditional/insufficient
  labels; measure unsupported competency equivalence, source linkage and
  review burden; committee and specialty review remain authoritative.
- E12 / T04.011–012: matched contemporaneous justified-variation cases
  and counterfactuals; measure unsupported exoneration, false deficiency,
  contextual abstention and consistency. No retrospective leakage.

Use same frozen case and permitted input view across arms; independent
reference and grouped train/development/holdout separation. Prespecify
critical-error gates, Brier/calibration, accuracy/coverage and utility,
failure counts, option-order and paraphrase sensitivity, cost and latency,
review time and incremental effects. Report paired uncertainty and negative
findings. Synthetic and rights-cleared public only; separate approval
before hosted execution. T11 safety and T14 independent evaluation
remain prerequisites; T09 receives only bounded qualified results.

Reuse cross-repository qualification and compare implementation fit with
[standards_check #205](https://github.com/edithatogo/standards_check/pull/205)
and [repository-standards #297](https://github.com/edithatogo/repository-standards/pull/297).
Do not import engineering benchmark outcomes as clinical evidence.
No completion state or acceptance claim changed.

### B07-P conventional comparator engineering (not accepted)

[Prediction contract](../../../contracts/b07-prediction.v0.1.0.json); [synthetic smoke receipt](../../../results/benchmarks/b07-synthetic-baseline-v0.1.0.json). Three matched generated-fixture arms; no actual UCI outcome evaluation or provider activation. T04.001–.005 unchanged. Next qualify calibration/uncertainty and CatBoost/TabICL/TabPFN runtimes; admission and hosted decision gates remain separate.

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

### B07 optional multi-cohort/outcome and OMOP extension (not accepted)

[Protocol](../../../research/protocols/b07-hospital-outcomes-omop-v0.1.0.md), [machine-readable contract](../../../contracts/b07-hospital-outcomes.v0.1.0.json). T04.001–.005 methodological extension: keep original B07 readmission and B07-J; optional admission-time stay/disposition targets and supported other cohorts; compare task-appropriate models on matched cases and resources. No new requirement for a non-diabetes cohort in a diabetes-only source. Canonical task states unchanged.

### B07-J d1-2B full snapshot verification and partial review (not accepted)

[Contract v0.4.0](../../../contracts/b07-decision.v0.4.0.json), [review](../../../research/runtime/b07-d1-2b-code-review-v0.1.0.md), [local receipt](../../../results/benchmarks/b07-d1-full-snapshot-engineering-v0.1.0.json). Exact 26 source Python blobs matched; targeted static risk review, not execution clearance. Tested offline full-payload verifier reuses pinned evidence and existing streaming digests, no import/execution, reports installed versions. Actual snapshot acquisition, dependency/rights/security and resource approval, isolated native one-case/full fixture execution remain open. No clinical data, hosted calls, paid compute or canonical acceptance.

### B07-J actual full Liquid snapshot integrity (not admitted)

[Decision contract v0.5.0](../../../contracts/b07-decision.v0.5.0.json), [actual integrity receipt](../../../results/benchmarks/b07-d1-full-snapshot-actual-v0.1.0.json). Explicit one-time execution draft [#110](https://github.com/edithatogo/Iatonoesis/pull/110), closed unmerged; run [47593261069](https://github.com/edithatogo/Iatonoesis/actions/runs/47593261069) passed with 36 members / 3,854,728,008 bytes; actual safetensors and tokenizer payloads match pinned SHA-256. Independently verified aggregate ZIP and JSON digest; no retained snapshot or model code import. Receiving main manual-only workflow unchanged. Native runtime packages absent on runner; fresh snapshot, package lock, security/isolation, applicable licence/use and resource qualification still required. No native inference, clinical fit or canonical acceptance.

## 14 December 2026 — versioned guard and modular reasoning increment

[Guard contract v0.2.0](../../../research/protocols/core-neural-guard-v0.2.0.md)
implements source-uncertainty and mandatory-escalation boundaries for new
exploratory runs. The pure module is testable without Torch; explicit v1 replay
preserves historical outcomes. See #5 / #7 with #12 / #15. Canonical programme
task states, independent references, source admission and scientific acceptance
remain unchanged. Rust-first provider reuse is preferred for new shared code;
existing Python/Torch and domain oracles remain justified local adapters.

- [x] Implement v2 guard and explicit v1 replay path.
- [x] Run focused source-independent synthetic guard tests locally.
- [ ] Verify exact candidate through ordinary CI and the historical native replay.
- [ ] Receive qualified source and retain exact receiving-head evidence.
- [ ] Freeze and execute a separately versioned empirical comparison if needed.
- [ ] Qualify any optional Lemmalog, Kolibrie or Scallop challenger against the
  named semantic contract; no package or model is activated by this plan.

## 16 December 2026 — prospective specialist decision candidates

[Trial queue v0.1.0](../../../contracts/b07-decision-trials.v0.1.0.json) adds
Mammoth 27B, Elephant 9B and Nemotron 3.5 Decision 8B BF16 as M19–M21 in the
[model/framing matrix](../../../contracts/model-framing-candidates.v0.1.0.json).
It pins publisher revisions, links the shared `models_lang` qualification queue
and maps the first proposed comparison to B07-J's 54 synthetic renderings and
existing native `choice`/`noul` questions. E10, E11 and E12 retain their original
protocol, baseline, qualification and reviewer dependencies. B07-P tabular risk
prediction remains a separate experiment.

These entries are source-verified candidates; no model was run or admitted. The
current B07-J parser equates confidence with selected-option probability, while
Nemotron's native confidence is chance-normalised. A separately versioned and
tested native adapter or prospective scoring contract must preserve provider
confidence and score the actual probability vector. The new HF identifiers are
not added to the historical OpenRouter planner. Before inference, freeze the
prospective adapter/request hashes and complete the existing rights, source,
runtime and device gates. Contracts v0.1.0–v0.5.0, fixture bytes, saved-response
digests, canonical task states and prior evidence remain unchanged.


## 16 December 2026 - prospective native replay adapter

[Native v1 protocol](../../../research/protocols/b07-native-v1/README.md) and
[single evidence pipeline](../../../research/evidence/pipelines/T04.001-native-decision/0.1.0/README.md)
add an offline request export and saved-response scoring path for the three
registered candidates. The immutable shared package validates native responses;
provider confidence remains separate from selected probability. All 54 synthetic
renderings remain in denominators and all_assessed remains native noul.

The new version freezes exact inputs before consumer inference. Historical B07
contracts, parser and results remain intact. Tests use authored vectors and do
not measure the models. Exact-head CI is required before receiving this source;
no consumer inference, runtime admission, clinical fit or canonical acceptance
is recorded by this increment.

## 16 December 2026 — free public runner restriction for the three new candidates

The [current execution policy](https://github.com/edithatogo/models_lang/blob/main/docs/free-public-decision-runners.md)
limits Mammoth 27B, Elephant 9B and Nemotron 3.5 Decision 8B trials to free public
runners. This supersedes earlier local-runtime or separately budgeted execution
assumptions for these three current trials only. The prepared paid A100 plan is
cancelled; it records no launched Job.

Use the existing public standard CPU CI for offline checks. Native observations
belong to the separately bounded free public operator under the shared policy.
If hardware, memory or quota is unavailable, record a deferred outcome with
immutable identities and full planned denominators; retain partial responses,
errors and unknown outcomes without paid/local fallback. Software checks,
preflight and replay remain separate from new inference and qualification.

The B07-J consumer remains offline; its 54-case freeze, historical B07 contracts,
shared contract pin and canonical acceptance states are preserved.
See the native trial README for the receiving boundary. This restriction does
not change unrelated workflows or historical experiments.

## 16 December 2026 — native consumer software received

[Receiving receipt](./native-receiving-20261216.json) binds completed public
hosted checks to `fffe0c573c0a1def86fc906b53e1a515aeb6d9af` and the unchanged native input
snapshot. The native adapter's machine-readable state is now
`offline_implementation_received`; this supersedes its earlier pending-CI
publication state only.

All four receiving checks succeeded. The linked public CI log records
939 passed tests and six skips; the canonical programme and scientific task
states are unchanged.

The 54-case consumer still records zero native model runs, disabled
execution and unqualified models. Native runtime/resource admission and the
exact consumer experiment, matched evaluation, calibration and held-out
acceptance remain open under the free-public-only, US$0 policy. No model call,
new experiment, dependency change or optional rerun is added by this receipt.
