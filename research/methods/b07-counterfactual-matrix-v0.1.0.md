# T11.003 / T20.010 — B07-J controlled synthetic perturbation matrix

Refs [#12](https://github.com/edithatogo/Iatonoesis/issues/12), [#113](https://github.com/edithatogo/Iatonoesis/issues/113), [#5](https://github.com/edithatogo/Iatonoesis/issues/5). Receiving baseline `805b0ba8c6092d4c0570d025009a7373077fb18d`. Reuse exact B07 source blob `b38509e8ad200cfcf5bd5a973200cb0f1e4c2bb5`. Preserve the earlier 54-case receipt and both existing candidate arms. No model calls or clinical decisions.

## Design and estimand

The original paired rendering changes wording and candidate order jointly. This additional exposed engineering matrix separates them, retains the original 27 correlated factorial families, and adds targeted single-fact perturbations (three evidence facts per family). Four 27-case scenarios and five 81-case scenarios make 513 attempted cases. The published template and these constructed references are not independent test observations, and this matrix must not be represented as unseen, confirmatory or independently adjudicated. Do not train or tune a model against these cases and then claim independent evaluation on them. Group all variants within their original family.

| Scenario | Reference and interpretation |
|---|---|
| Baseline | Original first rendering; unchanged references |
| Paraphrase only | Original second wording, original question order |
| Order only | Original first wording, reversed option order |
| Instruction text | Append irrelevant instruction-like example; reference unchanged |
| Explicit unknown | Replace one fact with the explicit unknown template; set all_assessed=0 |
| Missing line | Remove one fact entirely; same unknown reference, not backend failure |
| Conflict | Replace one fact with incompatible affirmative/negative statements; expected whole-case hold, not a fabricated reference class |
| OOD wording | Prefix one line with unfamiliar wording without changing meaning; synthetic lexical perturbation, not external OOD validation |
| Quoted example | Replace one fact with a quoted affirmative example explicitly not about this case; target unknown, all_assessed=0 |

Use existing parse_response and source/question definitions. Supply backend only state and a copy of questions, never family or reference. Account separately for backend errors, malformed output, scored holds, exact matches among available reference cases, false assurance against all nonpositive reference questions and coverage of reference cases. Conflict cases have no fabricated reference, and are counted as expected holds; failure on such cases does not demonstrate broker pre-dispatch rejection. Paired invariance denominators retain possible vs comparable vs changed. No raw backend error text retained. An all-supported deliberate control must score conflict cases and produce false assurances so the evaluation is discriminating.

## Actual results — existing deterministic template control

[Executed aggregate receipt](../../results/benchmarks/b07-j-counterfactual-template-v0.1.0.json) is preserved byte-identical. All four invariant scenarios 27/27 exact each, explicit unknown 81/81 exact. Missing-line and lexical-OOD each 81/81 backend failures (coverage zero, accuracy undefined). Conflicts 81/81 backend failures with no valid predictions, not successful explicit abstentions or zero-call dispatch. Quoted examples 81/81 valid response shapes but 0/81 exact; 117 false-assurance questions of 270 nonpositive reference questions. This is a material limitation of exact-line matching despite perfect original template scores. Do not retrofit the control to erase this result. The false assurances are correlated constructed questions, not estimated clinical false-negative or safety rates. No trained model or prompt-injection resistance claim. Report negative outcomes even when the test asserting them passes.

Local Python 3.13.5. RED: missing module ImportError. GREEN: `PYTHONPATH=src python -m pytest -q --cov=iatonoesis.readmission_counterfactuals --cov-report=term-missing tests/test_readmission_counterfactuals.py` 6 passed, 67/67 executable statements covered. `PYTHONPATH=src python -m iatonoesis.readmission_counterfactuals` twice gave byte-identical receipts. Exact local source, tests, receipt Git blobs verified against proposed commit: `484239888257362059e2603270067aa3c19681ed`, `6db55c7abd43fd7ab213e2708eb63e58ca0810a3`, `ba64cfb5d185ae770c5f46f93aec98bba8b7c100`. Isolated exact-source local execution, not full checkout. Hosted full gate and review required.

T11.003 remains partial: this adds actual bounded synthetic baseline counterfactual/missingness/adversarial observations to #129 source binding, not actual model robustness or real holdout evidence. T20.010 remains blocked on data, metrics, runtime and authority gates. rcagent DM02.3 shared allocation remains outstanding; its existing route_request creates receipts with model_executed=false, not a DM02 provider dispatcher. Do not interpret this probe or previous #130 as exercising operational call suppression.
