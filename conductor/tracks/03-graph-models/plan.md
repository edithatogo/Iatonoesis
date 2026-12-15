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

## Calibration boundary engineering and retained-support audit (not acceptance)

Refs #4, #12, #15 and [repository-standards #460](https://github.com/edithatogo/repository-standards/issues/460). Base `e7bf69ad4126e5776379bba4f449d55302c7571c` receives #146. The reusable ontology and open-SciFact gates counted any outcome unequal to `False` as confirmed: 100 `None` or `"unconfirmed"` outcomes could qualify exactly as 100 `True` outcomes. The existing scientific callers produce native booleans; this boundary defect does not establish that either retained ontology run used invalid labels.

One preflight in the existing `metric_extensions` module now serves the ontology, open-SciFact and cited-pair SciFact gates; external NER already imports the last gate. Inputs are materialized lists or tuples of two-item score/outcome pairs: finite native `int`/`float` scores excluding booleans, and exact boolean outcomes. Empty partitions remain valid and withhold selection. Missing/malformed pairs, nonfinite scores, numeric/string/missing outcomes and one-shot iterators raise `ValueError`; iterators are rejected without consumption. Public `min_count` is a positive native integer excluding booleans; `target` is a finite native number in `[0,1]`, excluding booleans. Both fit and confirmation are checked before any cutoff is considered, including when fit would select nothing. No unknown outcome is coerced into either confirmation state.

The separate cutoff grids, Wilson formulas, minimum counts, target defaults, selection order and return shapes for valid inputs are unchanged. No threshold retry is introduced after failed confirmation. The original six-arm MONDO outputs, both retained ontology ZIPs and all 14 disabled factorial fallback records remain intact. This is an engineering repair; a change to sources, candidates, split assignments or calibration policy would require a separately reviewed experiment amendment and pre-execution freeze.

The [prospective replay amendment](../../../research/protocols/calibration-boundary-replay-20261215.md) binds this repair to the existing protocols and exact prior models before automatic PR execution. Twenty invalid-label cases first failed; after the repair, 1,452 synthetic valid-input comparisons against the received source produced exactly equal gate outputs. Final local verification: 914 repository tests passed with six optional-dependency skips and three subtests under Python 3.15.2; 175 focused tests passed without skips under the established Python 3.13.5 CPU environment, including the existing small synthetic tensor fixtures. Programme validation, readiness and diff checks passed. No pretrained model was loaded or external scientific replay executed locally; hosted/source-freeze and receiving checks remain separate.

### Necessary support bound from the retained aggregate

This retrospective arithmetic uses only `result.json` in the [retained factorial ZIP](../../../results/benchmarks/ontology-factorial-transfer-v0.1.1-aggregate.zip), whose archive SHA-256 is `sha256:3a3f42ec5eeb19a8e15f3e2ec0c7e78fcca5a9835cfe5178d6a53b91dba36b65` and result SHA-256 is `sha256:d342105984d25060fc26d28900ec7638d9fbdc734eabdb6c08404dfbeb1d500a`. The unchanged `mondo_temporal._upper` implementation and original gate require at least 60 retained proposals in each disjoint fit/confirmation half and Wilson upper unconfirmed fraction at most .20. At 60 proposals, five unconfirmed give .1806894202; six give .2014946472. Enumerating all possible retained sizes through the observed calibration population gives a minimum of 55 confirmed queries per half, hence at least 110 in total.

| Calibration population | Queries | Retrieved reference edges in LSG:32 | Necessary confirmed-query count across both halves |
| --- | ---: | ---: | ---: |
| MONDO | 182 | 49 | At least 110 |
| HPO (`HP` key) | 296 | 107 | At least 110 |

Exact locators are `/results/MONDO/factorial/calibration/LSG:32` and `/results/HP/factorial/calibration/LSG:32`, fields `queries` and `hits`. A confirmed top-one query requires at least one retrieved reference edge, so edge hits upper-bound the number of confirmable queries. Even perfect ordering of these fixed pools cannot satisfy both halves. The bound is conservative: multiple reference edges can belong to one query, and fallback eligibility and hash allocation can reduce support further. It is a necessary condition only, not a sufficient sample-size, calibration or clinical guarantee. Published absence remains unconfirmed rather than a clinical negative.

Reproduce from the repository root without acquiring data or executing a model:

```sh
PYTHONPATH=src python - <<'PY'
import json
from zipfile import ZipFile
from iatonoesis.mondo_temporal import _upper
with ZipFile('results/benchmarks/ontology-factorial-transfer-v0.1.1-aggregate.zip') as z:
    result = json.loads(z.read('result.json'))
for ontology, output in result['results'].items():
    pool = output['factorial']['calibration']['LSG:32']
    needed = min(c for n in range(60, pool['queries'] + 1)
                 for c in range(n + 1) if _upper(n - c, n) <= .20)
    print(ontology, pool['queries'], pool['hits'], needed, 2 * needed)
PY
```

Improving this feasibility requires a prospectively declared reference/candidate and calibration design with enough independent eligible support. More complex scorers cannot repair the current count ceiling. No larger pool, later source, relaxed bound or winning test arm is selected here; T03 and T14 remain open.
