# Experiment evidence and visual pipeline contract v0.1.0

Owner T00.007 / #1; T14.004 / #15 and T13 / #14 consume the receipts. Complements, does not replace, [run contracts](run-contracts.v0.1.0.md), canonical tasks, source admission, or the [claim registry](../research/publication/claim-registry-v0.1.0.json).

## Mandatory prospective workflow

For every new or materially changed scientific experiment (including negative, null, failed and unavailable arms), before execution register the stable experiment ID, owning task/issue, protocol, hypothesis, comparator, endpoint and failure criteria. Pin exact source revision, input bytes or immutable source pointer, independent reference/split identities, configuration, software/dependency and model revisions, seeds, resource/rights context. Never silently modify an earlier holdout, benchmark, pipeline or result. Revisions are separate evidence objects; amendments describe why and whether the change occurred before exposure to outcomes.

The initial executable recorder covers local synthetic experiments only. Each pipeline is a versioned JSON definition with input files, ordered stages, artifact dependency IDs, output paths and retention intent. An input snapshot contains canonical SHA-256 of the pipeline and byte SHA-256/size of every declared file. Freeze before execution, verify identical snapshot afterwards. A run includes actual checkout, command recipe, environment, seed map, status and reason, all declared outputs (explicit not-produced state), raw byte SHA-256/size and immutable content-derived run ID. Include observed timing, exit status, dependency locks, device and data/reference receipts as inputs/outputs or environment metadata where applicable. A hash is not a scientific, legal, clinical or completeness attestation. The schema cannot prove execution authenticity or enforce a sandbox.

## Source of truth and storage

- `research/evidence/pipelines/<experiment_id>/<version>/pipeline.json` is the declared workflow. A changed definition receives a new version directory; its canonical SHA-256 independently changes. Store the actual pipeline in every run bundle.
- `research/evidence/runs/<experiment_id>/<run_sha256>/run.json` is the prospective run record. Do not overwrite previous runs. Small synthetic outputs declared `git` (maximum 10 MiB per file) are copied byte-for-byte to `outputs/<artifact_id>` inside the bundle. This prepares a reviewed Git commit, not automatic publication. Actual input bytes should already be pinned in Git or separately governed.
- Larger or restricted outputs: use a separately authorised durable content-addressed store with exact revision/URI, digest, size, rights and retention receipt. `ephemeral_artifact` or `durable_external` is an intention, not evidence of storage. No patient records, protected sources, credentials, restricted licensed weights or other restricted material in public Git. No authorisation for external data/storage is implied.
- CI artifacts alone expire. Receive the bundle into Git (or record verified durable external identities) before representing raw-result archival as complete. Keep raw outputs separate from aggregates and figures. Preserve failures and unavailable arms; never turn unsuccessful execution into a scientific claim.
- Link manuscript claim ID, run SHA-256, exact repository commit/path and output locator (metric/denominator, JSON pointer or row) in the claim registry. Retain historic citations. Publication and independent review gates remain separate.

## Visual representations

From the same validated pipeline JSON generate a Mermaid process diagram, data lineage graph, logical evidence ERD, Markdown view with all three diagrams, and BPMN 2.0 XML with diagram interchange coordinates. The BPMN is a non-executable abstraction of declared stage order, not an observed trace, a claim of parallel scheduling or an official XSD/editor validation. In-memory intermediate IDs need not be persisted; the ERD represents the evidence schema, not clinical dataset entities. For branches/loops or domain entities supplement the logical sequence with study-specific diagrams or extend the versioned schema. Generated views must reproduce exactly; CI tests the versioned pipeline directories.

## Commands

```sh
export PYTHONPATH=src
P=research/evidence/pipelines/T18.001-counterexample/0.1.0/pipeline.json
python -m iatonoesis.experiment_evidence render --pipeline "$P" --out /tmp/diagram-review
python -m iatonoesis.experiment_evidence freeze --pipeline "$P" --out /tmp/inputs.json
# Run exact pinned experiment commands; create execution.json.
python -m iatonoesis.experiment_evidence record --pipeline "$P" --frozen /tmp/inputs.json --execution /tmp/execution.json --out research/evidence/runs
```

Execution JSON fields: run_id, source_commit (40 hex), command (nonempty list of recipe lines), environment (nonempty string map; include timestamps, runtime, run/job locators), seeds (map of nonnegative integers), status (executed/failed/skipped/unavailable), reason (null only for executed), produced_outputs (declared IDs actually produced, all on success). Nonexecuted runs may retain diagnostic/partial bytes but never qualify outputs. Write-once rejects changed content at the same path. Use fresh staging and trusted local workspace. CLI does not run experiments, execute BPMN, determine rights or publish.

## Initial implementation receipt

RED missing module; GREEN 32 focused tests, 172/173 executable statements covered (99%) on isolated Python 3.13.5, including version drift, byte retention, missing outputs, symlink rejection, nonexecuted outcomes, deterministic diagram generation, BPMN XML parsing/DI relationships and committed-profile byte parity. Exact source blob 7e4bf7319c7c9156f08a4d07ed899d4816ee780a; focused test b82b25c9d360e7fd126f9f6f1f97f8ce1f88ebb5; view test e05f663a744ee0109cff3a0d493fb3108b3b9187. Initial T18 and T12 profiles are declarative, not new empirical results. Hosted suite and receiving checks required; T00.007 remains partial pending original dependencies and acceptance criteria.
