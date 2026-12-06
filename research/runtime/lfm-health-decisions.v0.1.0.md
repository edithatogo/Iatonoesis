# T20 candidate qualification and local execution notes

As of 2026-12-06, the only pinned d1 source candidate here is the existing B07 d1-2B revision; other revisions intentionally null pending T20.001. Publisher sources:
- https://huggingface.co/blog/LiquidAI/open-d1
- https://huggingface.co/blog/LiquidAI/lfm3
- https://huggingface.co/LiquidAI/d1-2B
- https://huggingface.co/LiquidAI/d1-Omni-2B
- https://huggingface.co/LiquidAI/d1-omni-600M

Local profile contract is a hypothesis. Neither a native d1 trainer nor specific d1 GGUF / llama.cpp or Ollama capability is qualified. No dependency lock, weights, training, inference, clinical calibration or release is claimed. Keep experiments outside the public checkout, do not publish private inputs or derivative artefacts without rights.

The pure Python module takes explicit synthetic fixture rows and returns state/questions/target records; write JSONL locally only with a governed caller and independent reference partitions. This is not the publisher's verified training format. The included metrics consume supplied predictions, never infer calibration status. Separate model/quantisation/rubric/calibrator/platform tuples and test risk-coverage on untouched groups. A CPU smoke with synthetic prediction fixtures proves plumbing only. Existing CI performs deterministic regression and programme validation; no GPU or remote model execution.
