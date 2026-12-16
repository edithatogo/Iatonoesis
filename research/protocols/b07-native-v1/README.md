# B07-J native trial v1

This prospective protocol admits three pinned candidates to the offline request and saved-response interface: Mammoth 27B, Elephant 9B and Nemotron 3.5 Decision 8B. It does not admit a model to clinical use or record a native model run.

## Contract and historical boundary

The new adapter imports the immutable shared models-lang-decisions package in pyproject.toml. Its installed contract bytes, this adapter, dependency declaration, protocol and fixture must match frozen-inputs.json before planning or scoring.

The 54 cases preserve B07-J's 27 factorial families and two renderings. Stable case IDs are added only to this new fixture. Labels stay outside model requests. Each case asks the original three exclusive choice questions and native all_assessed noul question. Ordinal score has no B07-J endpoint here.

Historical B07 contracts v0.1.0 through v0.5.0, readmission_decisions.py, the original fixture generator and saved results remain unchanged. The historical confidence-equals-selected-probability parser is not used by this adapter. Provider confidence is retained separately from the selected probability and full vector. Native output token counters can count decision answers and are preserved without treating them as generated prose.

## Offline commands

Run from this repository checkout after installing its decision-trials extra:

~~~sh
python -m pip install -e '.[decision-trials]'
python -m iatonoesis.readmission_native_v1 plan baselabs/mammoth-1 > bundle.json
native-decision-trial --bundle bundle.json --mode preflight --output preflight.json
python -m iatonoesis.readmission_native_v1 score bundle.json preflight.json > preflight-score.json
~~~

The preflight makes no model calls. Its score keeps all 54 cases unavailable.

For independently retained native responses, prepare a JSON object mapping every case_id to its raw native response object. Then use the shared recorder; it preserves explicit errors for missing or invalid responses:

~~~sh
native-decision-trial --bundle bundle.json --mode replay --responses responses.json --output replay.json
python -m iatonoesis.readmission_native_v1 score bundle.json replay.json > replay-score.json
~~~

Replay is always non-inference and unqualified. The raw bundle file hash binds the ledger; the order-sensitive request hashes bind question and criterion permutations. The scorer rejects a changed frozen plan or incomplete/reordered ledger. It preserves explicit unavailable cases in all denominators, reports conditional Brier/accuracy and unsupported assurance, and reports paired changes as joint wording/option-order sensitivity. Missing usage remains unknown.

These commands contain no endpoint, credentials, weight download or network inference. Shared live transport requires separate explicit runtime admission. An exact model echo is required for this contract; an empty echo or hosted alias is not silently relabelled as a pinned checkpoint.

## Prospective evidence

The single pipeline definition and generated process, lineage, entity-relationship and BPMN views are under research/evidence/pipelines/T04.001-native-decision/0.1.0. Its input snapshot is frozen before any consumer inference. Authored unit-test vectors demonstrate software behavior only and are not model performance measurements or independent clinical references.

Retain exact future bundle and run files, runtime/checkpoint evidence and source commit before interpreting comparisons. Consume this version immutably; a changed scientific protocol, fixture or adapter after first native consumption requires a new version. Current software corrections before first consumption must regenerate both snapshots and pass CI. Canonical programme task acceptance and the original rights, runtime, resource and clinical gates remain open.
