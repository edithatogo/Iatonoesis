# T10.001 — prospective query freeze and complete selective-prediction retrieval (6 December 2026)

Refs #11, #15, #113. Extends [v0.1 protocol](search-protocol-v0.1.0.md) without retrospectively changing its search. [Search manifest](search-role-queries-v0.2.0.json) freezes explicit PubMed strings for all 22 existing role IDs; these role-specific queries have **not** yet been executed. The technical database searches, platform translations and screening remain pending. The metadata retrieval for the existing selective-prediction query is complete as observed on this date: [receipt](search-selective-prediction-v0.2.0.json).

| Stage | Count |
|---|---:|
| Reported hits (one query) | 84 |
| Page 1 / page 2 | 50 / 34 |
| Retrieved unique PMIDs | 84 |
| Duplicate PMID occurrences | 0 |
| Normalized DOI collision groups | 1 |
| Normalized title collision groups | 0 |
| Title/abstract screened | 0 |
| Full text assessed / included | 0 / 0 |
| Awaiting title/abstract screening | 84 |

All previous selective-prediction pilot PMIDs present: true. Query, translated syntax, offsets, counts and citation metadata retained; no abstracts or article text retained. One query is not a completed review; 909 hallucination query hits in the earlier pilot are not all retrieved and cannot be added as unique studies. Citation duplicates and overlapping study families need manual adjudication, and the review does not yet establish primary source capability, model rights or dataset admission. Title and DOI collisions are flags, not exclusions. T10.001 remains partial pending declared search coverage and screening; no canonical acceptance or clinical claims. Next: screen the 84 records using full title/abstract, retrieve remaining hallucination pages in bounded batches, execute the role search manifest with amendments documented, and record full-text and study-family flow. Separate source/rights qualification under T14.
