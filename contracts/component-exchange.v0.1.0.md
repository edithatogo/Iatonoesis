# Component exchange v0.1.0 — T09.001

Refs #10, #1, #12, #113. Synthetic-only interface; no dispatch, clinical authorization, provider calls, or model-specific payload qualification. Complement the existing run and typed-result contracts: this is the boundary between research components within a case, not a replacement for experiment-level metrics, T11 source binding or rcagent DM02. No changes to those contracts.

## Versioned structural schema

Both envelopes have exactly the fields schema_version (0.1.0), kind, claim_boundary (synthetic_only), case_id, request_id and component. Identity tokens use ASCII letters, digits, underscore, dot and hyphen. Requests (kind component_request) additionally require:

- required: object mapping each required upstream component to its expected request ID; no self dependency, duplicate request IDs or reuse of the current request ID.
- payload: JSON object with string keys, finite JSON scalars, arrays/objects (depth limit 64); no implicit coercion.

Results (kind component_result) additionally require status, payload and reason. Executed requires a JSON object, including an explicitly empty object, and null reason. Abstained, failed, unavailable and skipped require null payload and a nonblank reason. Unknown or incompatible schemas, additional fields and misbound case/component/request IDs are rejected. Version is explicit and exact; no silent downgrade.

Validate every upstream envelope before checking readiness. Unexpected, duplicate or misbound results raise; missing or nonexecuted required components produce an explicit abstained result with null payload and sorted reason codes. A downstream gate preserves abstention across another component boundary. Returning None means structural readiness only; it is not authority to invoke a component, bypass approval, or treat a result as true. Caller owns globally unique stable request IDs, immutable case/source binding, and component-specific payload/reference checks. No cryptographic source or result byte binding, optional dependency policy, runtime scheduling, timeout, fallback, cross-repository schema, or clinical operational claim is established here.

## Acceptance evidence

Local isolated Python 3.13.5 (not a full checkout; direct Git DNS unavailable). Test-first RED: module absent, expected collection error. GREEN after implementation and additional depth/propagation tests: 44 passed, 69/69 executable statements; command:

```sh
PYTHONPATH=src python -m pytest -q --cov=iatonoesis.component_contracts --cov-report=term-missing tests/test_component_contracts.py
```

Exact tested source Git blob bc0adcdc349ee4545ea5352394b62bd48113e886; test blob 1e8de349cde474558f962d42d25cf48029caad34. Initial hosted full suite passed as recorded below; protected receiving checks remain separate. T09.002–.007 remain held; no source, workflow or clinical qualification.

## Hosted receiving evidence

[CI run 47654999350 / job 146099284102](https://github.com/edithatogo/Iatonoesis/actions/runs/47654999350/job/146099284102) on PR head `4703136fa16d342e5cebca11f8efb3b35ba80a50` and GitHub merge checkout against prior base `8dfb26ef2903e825710aabbe8c0cd676494be0df`: Python 3.15.2, 734 passed, 6 skipped, programme validation and readiness checks passed, coverage upload succeeded. Privacy, community and Codecov patch checks passed on the original head. Both tested source blobs re-read from the PR match the local tests. Serial update now receives canonical acceptance against `bc597e6129a624060f14b649284f1a47e34dad9c`; new exact-head and receiving-main checks remain required. No other task acceptance or dependency change.
