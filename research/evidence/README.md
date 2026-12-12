# Versioned experimental evidence

See [evidence contract](../../contracts/experiment-evidence.v0.1.0.md). This supplements existing result and protocol ledgers.

| Pipeline | Version | Existing evidence |
|---|---|---|
| [Finite-domain counterexample replay](pipelines/T18.001-counterexample/0.1.0/README.md) | 0.1.0 | [Hosted receiving receipt](../results/T18.001-receiving-20261206.md) |
| [Paired cost sensitivity](pipelines/T12.002-cost-sensitivity/0.1.0/README.md) | 0.1.0 | [Observed synthetic grid](../methods/workflow-cost-consequence-v0.1.0.md) |

Both include BPMN 2.0 XML, Mermaid process and data lineage, logical evidence ERD and Markdown view. Use normal protected PRs to receive run bundles. The counterexample workflow is the first prospective capture integration. Cost sensitivity has a profile for its next replay; no new cost run claimed.

Existing historical receipts remain immutable; retrospectively inventory actual outputs and provenance without pretending a pre-execution freeze existed. Prioritise raw synthetic results at risk of expiry and high-value negative findings. Explicitly distinguish Git-retained bytes from reproducible or temporarily hosted outputs and unavailable artifacts. Link every manuscript claim to the exact run/metric, not mutable main or undifferentiated CI status.
