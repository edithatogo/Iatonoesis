# T20 — Local Foundation Models and Healthcare Decision Gates

Owner [#113](https://github.com/edithatogo/Iatonoesis/issues/113). [Programme](../../../contracts/programme.v1.json), [plan](plan.md), [receiving proposal](downstream.md), [candidates](../../../contracts/lfm-health-candidates.v0.1.0.json).

## Scope and evidence discipline

Research-only, local-first decision gates: hallucination/entailment, exact PHI spans, image acquisition quality, and triage research. Generative LFM3 is a separate local summarisation/structured-extraction arm, with source-linked verification. Never make clinical recommendations, decide an incident finding, suppress a report, clear patient data for export, or override an authoritative rule. No clinical records or restricted source text in this public repository.

Reuse [B07 d1 source review](../../../research/runtime/b07-d1-2b-code-review-v0.1.0.md), snapshot verifier, prior source manifests and the T04/T10/T11/T14 owners. Open PR #112 owns its own source/data paths; no change here. Candidate source rights and exact revision precede loading; custom code/dependencies reviewed and run in a no-network, no-secrets isolated interpreter with immutable verified snapshot. Do not substitute a chat completion for System One. The LFM licence has conditional commercial/nonprofit rights; legal entity and derivative/distribution rights remain open.

## Model fit and staged study

Primary d1-2B (pinned B07 revision) for choice and supported exact spans; d1-omni-600M for lightweight choice comparator, d1-3B and d1-Omni-2B as challengers. Capability probe per checkpoint and modality; do not assume 600M supports spans or that Ollama/llama.cpp supports native slot/pointer heads. LFM3-1.7B and LFM3-Omni-2B generative arms: source anchoring, omission, faithfulness, structured schema, memory and latency. 256K text context is a publisher limit, not an achievable training budget. Zero generation and publisher calibration do not prove security or local clinical calibration.

Tier 1: MedHal and MedHallu candidate text benchmarks, then EyeQ (three classes, annotation/underlying EyePACS rights distinct) and Open UWF IQA (native binary outcomes, five dimensions; independent validation only). MedHallu answer pair stays in one group; MedHal group by source+inner_id, audit overlap across related corpora; ophthalmic data group by patient, not image; freeze source/temporal partitions and record group hashes. Synthetic text is not independently adjudicated clinical gold. Do not harmonise UWF into an invented usable class. Tier 2: access-gated schema placeholders only.

Benchmark deterministic rules (including regex PHI baseline and image blur/exposure heuristics), conventional task-specific classifiers, untuned d1, adapted d1, and LFM3 where relevant. Pre-register comparisons and failure criteria; separate raw and calibrated predictions. Fit calibration (temperature/isotonic where supported) and choose thresholds on separate calibration set; lock test. Report accuracy, per-class sensitivity/specificity, macro-F1, severe false accepts, Brier, NLL, top-label/classwise ECE with bins/support and intervals, selective risk/coverage, subgroup and transport results. For spans: exact and overlap F1, leakage per document/entity, Unicode offsets and repeated mentions. For acuity: under-triage, weighted agreement and ordinal error. Report P50/P95, cold start, peak RAM/VRAM, power and quantisation effects per hardware/configuration. Never use threshold as privacy authorisation.

The included conversion/metric scaffold operates on synthetic fixtures only. It implements the portable state/questions/targets interchange, not a verified vendor trainer format. Native trainer loss, decision-head compatibility, local acquisition, full confidence intervals and scientific runs are future qualification. Training profiles are memory-conservative starting hypotheses, not tested executable recipes. No paid compute, GPU public runner, external calls, native execution or automatic release.

## Training and packaging

Use an isolated local environment separate from the repository Python toolchain. Pin the actual model/processor/trainer/runtime and platform lock after qualification. For d1 use the publisher-supported typed-decision objective or independently verify correct slot/pointer/classification loss and frozen/updated modules; generic TRL causal-LM SFT is not a substitute. For LFM3 use PEFT/TRL LoRA where supported. Record gradient reach, finite loss, reproducibility, GPU peak and export parity. Start with short sequence and batch 1, increase only after memory receipt. No download or native training on public CI; existing CI runs deterministic tests and canonical programme validation. Later CPU smoke may use a small, rights-cleared local fixture/runtime, explicitly opt-in and bounded; absent backend is unavailable, not pass. Manifest packaging first; no adapter or GGUF files committed without rights and qualification.

## Sequencing amendment (6 December 2026)

See [optimised dispatch](plan.md). First qualify one text-only zero-shot candidate on a rights-cleared dataset with deterministic and conventional baselines; split the engineering work from formal source/model/clinical acceptance. Decide whether adaptation is warranted before accessing final holdout. If adequate without training, package the qualified base-only tuple; do not claim trained results. T20.005 remains required for any adapted artifact. Additional modalities, checkpoints, second device and Tier 2 are separately gated and cannot delay that first bounded study. Reuse B07 #112 snapshot integrity evidence after receiving, never assume its nonretained bytes or native execution. Deterministic verified results and hard holds never invoke models. No automatic external fallback.

## Dependency reconciliation

[Gate amendment](../../decisions/20261206-t20-engineering-and-scientific-gates.md): single-case synthetic native feasibility T20.011 is distinct from the full T20.010 benchmark. All native admission and independent scientific prerequisites remain held until evidenced. No new execution authority.
