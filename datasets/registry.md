# Candidate data register — not yet qualified

Public accessibility does not equal redistribution rights or ethical exemption. All entries are candidates, no bytes downloaded or checksums verified. T14/#15 owns qualification before ingestion. Record authoritative version, retrieval date, license/terms, data grain, schema, SHA-256, source limitations and split method. Do not commit large/raw data or credentialed sources.

| Source | Locator | Intended tasks | Qualification limitation |
|---|---|---|---|
| PhysioNet Sepsis Challenge 2019 | https://physionet.org/content/challenge-2019/1.0.0/ | R09 R11 R20 | Verify cohort/site IDs, permissions, missingness, no causal claims |
| 4TU Sepsis Cases | https://doi.org/10.4121/uuid:915d2bfb-7e84-49ad-a286-dc35f063a460 | R13 R18 R21 | Event logs do not identify counterfactual rescue outcomes |
| 4TU Hospital Billing | https://research.tue.nl/en/datasets/hospital-billing-event-log/ | R13 R17 | Administrative events not clinical truth |
| Synthea | https://github.com/synthetichealth/synthea | R09 R19 R21 | Pin generator/revision; synthetic realism is limited |
| AIHW MyHospitals API | https://www.aihw.gov.au/hospitals/other-resources/myhospitals-api | R12 R20 | Facility attributes not real-time availability |
| CMS Provider of Services | https://data.cms.gov/provider-characteristics/hospitals-and-other-facilities | R12 R20 | US capability proxies; qualify version and rural definition |
| NHS UEC situation reports | https://www.england.nhs.uk/statistics/statistical-work-areas/uec-sitrep/ | R10 | Aggregate passive forecasting; intervention effects not identified |
| CDC FluSight | https://github.com/cdcepi/FluSight-forecast-hub | R15 R20 | Verify vintage availability; truth not underlying incidence |
| HL7 CQL | https://github.com/HL7/cql | R17 R19 | Verify code/examples license and executable oracle |
| CQL execution | https://github.com/cqframework/cql-execution | R19 | Pin version; independent reference logic |
| ClinicalTrials.gov | https://clinicaltrials.gov/data-api/api | R14 R22 | Observational trial metadata not experimental counterfactuals |
| GEO | https://www.ncbi.nlm.nih.gov/geo/ | R14 R22 | Check individual study terms, overlap, biological independence |
| OpenAlex | https://openalex.org/ | R03 R07 R22 | Metadata not evidence quality or causal truth |
| WILDS Camelyon17 | https://wilds.stanford.edu/ | R20 | Larger compute/data; defer until lightweight benchmark |
| HSSIB | https://www.hssib.org.uk/ | R18 | Public findings not causal oracle; qualify rights and avoid personal attribution |
| OHO reports | https://www.oho.qld.gov.au/ | R18 | Same restrictions; no redistribution assumed |
| MIMIC-IV demo | https://physionet.org/content/mimic-iv-demo/2.2/ | integration smoke | Small demo only, no free-text notes; full MIMIC requires credentialing and is out of scope |
| Synthetic executable rules, rosters, event logs and causal simulator | repository-generated | R10 R12–R19 R21 | Define generator, seed, oracle, equivalence checks and held-out families |

For original eight tasks use rights-cleared synthetic document/graph/decision/evidence/verification fixtures first; identify independent public task datasets in T01–T08 and qualify through T14. No dataset accepted by listing alone.

## Core comparative candidates

See [machine-readable B01–B16](../contracts/benchmark-candidates.v1.json), [study design](../research/comparative-study.md), and [TrialGPT qualification receipt](qualification/trialgpt.v0.1.0.md). TrialGPT source and schema reviewed, but byte hash, row integrity, rights for underlying source components and frozen split remain open; the candidate is not qualified for ingestion or redistribution.

## Frontier replication extension (not accepted)

[Role and dataset extension](../research/frontier-replication-extension.v0.1.0.md). Historical candidate statuses above are not current qualification claims; see dated evidence ledgers. New candidates and 2012 source adapter are registered separately.

## Diabetes readmissions (B07; not accepted)

[Protocol and acquisition receipt](../research/protocols/b07-diabetes-readmission-v0.1.0.md); [canonical UCI mirror](https://huggingface.co/datasets/edithatogo/uci-diabetes-130-us-hospitals/tree/3fb7f71669f644b0e6bbd2a8069517e0c373c4bf); [readmission source catalogue, 25 records](https://huggingface.co/datasets/edithatogo/iatonoesis-readmission-sources/tree/a92bd454bb4f8b6e03619e098a4e92412df753d8). T14/#15 owns qualification; T04/#5 owns the decision benchmark. Source-specific rights and institutional gates remain open. UCI derivatives are not independent cohorts; MIMIC demo variants are the same source family. No data rows are stored here.

### Independent B07 source candidate RD02

[Candidate qualification](qualification/b07-rd02.v0.1.0.json): Zenodo 5022301, CC0 source record, publisher MD5, bounded aggregate-only audit. Not an admitted dataset or archived mirror. Different follow-up horizons.

## Optional B07 multi-cohort/outcome sources and OMOP

[Source/task matrix](../contracts/b07-hospital-outcomes.v0.1.0.json), [catalogue v0.3.0](https://huggingface.co/datasets/edithatogo/iatonoesis-readmission-sources/tree/4f17e98d241abaf8de0c741bd032ce034db9c040). RD26 SPARCS 2024 and RD27 MIMIC-IV OMOP demo are new metadata pointers; no raw files acquired. Existing source families, rights, granularity and temporal limitations preserved. Non-readmission outcomes and non-diabetes cohorts optional. No pooling admission.

### B07 OMOP source mapping implementation

[RD27 v0.9 qualification](qualification/b07-rd27.v0.1.0.json) records the matching historical ETL release, native subset audit scope and explicit rights/vocabulary gaps. [B07 projection receipt](../results/benchmarks/b07-omop-projection-engineering-v0.1.0.json) records tested non-CDM encounter representation. No new raw archives or mapped concepts.

### RD02/RD03 publication-level qualification supplement

[Exact catalogue receipt](https://huggingface.co/datasets/edithatogo/iatonoesis-readmission-sources/blob/0182cd6afc266945b94b4181d13a5398167c769d/qualification/rd02-rd03-publication-feasibility-v0.1.0.json). Published aggregate event support, follow-up losses and source-specific model scope; RD02 low-dimensional penalised comparator, RD03 frequency-weighted representation. No codebook or RD03 file acquisition; no additional patient data or admission.

### Actual B07 source audit results

[UCI/RD27 aggregate receipt](../results/benchmarks/b07-omop-source-audit-v0.1.0.json), [RD27 qualification v0.2.0](qualification/b07-rd27.v0.2.0.json), [pinned catalogue](https://huggingface.co/datasets/edithatogo/iatonoesis-readmission-sources/blob/45cedba366229c98695e36ca7490e61a04228202/qualification/b07-omop-source-audit-v0.1.0.json). Actual public-source projection and selected native 5.3.1 table audit passed; no raw mirror, vocabulary or CDM conformance, clinical admission or independent validation.

### RD03 failed source acquisition receipt

[Exact attempt receipt](qualification/b07-rd03-attempt-v0.1.0.json). Publisher metadata gate failed; no raw files or weighted structure verified. Optional source remains not admitted.
