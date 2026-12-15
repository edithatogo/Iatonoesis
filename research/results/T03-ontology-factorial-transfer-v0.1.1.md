# T03 — ontology retrieval factorial and transfer: executed receipt v0.1.1

The corrected source-admission path completed the existing MONDO/HPO experiment. Retrieval remained a limiting step, the effect of adding channels differed by ontology and budget, and no fallback threshold qualified. These are retrospective ontology-curation results; they do not select a deployment policy or admit a clinical model.

[Original protocol](../protocols/ontology-factorial-transfer-v0.1.0.md), [source-admission erratum](../protocols/ontology-factorial-transfer-v0.1.1.md), [receiving PR #146](https://github.com/edithatogo/Iatonoesis/pull/146). Owners T03/#4 and T14/#15; T05/#6, T09/#10 and T11/#12 consume the evidence. [Repository-standards #458](https://github.com/edithatogo/repository-standards/issues/458) coordinates the cross-repository work. The earlier six-arm MONDO experiment and its archived results remain unchanged.

## Source freeze and exact artifact

The reviewed source head was `cabcc3cd7516b70eaf0435e3d31b61a606ce4242`. The hosted PR merge checkout was `ed795f1dcb91a4d5cea24acd364982ed92fbdc31`; both commits have tree `b811f65fa5e12adda7d742b755bd9c070e93e516`. [Run 49441489777](https://github.com/edithatogo/Iatonoesis/actions/runs/49441489777), job `152191783439`, completed the existing replay, coverage and artifact-upload steps successfully. Its [artifact 16833867045](https://github.com/edithatogo/Iatonoesis/actions/runs/49441489777/artifacts/16833867045) was downloaded and independently hashed: 13,063 bytes, SHA-256 `3a3f42ec5eeb19a8e15f3e2ec0c7e78fcca5a9835cfe5178d6a53b91dba36b65`.

The [exact aggregate ZIP](../../results/benchmarks/ontology-factorial-transfer-v0.1.1-aggregate.zip) retains the four members below. The [derived summary](../../results/benchmarks/ontology-factorial-transfer-v0.1.1-summary.json) records source/model identities, all test comparisons, denominators, hashes and interpretation limits. Its five `model.files` values use explicit `sha256:<hex>` content identifiers; removing exactly that prefix reproduces every raw companion-file digest. The archive and all metrics are unchanged. This is an additive evidence receipt after the frozen execution; receiving-commit checks remain separate from the observed run.

| ZIP member | Bytes | SHA-256 |
|---|---:|---|
| `result.json` | 69,827 | `d342105984d25060fc26d28900ec7638d9fbdc734eabdb6c08404dfbeb1d500a` |
| `environment.txt` | 568 | `3930af93a5de53085e8b103005d738a0d3c6a573c7d15ca013546a3402958027` |
| `coverage.xml` | 14,582 | `c1628f94e888d87992f2a67e88d164115c59993c17bf8ff98f4cea8a9774d0e9` |
| `SHA256SUMS` | 97 | `6ebf4d5e1ebf655669a725162736c8ed6ffea1b37d9b0a3fbd14691f927b3e5c` |

The internal `SHA256SUMS` matches the received result bytes. All four MONDO and three HPO source byte/hash receipts match the unchanged source-release table except for the independently repaired June HPO hash. The actual SapBERT revision is `090663c3ae57bf35ffe4d0d468a2a88d03051a4d`; its 437,955,508-byte safetensors file matches SHA-256 `a4696930afef9aab296196d3d2142216c44cba24f21b4f285ceca7af21025614`. The archive records five companion-file hashes and five trained-scorer state hashes. Runtime loading used local files, safetensors and disabled remote code. MONDO attribution remains Monarch Initiative, CC BY 4.0; HPO attribution and source terms, and the SapBERT Apache-2.0 declaration, remain as recorded in the original protocol. None establishes clinical or independent-model admission.

The hosted Python 3.13.5 job passed 18 dedicated tests, with 94.46% combined module/test line coverage before replay. Accumulated tests plus real replay covered 379/379 lines (248 source-module lines and 131 test-module lines); branch coverage was not measured. Coverage is engineering evidence. The environment receipt retains actual installed dependencies, including the original NumPy 2.2.6, Transformers 4.57.6, Hugging Face Hub 0.36.0, safetensors 0.6.2 and PyTorch 2.10.0+cpu pins. The earlier local 25-test CPU and 787-pass/six-skip full-suite receipts remain in the erratum.

### Archive privacy review

Supplemental scanning with repository-standards provider `b30b07bcdaa6aebad2c6a57a4d0adc3616dabfe4` covered all seven UTF-8 members across the successful and failed ZIPs. It returned **exit 1**, with two `generic-api-key` findings, zero reviewed nonsecret admissions, and 15 numeric privacy advisories with zero blocking privacy findings. The two secret-pattern matches are in the successful archive's `result.json`, lines 7 and 8: `/model/files/special_tokens_map.json` and `/model/files/tokenizer_config.json`. The original scanner outcome is preserved; it is not reported as automatically clean.

Independent manual review downloaded the [112-byte special-token map](https://huggingface.co/cambridgeltl/SapBERT-from-PubMedBERT-fulltext/resolve/090663c3ae57bf35ffe4d0d468a2a88d03051a4d/special_tokens_map.json) and [198-byte tokenizer configuration](https://huggingface.co/cambridgeltl/SapBERT-from-PubMedBERT-fulltext/resolve/090663c3ae57bf35ffe4d0d468a2a88d03051a4d/tokenizer_config.json) from the immutable author revision. Both returned HTTP 200 and both independently recomputed file digests exactly matched the flagged archive fields. This establishes the two matches as public companion-file content digests. The numeric advisories map to model size, retrieval/contrast statistics and elapsed time; their value-free field coordinates are retained in the summary's `privacy_receipt`, together with exact ZIP/member identities and the two publisher-byte checks.

Neither archive, the scanner configuration nor the review registry was changed. The derived summary labels all five companion hashes explicitly as `sha256:<hex>` and preserves exact parity after prefix removal. The required scan of the actual staged receipt is separate from this supplemental/manual archive review and must pass on the receiving commit; this note does not declare that check passed.

## Evaluated populations

All eligible added direct assertions between old active terms remained in the reference. One hash-selected unchanged term per changed term supplied the retrospective control stratum. Candidate generation used historical names/graph and never inserted future gold edges. The 1:1 changed/unchanged sampling is outcome-enriched and does not estimate assertion-change incidence.

| Ontology / partition | Release transition | Changed | Unchanged | Queries | Eligible edges | New-endpoint edges excluded | Observed seconds |
|---|---|---:|---:|---:|---:|---:|---:|
| MONDO / development | 2025-06-03 → 2025-09-02 | 168 | 168 | 336 | 188 | 174 | 309.683 |
| MONDO / calibration | 2025-09-02 → 2025-12-02 | 91 | 91 | 182 | 106 | 205 | 26.007 |
| MONDO / test | 2025-12-02 → 2026-02-03 | 42 | 42 | 84 | 47 | 55 | 14.295 |
| HP / calibration | 2025-11-24 → 2026-06-23 | 148 | 148 | 296 | 153 | 817 | 173.606 |
| HP / test | 2026-06-23 → 2026-09-01 | 29 | 29 | 58 | 29 | 78 | 13.985 |

Partition time combines embedding, candidate preparation and comparison; it excludes source acquisition and initial encoder loading. It is not per-arm latency or measured human review time. HPO used the MONDO-trained scorer weights without HPO fitting. Shared source knowledge and public/pretraining exposure prevent treating that transfer as biological or pretraining independence.

## Complete retrieval factorial

L is historical lexical retrieval, S is the existing SapBERT semantic channel, and G is historical graph retrieval. `none` is deterministic random fill. Cells below are recovered eligible assertions, retaining the same denominator across all eight channel combinations at each budget.

| Channels | MONDO cap 16 / 47 | MONDO cap 32 / 47 | MONDO cap 64 / 47 | HPO cap 16 / 29 | HPO cap 32 / 29 | HPO cap 64 / 29 |
|---|---:|---:|---:|---:|---:|---:|
| none | 0 | 0 | 0 | 0 | 0 | 0 |
| L | 4 | 6 | 8 | 7 | 8 | 17 |
| S | 8 | 10 | 11 | 16 | 19 | 27 |
| LS | 9 | 11 | 14 | 13 | 21 | 24 |
| G | 13 | 19 | 19 | 14 | 14 | 14 |
| LG | 10 | 17 | 23 | 9 | 21 | 26 |
| SG | 11 | 16 | 22 | 17 | 24 | 28 |
| LSG | 11 | 16 | 24 | 16 | 22 | 26 |

Every MONDO arm used 1,344, 2,688 and 5,376 candidates at caps 16, 32 and 64; corresponding HPO totals were 928, 1,856 and 3,712. These are matched candidate budgets within each ontology/cap, not matched compute. The fixed reranking pool, LSG:32, recovered **16/47 MONDO assertions (34.04%)** and **22/29 HPO assertions (75.86%)**. Its **31 MONDO and seven HPO misses** remain in every end-to-end recall denominator and cannot be repaired by reordering that pool.

Adding channels did not uniformly help at a fixed cap. MONDO G:32 recovered 19/47, while LSG:32 recovered 16/47. HPO SG:32 recovered 24/29, while LSG:32 recovered 22/29. At cap 64, LSG recovered 24/47 MONDO and 26/29 HPO assertions; HPO SG:64 and S:64 recovered 28/29 and 27/29 respectively. These contrasts preserve observed regressions and budget dilution. They are not a test-selected production policy.

All seven prespecified factorial contrasts at each cap are retained. The signed eight-cell contrast is divided by four; interactions use that normalization rather than an unscaled difference-of-differences. At cap 32, average G-presence versus G-absence changed recall by +0.2181 in MONDO and +0.2845 in HPO; the S contrasts were +0.0585 and +0.3707. The S×G contrasts were negative (-0.1011 and -0.1810), consistent with the need to assess combinations at their stated budgets. These are descriptive contrasts without independent source-family uncertainty.

## Reranking the identical LSG:32 pools

`neural` is the existing graph-feature MLP; `no_graph` is its graph-feature ablation (lexical features retained). `gnn` is the existing two-layer message-passing scorer, and `gnn_zero` removes its messages. MRR divides by all queries, including unchanged rows whose reciprocal rank is zero. Recall divides by all eligible added assertions. Confirmed top-one counts divide by queries when interpreted as a proposal rate.

| Ontology | Arm | MRR | Recall@1 | Recall@5 | Recall@10 | Confirmed top-one / queries |
|---|---|---:|---:|---:|---:|---:|
| MONDO | hybrid_rule | 0.019833 | 0.000000 | 0.021277 | 0.127660 | 0/84 |
| MONDO | linear | 0.021902 | 0.000000 | 0.063830 | 0.148936 | 0/84 |
| MONDO | neural | 0.037712 | 0.000000 | 0.148936 | 0.234043 | 0/84 |
| MONDO | no_graph | 0.036640 | 0.021277 | 0.063830 | 0.191489 | 1/84 |
| MONDO | semantic | 0.040286 | 0.042553 | 0.085106 | 0.127660 | 2/84 |
| MONDO | gnn | 0.033785 | 0.000000 | 0.127660 | 0.212766 | 0/84 |
| MONDO | gnn_zero | 0.029959 | 0.000000 | 0.106383 | 0.212766 | 0/84 |
| HP | hybrid_rule | 0.078946 | 0.068966 | 0.206897 | 0.275862 | 2/58 |
| HP | linear | 0.089846 | 0.103448 | 0.241379 | 0.344828 | 3/58 |
| HP | neural | 0.114182 | 0.103448 | 0.344828 | 0.482759 | 3/58 |
| HP | no_graph | 0.071731 | 0.068966 | 0.172414 | 0.310345 | 2/58 |
| HP | semantic | 0.115309 | 0.137931 | 0.310345 | 0.379310 | 4/58 |
| HP | gnn | 0.057516 | 0.034483 | 0.206897 | 0.344828 | 1/58 |
| HP | gnn_zero | 0.029831 | 0.000000 | 0.034483 | 0.103448 | 0/58 |

The message-passing scorer exceeded its zero-message ablation in MRR on both ontologies, but did not exceed the semantic or MLP scorers. It confirmed zero MONDO top-one proposals and one HPO proposal. On HPO its MRR (0.057516) was below the hybrid rule scorer (0.078946). The MLP recovered 14/29 HPO assertions in its first ten candidates versus the semantic scorer's 11/29; the semantic scorer had slightly higher MRR and four confirmed top-one proposals versus three. On MONDO, semantic scoring confirmed only two of 84 top-one proposals; the MLP and GNN confirmed none. No arm establishes a general or clinically useful advantage.

The original six-arm MONDO replay used different release windows and changed-only queries. Its MRR values must not be treated as directly comparable to this outcome-enriched replay. The present aggregate does not retain per-query predictions or paired uncertainty estimates, so no new confidence intervals or case-level error attribution are inferred.

## Review budgets and calibration holds

Actual top-one review budgets were 21/42/63/84 queries for MONDO and 14/29/43/58 for HPO, corresponding to floor-rounded 25/50/75/100% upper budgets. Counts below are confirmations; all other reviewed proposals remain unconfirmed.

| Arm | MONDO confirmations at 21 / 42 / 63 / 84 reviews | HPO confirmations at 14 / 29 / 43 / 58 reviews |
|---|---|---|
| hybrid_rule | 0 / 0 / 0 / 0 | 1 / 2 / 2 / 2 |
| linear | 0 / 0 / 0 / 0 | 1 / 2 / 2 / 3 |
| neural | 0 / 0 / 0 / 0 | 0 / 1 / 2 / 3 |
| no_graph | 0 / 0 / 1 / 1 | 2 / 2 / 2 / 2 |
| semantic | 0 / 1 / 2 / 2 | 2 / 2 / 3 / 4 |
| gnn | 0 / 0 / 0 / 0 | 0 / 0 / 1 / 1 |
| gnn_zero | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |

**All 14 ontology-by-arm fallback records have a null threshold and zero activations.** The rule arm has no self-disagreement proposals. Every challenger returned the no-fit-threshold receipt: no threshold on the fixed grid satisfied the fit requirements. Consequently these actual outputs contain eligible fit/confirmation counts, not a selected threshold or a reported confirmation-stage Wilson bound. No confirmation-stage bound was invented or retroactively recomputed from missing error counts.

| Challenger | MONDO fit / confirmation eligible | HPO fit / confirmation eligible |
|---|---|---|
| linear | 48 / 44 | 73 / 76 |
| neural | 48 / 42 | 78 / 77 |
| no_graph | 45 / 41 | 66 / 67 |
| semantic | 54 / 53 | 77 / 74 |
| gnn | 69 / 59 | 92 / 91 |
| gnn_zero | 67 / 57 | 92 / 91 |

All MONDO confirmation subsets contain fewer than the required 60 proposals even before a confidence cutoff; four of its six challengers also have fewer than 60 fit proposals. HPO has at least 60 eligible proposals in both subsets for each challenger, but still selected no fit threshold. The protocol's minimum counts and unconfirmed-rate bound remain intact. Abstention is not a correct prediction, and a missing later ontology edge is not a proven clinical falsehood.

## Preserved failed execution and remaining gates

The exact [previous failed ZIP](../../results/benchmarks/ontology-factorial-transfer-47486568796-failed.zip) retains run [47486568796](https://github.com/edithatogo/Iatonoesis/actions/runs/47486568796), artifact `15918569683`: 2,094 bytes, SHA-256 `28fb0321bb157a9ff8533b93c1bc0a5101c959c4b59bc56f8c77f3095ffb0e96`. Its environment records actual checkout `c224446f79333ee7c93e15d398f198e7cb0ac484` for submitted head `874726acfbbed920048bac8f43a114d2e817d140`. Its 49-byte result is exactly the failed `ValueError` payload, SHA-256 `54bec78ab1038333f1ab69c0b17399ae1254f7320aa89892c577e0d968b98a1f`; the hosted log identifies source integrity mismatch. It has no scientific metrics. Earlier failed runs 45836012517 and 45837674026 remain linked in the erratum; none is relabelled successful.

This receipt preserves aggregates and identity hashes, not raw ontologies, individual ranked predictions or trained tensors. The five transition populations and small test references do not support independent clinical or source-family generalization. A further experiment would need a separately frozen question and source split, preserved unknowns and calibration requirements, and no test-selected policy. Existing deterministic hierarchy oracles remain appropriate for exact computable questions. These results do not justify adding another reasoning engine, replacing a domain oracle, admitting a clinical model or accepting canonical T03/T14 tasks.

## Metric locators

All pointers below refer to `result.json` inside the exact aggregate ZIP; `{O}` is `MONDO` or `HP` and `{A}` is the arm. Partition, channel, cap and contrast values are those listed above; review indices are 0–3. Population, prediction and pool hashes are retained with the metrics.

| Claim / denominator | JSON pointer |
|---|---|
| Changed, unchanged, eligible and excluded population | `/results/{O}/partitions/{partition}` |
| Retrieval hits, all eligible gold, candidate count and pool hash | `/results/{O}/factorial/test/{channels}:{cap}` |
| Fixed reranking ceiling and misses | `/results/{O}/factorial/test/LSG:32` (`hits/gold`, misses `gold-hits`) |
| MRR query denominator, edge recall denominator and predictions hash | `/results/{O}/arms/{A}/metrics` |
| Reviewed, confirmed and unconfirmed counts | `/results/{O}/arms/{A}/review/{index}` |
| Null thresholds and calibration/activation counts | `/results/{O}/arms/{A}/fallback` |
| Normalized factorial contrasts | `/results/{O}/test_factorial_effects/{cap}/{contrast}` |
