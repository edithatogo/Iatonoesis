# T00.006 / T20.001 — B07 native-runtime and explicit-dispatch reconciliation

Refs [#1](https://github.com/edithatogo/Iatonoesis/issues/1), [#5](https://github.com/edithatogo/Iatonoesis/issues/5), [#113](https://github.com/edithatogo/Iatonoesis/issues/113). Receiving base `c57c0f7ad0570548d13904b24c869919330735fa`. Reuse existing adapters and historical receipts; no newly executed native model, source retrieval, package installation, weights or external clinical data.

## Existing evidence and limits

| Arm | Exact existing evidence | Remaining runtime gap |
|---|---|---|
| CatBoost CPU 1.2.8 | [Native synthetic repeat](../../../results/benchmarks/b07-synthetic-catboost-v0.1.0.json), blob 1d4a18de69ee0305ff049b48df6c251b5336d07d; two byte-identical local aggregate results; version and Apache-2.0 metadata | Full exact dependency artifact lock, observed memory/latency budget and enforced isolation not established |
| TabICLv2 2.2.1 | [Historical native receipt](../../../results/benchmarks/b07-synthetic-tabicl-v0.1.0.json), blob b164801fe159d649e4da6a8d14d2e51c7d6260de; pinned weight verified, original strict byte repeat failed; later numerical diagnostic within proposed tolerance | Do not replace historical failure with retrospective pass; fresh prespecified repeat and complete resource/isolation qualification remain needed |
| TabPFN v2 (10.3.0 library) | [Native receipt](../../../results/benchmarks/b07-synthetic-tabpfn-v2-v0.1.0.json), blob e6795110c3f276a4a8793639c5751915cdc4291f; exact pinned 29,009,539-byte checkpoint, no unsafe globals observed and byte-identical two aggregate outputs; attribution retained | Complete runtime artifact lock, resource measurement and enforced offline execution/rights use remain separate |
| d1-2B | [Verified full-snapshot receipt](../../../results/benchmarks/b07-d1-full-snapshot-actual-v0.1.0.json) and [T20 runtime preflight](../20-lfm-health-decisions/runtime-preflight-20261206.md) | No native inference; legal-entity/use and licence determination, verified local immutable snapshot, reviewed dependencies and OS isolation, actual local hardware and bounds held |

The prior synthetic timings in #135 are for deterministic template evaluation only, not for these learned models. No comparative scientific superiority established. Existing runtime receipts include specific model/source hashes or fixed package versions, but none of the above proves all of T00.006's acceptance criteria. Keep T00.006 and T20.001 partial; do not manufacture a full offline or clinical acceptance.

## Correct accidental native and data acquisition triggers

The exact receiving workflows for B07 CatBoost, TabICL, TabPFN and source audit allowed automatic same-repository PR runs, including native package/model downloads or source retrieval. This conflicts with the explicit opt-in boundary in AGENTS.md and can cause unnecessary compute on ordinary engineering PRs. Remove only the PR trigger and same-repository exception; retain workflow_dispatch and its explicit job guard. All execution steps, exact pins, timeout, read-only permissions and historical evidence remain byte-identical. Existing d1 source and external audit workflows are already manual only. Normal required CI still runs on pull requests. Actual static checks on retrieved exact files: four old configurations rejected; all six proposed/unchanged B07 configurations passed; core CI event line unchanged. Repository regression tests added; full hosted test execution pending. No native/manual dispatch invoked.

- .github/workflows/readmission-catboost.yml original blob `8e5e9425a2865294bfa142eea766bbe25e9f7f48` — same execution steps, manual trigger only.
- .github/workflows/readmission-tabicl.yml original blob `499b0827568e981bfee4c8a07c5c6527f6d299e9` — same execution steps, manual trigger only.
- .github/workflows/readmission-tabpfn.yml original blob `b9847ae63ea245f437fb5a8ebe88b0371d0750cc` — same execution steps, manual trigger only.
- .github/workflows/readmission-source-audit.yml original blob `4b18094d17004a2672d8b2a597d13ec3946e80a4` — same execution steps, manual trigger only.

The hosted historic model workflows still audit network rather than enforce an OS-level offline sandbox; manual dispatch is not permission to execute. Any later run must be separately authorised and resource-bounded. No new runtime or alternative broker. This is a narrow B07 trigger correction, not a full audit of every acquisition workflow. T20.011 remains gated; no connected local devices observed on recheck. T20.009 native schema and semantics are separate from broker dispatch; no shared rcagent allocation or production write.
