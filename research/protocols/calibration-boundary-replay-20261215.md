# Calibration boundary and exact-model replay amendment

Date: 15 December 2026. Existing owners: T03 / #4, T05 / #6, T07 / #8,
T09 / #10 and T14 / #15. Integration:
[repository-standards #460](https://github.com/edithatogo/repository-standards/issues/460).
This amendment is written before the repaired source is published or its
automatic replay workflows execute. Earlier benchmark outcomes are already
exposed; this is an engineering regression replay, not a new blinded experiment.

## Defect and scope

The ontology and whole-corpus SciFact calibration helpers count `False` values
as unconfirmed outcomes. Without validating the input domain, `None` or a
string such as `unconfirmed` can evade that count and allow a threshold. The
cited-pool SciFact helper instead sums outcomes: missing/string values raise a
type error there, but numeric outcomes or infinite confidence can qualify.
The shared preflight requires exact Boolean outcomes, finite non-Boolean numeric scores,
materialized score/outcome pairs and valid declared limits before any threshold
selection. Both fit and confirmation partitions are checked, including when
fitting would return no threshold. Each existing grid, Wilson computation,
minimum count, target, selection order and valid-input output shape is retained.
The existing external NER caller reuses the SciFact gate and therefore receives
the same validation without another implementation.

The cited-pool SciFact runner also resolved the publisher's current model
revision at each execution. Its original received result explicitly required
future exact replays to select the observed revisions. Both SciFact runners now
share those already executed revision, weight-size and digest declarations and
reject metadata drift before loading. This selects no new model and changes no
training, split, label, reference, candidate pool or calibration threshold.

## Existing protocols and immutable inputs

| Existing replay | Governing protocol | Input and comparison retained |
| --- | --- | --- |
| Ontology factorial and GNN transfer | [v0.1.0](ontology-factorial-transfer-v0.1.0.md) and [source erratum v0.1.1](ontology-factorial-transfer-v0.1.1.md) | All seven existing MONDO/HPO release byte/hash pins; existing source-derived splits and controls; caps 16/32/64; existing feature, semantic and neural comparators. |
| SciFact cited-pool pretrained comparison | [v0.1.0](scifact-external-pretrained-pipeline-v0.1.0.md) | Original 3,115,079-byte publisher archive, SHA-256 `11c621288d41ac144d29b13b0f8503b3820b7d6e8b1f6ff24dff335c196d76be`; existing component exclusions, development/calibration/test assignments, cited pools and four classifiers. |
| SciFact whole-corpus verification | [v0.1.0](scifact-open-verification-v0.1.0.md) | Same publisher archive and existing split derivation; all 24 arms, cap eight, sentence-set confirmation and original disjoint fit/confirmation design. |

The source/reference provenance, rights distinctions, public-label exposure,
possible pretraining overlap, dependent ontology references and absence of
clinical reference admission remain as stated in those protocols. No source
text, model weights or new labels are added to public Git.

| Model | Exact previously observed revision | Safetensors SHA-256 | Bytes |
| --- | --- | --- | ---: |
| `cross-encoder/nli-distilroberta-base` | `b14d131f9d32668a5e6a982729b57ff6ed5dfcbd` | `9df3eb5d37118f952f4ba4fb46fde6889e3a9ccedeee0bad09b0110fc64c5c29` | 328,499,560 |
| `cross-encoder/ms-marco-MiniLM-L6-v2` | `233902d25c440f23af6f7d6e94d2946bac0bee0a` | `821d1aa69520101d6e0737f78a042ae25b19e5cb9160701909d10434f4aeb0ae` | 90,870,598 |
| `cambridgeltl/SapBERT-from-PubMedBERT-fulltext` | `090663c3ae57bf35ffe4d0d468a2a88d03051a4d` | `a4696930afef9aab296196d3d2142216c44cba24f21b4f285ceca7af21025614` | 437,955,508 |

The first two identities and exact sizes were independently recovered from the
original [SciFact freeze](https://github.com/edithatogo/Iatonoesis/actions/runs/45811355777/artifacts/15112698149)
on 15 December. Its 30,619-byte original ZIP has SHA-256
`b0c15678940e3c43c76922ff9fc2e172b45fb8e61cbdb64297e34bd92c8f8d61`,
and `freeze.json` has SHA-256
`ab452560041235ca77e30925d034a28daac499c4bd0c93e38c544e6a7d9eb570`.
They match the previously [received result](../results/T05-T07-T09-scifact-external-pretrained-v0.1.0.md).
SapBERT's unchanged loader resolves its existing `090663c` prefix before
downloading the resolved immutable revision and verifying exact weight bytes.
The full revision above is also required by the replay comparison; this repair
does not add a new full-revision equality guard to that loader. Local-only model loading,
safetensors and `trust_remote_code=False` remain required.

## Freeze, execution and failure criteria

Before opening the receiving PR, freeze the exact repaired source commit/tree
and byte hashes of the four changed source modules, their directly reused
`mondo_temporal.py` dependency, this amendment, the three original protocols,
the ontology erratum and the three unchanged workflow files. Record that
prospective identity on #460 and the receiving PR. The hosted checkout may be
a GitHub synthetic merge; record its actual commit/tree and prove the frozen
source bytes match before attributing its results to the repair.

Use only the existing three same-repository PR workflows and their existing
Python 3.13.5, CPU-only dependency pins, fixed seeds, time limits and coverage
gates. Their acquisition steps still verify actual input/model bytes. No new
workflow, inference endpoint, paid runtime, threshold search or dataset is
introduced. The external NER source is not changed and its scientific workflow
is not newly dispatched; its reused gate is covered by synthetic regression.

For valid original inputs, compare the new outputs with the retained original
receipts: source/model/split identities, pool and prediction hashes, learned
weight hashes where recorded, all denominators, metrics and fallback decisions.
Elapsed times, checkout identity and coverage differences caused by added
validation are reported separately. Do not exclude a changed scientific field
as noise or tune a parameter to restore a preferred outcome. An integrity,
runtime, coverage or semantic-comparison failure remains a failed execution or
an unresolved regression until its cause is evidenced.

Receive each exact ZIP, byte/member hashes, actual run/job/environment and any
failed attempts into the existing reviewed central evidence path before
claiming archival. Preserve all prior archives and results byte-for-byte. This
bounded repair reuses the existing public benchmark receipt route; the local
synthetic-only experiment recorder is not widened to claim external execution.
Engineering qualification does not close the canonical research tasks, admit a
fallback/model, establish clinical safety or deploy a service.
