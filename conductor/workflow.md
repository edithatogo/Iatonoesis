# Workflow

1. Read index, active plan, current main and open PRs. Use one writer per path.
2. Choose a dependency-ready stable task; link its issue. Freeze hypothesis, comparator, inputs, metrics and failure criteria.
3. Add failing acceptance tests before behaviour; run smallest vertical slice and full validation.
4. Capture exact commit, command, versions, dataset hashes, seed, predictions, timing and pass/fail/skip/unavailable; distinguish simulation from clinical evidence.
5. Update canonical programme, plan view, evidence and issue registry together. No unchecked completion or fabricated review. No second maintainer required; required automated checks pass before merge.
6. Recheck receiving main and retain receipts. Negative research outcomes are results, not test failures to hide.

`python -m iatonoesis validate`, `python -m iatonoesis ready`, and `python -m pytest --cov --cov-report=xml` are the initial local commands. More experiment commands are introduced as tasks are implemented. Human scientific review and governance approvals remain independently required when applicable.

## Publication-ready experiment evidence (prospective)

For every new or changed experiment use the [experiment evidence contract](../contracts/experiment-evidence.v0.1.0.md). Freeze exact inputs and pipeline version before execution; record output hashes, raw or governed artifact locations, actual checkout/command/environment, model/data/reference versions, seeds and failed/unavailable attempts. Generate BPMN 2.0, Mermaid process and lineage and logical ERD from the same pipeline. A new version must not overwrite old pipeline or run records. Receive small synthetic run bundles into Git; verify durable external storage for larger authorised results. An expiring CI artifact alone is not durable archival. Bind T13 claims to exact run/metric locators and preserve negative findings. Historical backfill must be labelled retrospective.
