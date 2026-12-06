# T10.001 — prospective literature search and taxonomy protocol v0.1.0

Owner [#11](https://github.com/edithatogo/Iatonoesis/issues/11); T14/#15 and T20/#113 consume qualified sources. Preserve the 22-role [taxonomy](../taxonomy/roles.v0.1.0.json), the existing LeCun and Li anchors and all stable E/B/T identities. The initial [bounded PubMed pilot](search-pilot-20261206.json) is exploratory search refinement, not a completed review.

## Question and inclusion

Identify primary implementations and protocols of task-specialised learned models or explicit deterministic, classical and prompted comparators for the existing functional taxonomy, with healthcare applicability. Include methods with identifiable inputs/outputs, task objectives, data/label provenance, model or algorithm identity, comparator and measurable results (including negative or unavailable outcomes). Catalogue reviews and author proposals separately as discovery leads, not primary performance evidence. Exclude unrelated economic/operations decision models from learned decision-gate comparisons, unidentifiable implementations, opinion-only records from empirical synthesis and duplicates. Preserve conventional decision methods as comparator leads when task matched. Do not exclude negative findings or select by reported accuracy.

## Databases and execution

PubMed biomedical search; IEEE Xplore/ACM and ACL Anthology technical proceedings; arXiv/OpenReview preprints; publisher and official model/data repositories (including Hugging Face) as source/capability and licence evidence, not independent peer-reviewed performance evidence. PubMed pilot exact strings, translated syntax, publication interval and returned PMIDs are retained in the JSON. The first broad decision-model pilot included unrelated decision-economic models; record this limitation and use the narrower selective-prediction and hallucination queries for the bounded first pass. Full taxonomy search must add role-specific synonyms and terms for layout, extraction, graphs, ranking, routing, verification, world models, causal and information/constraint/commitment roles; freeze strings before complete retrieval, use date windows if capped. Other databases are planned, not searched in this receipt. Record exact execution date, database/platform, strings, translated filters, counts, paging and unavailable retrieval. Do not count a provider hit total as retrieved or eligible papers.

Deduplicate exact PMID, normalized DOI, then manually review normalized titles/author/year; link preprint/journal versions rather than double-count independent evidence. Record identification counts per source, retrieved and missing counts, duplicates, title/abstract screening, full-text sought/assessed, reason-coded exclusions and final included records by study family. Keep a versioned amendment log; independent second screening or adjudication where available, document absent independence. No blanket language exclusion without justification; document translation limitations.

## Extraction and evidence taxonomy

Use existing role IDs; distinguish architecture, learned objective, prompted role, deterministic method and workflow composition. Record task, primary citations, revision, availability/licence, provenance, split/contamination, comparator, denominators, calibration, critical errors, resource cost, uncertainty, observed result and claim boundary. Multiple reports of the same training data/experiment form one evidence family. No inference of clinical effectiveness from simulation or vendor report, no first-ever claims without qualified search.

## Bounded execution receipt

Actual first-page PubMed searches on 6 December 2026, publication dates 2019/01/01–2026/12/06, relevance sort, 10 per query, metadata only persisted. First ISO hyphenated dates were rejected and corrected to slash format. Reported counts are search hits, not all downloaded records.

| Query | Reported hit count | Retrieved first page |
|---|---:|---:|
| selective_prediction | 84 | 10 |
| hallucination | 909 | 10 |

Total retrieved 20; duplicate PMIDs 0; unique 20; all 20 await screening. No full text assessed or included. DOI/title/family dedup and complete retrieval remain outstanding. No abstracts reproduced in Git. This is an actual search pilot and prospective protocol preparation only; T10.001 stays partial until the declared search, screening and deduplication requirements are met. No clinical evidence or dataset admission.
