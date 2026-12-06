# d1-2B pinned-source review and native execution gates

Status: partial static review and local integrity-verifier engineering; no approval to execute. Model: LiquidAI/d1-2B at 8d1a2371d74692795ed438fef5c425f2978c80f0. [Source manifest](b07-d1-2b-source-manifest-v0.1.0.json) and [verified metadata receipt](../../results/benchmarks/b07-d1-source-metadata-v0.1.0.json). All 26 custom Python files were retrieved as text via the HF connector at the exact revision, complete (not truncated), and their UTF-8 Git blob sizes/IDs independently matched to the manifest. Lexical inspection of imports/calls plus targeted source-path reading is not exhaustive code/security review; no Python from the source executed or copied into this repository. The exact source remains at the publisher.

## Reviewed execution surfaces

- config.json auto_map resolves custom D1Model and native_lfm3_vl config. modeling_d1_lfm3_vl.py uses Lfm3SystemOne and the VL backbone. modeling_d1.py delegates from_pretrained, lazily resolves calibration and tokenizer via cached_file/AutoTokenizer (engine, lines 36–55); local_files_only on the top-level load is insufficient to isolate downstream reads. Use a verified local directory, offline Hub/Transformers, and an enforced no-network sandbox, not just environment flags.
- lfm3.py (lines 26–106) modifies module state via sys.modules, patches convolution functions, registers forward hooks; fuse_projections also changes runtime modules. native_lfm3*.py register classes with Transformers. Run custom code in a new disposable interpreter, never an application or privileged process.
- runner.py (lines 51–91, 252–306) reads an environment override, enables local/LiquidAI custom processor loading, and can compile the forward path. Do not use media, audio, video, compilation, fused GPU kernels or model-supplied tools in the first smoke. integrations_lfm3.py has optional Triton kernels; dependency/runtime imports and vendored code provenance must be qualified, even for CPU text-only.
- media.py (lines 155–188) can open local image/audio files, NumPy arrays and delegate audio loading. Only pass the repository's generated text and named questions through the existing evaluator; no arbitrary file paths, media inputs, user content, credentials or patient records. This restriction reduces exposure but is not a security proof.
- calibration.py reads JSON; it is publisher calibration, not independently clinically validated probabilities.

The publisher card recommends Transformers >=5.19, torch, torchvision and Pillow, FP32 for CPU and BF16 for accelerators. Config reports 5.19.0. Do not substitute a different checkpoint or broaden trust. The 1.918B parameters require approximately 7.67 GB just for FP32 parameters (before duplicated allocations, activation, framework and fusion overhead). First qualify memory, time, disk and runtime with a one-case text-only smoke on an approved isolated CPU environment; retain peak RSS, wall time, actual package versions and hashes. Then evaluate all 54 cases only within the authorised resource budget; no paid compute by default. Current isolated tool environment has torch 2.10.0+cpu, torchvision 0.25.0+cpu, Pillow 12.3.0, safetensors 0.7.0, huggingface-hub 1.16.1 and NumPy 2.3.5; Transformers and tokenizers are absent. Local DNS to model/source hosts fails. No gh CLI or connected native dispatch route available in this environment.

## Full snapshot integrity

Use the clean, regular-file directory containing precisely the 36 manifest members with the two full LFS payloads, not raw pointer files, not symlinks and no cache/extra files. A later acquisition must be explicit, use the pinned revision and verify the actual bytes of the 3,836,417,920-byte safetensors and 17,908,258-byte tokenizer against the prior verified LFS pointers. No new download in this change.

From repository root, with a local staged snapshot:

```bash
PYTHONPATH=src python -m iatonoesis.readmission_d1_snapshot \
  /path/to/clean_snapshot \
  research/runtime/b07-d1-2b-source-manifest-v0.1.0.json \
  results/benchmarks/b07-d1-source-metadata-v0.1.0.json \
  /path/outside_snapshot/d1-integrity.json
```

The verifier pins both checked-in evidence files by their Git blob and size, verifies small source bytes, streams full LFS payloads using the existing source integrity helper, records package versions without imports and never unlocks execution. No TOCTOU protection against concurrent modification; subsequent authorised loading must use an immutable/read-only isolated snapshot.

## Remaining gates before native loading

1. Attributable source/dependency/security review of exact revision and resolved runtime package artifacts, including vendored kernels, dynamic code and import-time modifications; no arbitrary trust_remote_code call in current environment.
2. LFM Open License v1.0 section 5: commercial rights limited by annual revenue threshold of USD 10 million; qualified non-profit noncommercial/research use exception. Determine the acting legal entity and intended use; no institutional licence assertion or acceptance on behalf of others. No model redistribution.
3. Acquire and verify actual full snapshot, exact runtime/dependency lock, resource and isolation receipt (read-only model, no network, no secrets, bounded time/memory). Installed versions and static source inspection are not dependency integrity or isolation approval.
4. With separate explicit permission and above receipts, use the publisher's local System One interface with the frozen B07-J generated text fixture and existing parser/evaluator. No network or external patient records. One-case smoke then full matched 54-case evaluation, record unavailability rather than substitute a chat model. No native model run or clinical qualification yet.

Publisher sources: https://huggingface.co/LiquidAI/d1-2B/tree/8d1a2371d74692795ed438fef5c425f2978c80f0 and exact LICENSE, README, config and source files at that revision. Prior workflow artifact 15933336565, SHA256 8735b2ab1c3c43bea34253995ea4d6c01409d50afff61013a37e6d348f81af61.

## Actual snapshot acquisition addendum (2026-12-06)


### B07-J actual full Liquid snapshot integrity (not admitted)

[Decision contract v0.5.0](../../contracts/b07-decision.v0.5.0.json), [actual integrity receipt](../../results/benchmarks/b07-d1-full-snapshot-actual-v0.1.0.json). Explicit one-time execution draft [#110](https://github.com/edithatogo/Iatonoesis/pull/110), closed unmerged; run [47593261069](https://github.com/edithatogo/Iatonoesis/actions/runs/47593261069) passed with 36 members / 3,854,728,008 bytes; actual safetensors and tokenizer payloads match pinned SHA-256. Independently verified aggregate ZIP and JSON digest; no retained snapshot or model code import. Receiving main manual-only workflow unchanged. Native runtime packages absent on runner; fresh snapshot, package lock, security/isolation, applicable licence/use and resource qualification still required. No native inference, clinical fit or canonical acceptance.
