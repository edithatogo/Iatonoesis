# Portable decision fixture JSONL

Use a local synthetic fixture (not real source data, not a vendor training contract). Each input line has exactly dataset, split, data_class, row. Example:

```json
{"dataset":"medhallu","split":"test","data_class":"synthetic","row":{"id":"q-demo","Question":"Invented?","Knowledge":["Fiction"],"Ground Truth":"yes","Hallucinated Answer":"no"}}
```

Run from a checked-out research environment:

```bash
PYTHONPATH=src python -m iatonoesis.lfm_health_jsonl --synthetic fixture.jsonl converted.jsonl
```

Output is one object per decision: dataset, row/group ID, split, schema version, data class, request (state and named choice question), target, and optional opaque media reference. MedHallu input id must be derived from original question identity by a future rights-qualified loader. EyeQ and UWF use a normalized local metadata join (id, patient_id, native label); the upstream CSV/XLSX and media loaders are not yet implemented or qualified. UWF binary overall quality is test-only. MedHal accepts the observed source fields id, source, inner_id, context, statement and boolean label. A synthetic declaration is not an anonymity or permission test. Do not use this CLI for real data.

The converter refuses duplicate keys, nonfinite constants, restricted sources, invalid labels and within-source split leakage; it validates before exclusive output creation, accepts no network/model calls, and is bounded to 4 MiB and 10,000 input lines. Cross-source overlap, actual data admission and vendor-native format remain T20.002 work. Existing CI runs only synthetic tests. Do not upload real data or model adapters from these commands.
