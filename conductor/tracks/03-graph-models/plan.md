# T03 — Graph models

Issue [#4](https://github.com/edithatogo/Iatonoesis/issues/4). Stable task IDs; canonical [programme](../../../contracts/programme.v1.json). Cross-track prerequisites: T00 (#1), T11 (#12), T14 (#15). Downstream consumers: T09 (#10). [Roadmap](../../roadmap.md).

- [ ] **T03.001** — Verify primary-source claims, rights and model candidates (#4)
  - Depends on: T00.002.
  - Accept: Record source links, capability/setting distinction, licence, exact revisions, no novelty claim.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T03.002** — E07: freeze protocol, dataset and reference (#4)
  - Depends on: T03.001, T00.004, T14.002.
  - Accept: five sites and 30 disruptions; label dependencies and cascade predictions; provenance, independent reference, frozen split and error taxonomy.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T03.003** — E07: implement and run conventional baseline (#4)
  - Depends on: T03.002, T00.003, T00.005, T14.004.
  - Accept: capacity table and deterministic graph traversal; dependency recall and disruption accuracy; retain predictions, denominators, runtime and negative fixtures.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T03.004** — E07: qualify and run learned challenger (#4)
  - Depends on: T03.003, T00.006.
  - Accept: Exact-pinned task-specific model; same fixed test cases; report actual error or unavailable runtime; no prompted role mislabelled as trained model.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T03.005** — E07: evaluate incremental value and failure modes (#4)
  - Depends on: T03.004, T11.001.
  - Accept: double-booked specialist; site managers reconcile; paired uncertainty, calibration/abstentions, simulated cancellation/transfer counts; retain negative findings.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T03.006** — E08: freeze protocol, dataset and reference (#4)
  - Depends on: T03.001, T00.004, T14.002.
  - Accept: temporal held-out associations; label ranked associations and supporting paths; provenance, independent reference, frozen split and error taxonomy.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T03.007** — E08: implement and run conventional baseline (#4)
  - Depends on: T03.006, T00.003, T00.005, T14.004.
  - Accept: interaction rules and disproportionality/link scores; PR-AUC and later signal recall; retain predictions, denominators, runtime and negative fixtures.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T03.008** — E08: qualify and run learned challenger (#4)
  - Depends on: T03.007, T00.006.
  - Accept: Exact-pinned task-specific model; same fixed test cases; report actual error or unavailable runtime; no prompted role mislabelled as trained model.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T03.009** — E08: evaluate incremental value and failure modes (#4)
  - Depends on: T03.008, T11.001.
  - Accept: confounding by indication; epidemiologist checks; paired uncertainty, calibration/abstentions, investigation time per credible signal; retain negative findings.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T03.010** — E09: freeze protocol, dataset and reference (#4)
  - Depends on: T03.001, T00.004, T14.002.
  - Accept: 50–100 studies or synthetic analogues; label ranked cohort links and opportunities; provenance, independent reference, frozen split and error taxonomy.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T03.011** — E09: implement and run conventional baseline (#4)
  - Depends on: T03.010, T00.003, T00.005, T14.004.
  - Accept: keyword and deterministic traversal; recall@10 and false independence; retain predictions, denominators, runtime and negative fixtures.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T03.012** — E09: qualify and run learned challenger (#4)
  - Depends on: T03.011, T00.006.
  - Accept: Exact-pinned task-specific model; same fixed test cases; report actual error or unavailable runtime; no prompted role mislabelled as trained model.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.
- [ ] **T03.013** — E09: evaluate incremental value and failure modes (#4)
  - Depends on: T03.012, T11.001.
  - Accept: double-counted cohort; data custodian verifies; paired uncertainty, calibration/abstentions, viable questions and acquisition effort; retain negative findings.
  - Evidence: pending; record exact revision, commands, fixtures and outcomes.

## External temporal assertion replay (not task acceptance)

[Protocol](../../../research/protocols/mondo-temporal-graph-ranking-v0.1.0.md) and [executed results](../../../research/results/T03-mondo-temporal-graph-v0.1.0.md) (#64): four hash-verified MONDO releases, 383 test children and 475 new assertions between existing nodes, pool recall 162/475. Learned listwise graph-feature MLP MRR .1804 versus hybrid rules .1197 and graph-feature ablation .1247. No calibration threshold qualified. Conditional ontology curation analogue, not GNN, pretrained model or clinical reference admission; canonical tasks remain open.

## Existing factorial source-admission repair (not task acceptance)

[PR #67](https://github.com/edithatogo/Iatonoesis/pull/67) owns the existing historical MONDO/HPO lexical-semantic-graph factorial, unchanged controls and GNN transfer. The [v0.1.1 source-admission erratum](../../../research/protocols/ontology-factorial-transfer-v0.1.1.md) restores a truncated HPO publisher digest and rejects malformed pins before model/network work; all other source pins, design and original results remain unchanged. Eight new RED cases preceded the fix; 25 focused CPU tests then passed, and actual HPO source-only verification matched all three publisher byte/hash pins.

[Corrected hosted run 49441489777](https://github.com/edithatogo/Iatonoesis/actions/runs/49441489777) completed the existing experiment from reviewed head `cabcc3cd7516b70eaf0435e3d31b61a606ce4242` / actual checkout `ed795f1dcb91a4d5cea24acd364982ed92fbdc31`, sharing tree `b811f65fa5e12adda7d742b755bd9c070e93e516`. The [executed receipt](../../../research/results/T03-ontology-factorial-transfer-v0.1.1.md) links exact successful and prior failed archives plus the derived summary. LSG:32 retrieved 16/47 MONDO and 22/29 HPO test assertions; all 14 fallback thresholds remained null, with no activations. Candidate-channel dilution and weak GNN transfer are retained, including G:32 outperforming LSG:32 on MONDO and the GNN falling below the HPO hybrid scorer. Hosted execution is observed; additive receiving-commit checks in [PR #146](https://github.com/edithatogo/Iatonoesis/pull/146) remain separate. Coordination: [repository-standards #458](https://github.com/edithatogo/repository-standards/issues/458). No Scallop dependency, new experiment, clinical/model admission, test-selected policy or canonical acceptance is implied.
