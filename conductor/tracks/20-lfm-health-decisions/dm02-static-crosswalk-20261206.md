# T20.009 — pinned DM02 static compatibility crosswalk

Owner [#113](https://github.com/edithatogo/Iatonoesis/issues/113); downstream Track 17 [#207](https://github.com/edithatogo/rcagent/issues/207), Track 13 [#125](https://github.com/edithatogo/rcagent/issues/125). Read-only audit of exact receiving commit `01fdbfbdea95e68ad1d5358164fdc224ac25a11f`; [schema](https://github.com/edithatogo/rcagent/blob/01fdbfbdea95e68ad1d5358164fdc224ac25a11f/conductor/schemas/decision-models-0.1.schema.json), [semantic validator](https://github.com/edithatogo/rcagent/blob/01fdbfbdea95e68ad1d5358164fdc224ac25a11f/tools/decision_model_contracts.py), [existing test matrix](https://github.com/edithatogo/rcagent/blob/01fdbfbdea95e68ad1d5358164fdc224ac25a11f/tests/test_decision_model_contract_matrix.py). Producer commit `7eef199c0d8f6a301240c8bdeeb1287d5abf3ccf`. See [actual static receipt](../../../contracts/lfm-health-dm02-crosswalk.v0.1.0.json).

Executed 13 structural/source-presence assertions against retrieved exact schema, validator, existing tests, producer manifest and base-only fixture. All passed. This is introspection, not execution of JSON Schema or Python semantic tests. The normative schema remains in rcagent, no copied wire schema or competing validator. Local exact schema acquisition failed from raw GitHub; direct clone unavailable. No provider or model execution.

## Proposed first exclusive Choice mapping

| Producer | Consumer | Boundary |
|---|---|---|
| Dataset fixture/target | Separate benchmark reference, not request | No gold or outcome in provider input |
| Ordered labels and descriptions | `questions[].candidates`, `candidate_set_hash`, `multiple=false` | Use canonical fingerprint of ordered candidate list with sha256: prefix, trusted by broker; do not map to free-text chat |
| Task/rubric and actual source view | Eight exact request/result identity fields | Canonical object hash versus raw UTF-8 byte hash must not be interchanged; trusted independent ContractContext |
| Raw probabilities | `answers[].output.probabilities` | Exclusive finite complete mass, one selection; ties explicit abstention |
| Calibrated probabilities | `answers[].calibration` | Both digest and complete distribution, or both null. Exact independently accepted tuple; fixture calibrator never qualifies live use |
| Advisory decision | `policy.disposition` | Deterministic trusted policy decides; authority_label remains advisory_candidate |
| Failed/unavailable/held | Explicit non-success or pre-dispatch hold | Held is not a provider result. Preserve reason and full attempted denominator, never synthesize scores |
| Manifest fixture | Separate release envelope | No weights, route_eligible=false; not a DM02 capability receipt or activation token |

Use the existing DM02 validator for request/result/capability and native strict decoding; no independent reimplementation. Source audit confirms runtime_route_eligible unconditionally returns false in this model-free checkpoint, gate_disposition vetoes take precedence, and existing test names cover candidate provenance, timeouts, undeclared capability, calibration invalidation and empty exclusive selection. Source presence is not a passed test. The producer-side fixture never becomes a route.

## Receiving acceptance still held

DM02.3 shared allocation remains unacknowledged. Existing receiving owner must independently execute malformed/nonfinite/wrong-label/wrong-order/case/view/rubric/calibrator/expiry/revocation tests, and zero-call tests for deterministic success and hard holds. Check mandatory review; bounded eligible residual at most one test-double call. Do not run the model to test a hard hold. No route, registry, adapter path, clinical workflow, data access or downstream writes in this PR. T20.009 remains partial.
