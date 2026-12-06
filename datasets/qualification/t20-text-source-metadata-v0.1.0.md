# T20 initial text-source metadata — 6 December 2026

Owner T14 [#15](https://github.com/edithatogo/Iatonoesis/issues/15); T20 [#113](https://github.com/edithatogo/Iatonoesis/issues/113). [Exact metadata receipt](t20-text-source-metadata-v0.1.0.json). Source revision `4f697c744404ea0261f6304b99acd2c99a116015`. Early preparation only, before formal T14.001/T20.002 admission.

Hugging Face repository metadata and complete pinned file trees plus README text were inspected. No Parquet or patient records accessed. Both repositories public and ungated; this does not establish permission to ingest or redistribute. Counts below are publisher assertions, not independently verified rows.

| Candidate | Exact revision | Advertised rows | Data bytes in tree | Disposition |
|---|---|---:|---:|---|
| [MedHallu](https://huggingface.co/datasets/UTAustin-AIHealth/MedHallu/tree/515060458a945c633debc6fd5baac7764416b724) | 515060458a945c633debc6fd5baac7764416b724 | 10,000 (1,000 labeled-source, 9,000 artificial-source) | 11399904 | first candidate, held |
| [MedHal](https://huggingface.co/datasets/LAMA-WeST/medhal-lf_qafil_bal/tree/3500188ec0691c1d83e2738592ec01a16e7dbcb5) | 3500188ec0691c1d83e2738592ec01a16e7dbcb5 | 442,140 | 1382937268 | second candidate, held |

MedHallu has two train-named configurations, not independent model evaluation splits. The README claims MIT, but no standalone licence file or top-level licence metadata was observed. It derives from PubMedQA; reuse the existing Iatonoesis PubMedQA source review and cross-source leakage audit, not its exposed gold labels as an independent new reference. Resolve original question identity, keep answer pairs and all variants together across configurations; independently audit underlying source and generated negative references. Freeze groups, development/calibration and test roles before fitting. No count of 20,000 independent decisions: each source row supplies a correlated answer pair.

MedHal card declares Apache-2.0 and lists four upstream source families, including augmented clinical notes; underlying rights and privacy lineage remain open. Card reports MedNLI removed. Context may be absent in QA records; for a source-grounded benchmark exclude such examples or prespecify a distinct task. Group source+inner_id, audit overlap and label/reference construction; exclude explanations and gold indicators from inputs. No assertion that supplied splits or generated labels qualify independent validation.

Choose MedHallu first for bounded size and single original source family, contingent on rights and reference admission; no preference based on performance. No raw data acquisition, model calls, training or task acceptance. Git tree object IDs are not payload SHA-256. The later authorized loader must verify exact payload bytes and rights and emit grouped aggregate-only audit receipts. T00.004 and T14.001 remain prerequisites to T20.002.
