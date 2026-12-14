# Neural guard contract v0.2.0 — prospective engineering amendment

Date: 14 December 2026. Owners: T04.008 / #5 and T06.008 / #7, with
T11 / #12 and T14 / #15. This changes the guard contract for new runs, not
previous datasets, labels, model weights, reported results or clinical policy.
The [original exploratory protocol](core-neural-hybrid-v0.1.0.md) and its
exposed synthetic outcomes remain historical evidence.

## Change and hypothesis

The old E11 guard rejected false `supported` judgments but allowed a learned
`unsupported` or `conditional` judgment when the canonical fictional portfolio
rule returned `unresolved`. The old E17 guard checked the destination allowlist
but allowed an otherwise eligible guess to replace mandatory escalation.

`neural-guard.v2` requires E11 proposals to agree with the existing deterministic
prerequisite judgment. It preserves E17 escalation when the rule has no unique
route. The raw neural arm still records learned proposals. The hybrid arm may
abstain; missing evidence never becomes an observed negative, and an allowlist
alone cannot supply the missing routing evidence. Other existing guards remain.

This is a correctness property of supplied synthetic inputs, not a claim that
these fictional rules are clinically valid. It does not introduce an inference
framework or replace the independent domain oracle. The pure guard module is
stdlib-only so its critical tests run without the optional Torch runtime.
Python is retained at this boundary because the existing training experiment
requires PyTorch; reusable new deterministic providers follow the Rust-first
[portfolio standard](https://github.com/edithatogo/repository-standards/pull/449).

## Compatibility and measurement

- New runs default to `neural-guard.v2`, record `guard_contract` in
  `neural_design`, and use an experiment ID ending in `-guard-v2`.
- `--guard-contract neural-guard.v1` explicitly replays the old behavior.
  The existing 49-digest historical replay selects v1. Historical artifacts
  and the original independent oracle are unchanged.
- Contract selection rejects unknown versions before training. No runtime
  or model failure silently selects the old guard.
- Acceptance fixtures cover all 16 E11 label pairs, missing rule results,
  allowed/disallowed routing under escalation, existing evidence/completion
  vetoes, and explicit legacy replay. These are engineering tests; they do
  not complete T04/T06 scientific acceptance or admit a model.
- A future matched empirical comparison must retain raw/guarded/fallback/
  agreement arms on identical cases and report false resolution of unknowns,
  missed escalation, abstention, coverage and accuracy with paired uncertainty.
  Changed predictions are a new version; never overwrite the v1 result file.
- Full v2 experiment execution requires a new frozen run receipt under the
  existing experiment-evidence contract. This increment runs software tests
  and the existing v1 replay, not a new confirmatory study.

## Modular extension opportunities

Reuse existing Torch for non-frozen neural training and keep handcrafted
numerical baselines as independent references. Keep the independent CQL oracle
and unresolved native runtime discrepancies (361/363) visible until qualified.
Do not replace clinical rules with fuzzy satisfaction or approximate proofs.

A bounded relational-memory challenger may test Lemmalog Boolean derivation
against existing exact fixtures, retaining source identity, explicit missingness
and independent retraction checks. Kolibrie core is relevant only if RDF terms
and temporal stream windows become a demonstrated requirement. Scallop is a
separate research option for learning extraction from logical supervision:
measure gradients/probabilities against a small exact oracle while keeping the
hard downstream gate independent. None is installed by this amendment.

The [versioned pipeline](../evidence/pipelines/T04.008-neural-guard-contract/0.2.0/pipeline.json)
and generated BPMN/Mermaid/lineage views describe the engineering acceptance
path. The declared output is not an execution receipt until actually retained.
