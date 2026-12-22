# Silent post-training failures: when the adapter, quant or template breaks with no error

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Learn these first, in this order:** [How models are trained](./how-models-are-trained.md), [Fine-tuning and LoRA](./fine-tuning-and-lora.md), [Tokens, IDs and decoding](./tokens-ids-and-decoding.md), [Chat templates and prompt parity](../inference/chat-templates-and-prompt-parity.md), [GPU memory and precision](../inference/gpu-memory-and-precision.md), [Quantisation methods](../inference/quantisation-methods.md), [Serving fine-tuned and quantised models](../inference/serving-fine-tuned-and-quantised-models.md). The full order is in the [prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note).

## Why it matters to me

If a client asks me to fine-tune or self-host a model, these are the failures that would pass every health check and still ship a broken model. The checklist below gives me concrete gates to put in a pipeline: confirm the LoRA actually changed the output, run code that the model writes, and compare the training prompt byte for byte with what the gateway sends. The same idea applies to my RAG and ServiceNow work: a score that matches the baseline is a plumbing signal, not a quality result. It pairs with my [LoRA fine-tuning pitfalls](./lora-fine-tuning-pitfalls.md) note for interview answers on fine-tuning.

**Source:** [Our LoRA was all zeros and nothing complained](https://praex.ai/blog/our-lora-was-all-zeros), Davor Jerković (Praex), 19 December 2026. Picked for the daily AI engineering reading list, 20 December 2026.

**Read first:** [LoRA fine-tuning pitfalls](./lora-fine-tuning-pitfalls.md), [Self-hosting open models](../inference/self-hosting-open-models.md), [Evals](../evals/evals.md)

The author served fine-tuned Qwen and GLM models on vLLM from July to December 2026 and hit four failures that raised no errors, or raised one that pointed in the wrong direction. Each was a plumbing bug, not a training bug, and each was caught only by a check that looked at real outputs.

## The four failures

| # | What broke | Why nothing complained | How it was caught | Fix |
| --- | --- | --- | --- | --- |
| 1 | LoRA adapter applied 0 of 80 tensors | PEFT saved keys as `model.layers.N`; vLLM loaded the model as a vision-language composite and expected `model.language_model.layers.N`. It still logged "Loaded new LoRA adapter" | Eval score was exactly 33.3% twice, and a temperature 0 base vs LoRA diff gave the base answer | Rekey all 80 tensors, assert 100% match, diff base vs LoRA after every deploy |
| 2 | AWQ 4-bit broke brackets in generated code (Qwen3-32B dense) | Prose and refusal checks stayed at 100% | HumanEval fell from 87.80% (NF4) to 57.93%; 59 failures were `SyntaxError` from an extra `)` or `]` | Switched to a model that quantised cleanly: 92.68%, no bracket errors |
| 3 | W4A16 quant config matched zero modules | `llm-compressor` wrote a `language_model.` prefix that vLLM strips; the log tail showed only a generic wrapper message | Reading the full worker log, not the last 25 lines | Strip the prefix in the config (no re-quantising); all 192 modules matched |
| 4 | Every training completion left `<think>` unclosed (GLM-5.3) | The bake script omitted the chat template; the gate used a third template and passed | A prompt-parity audit (3.8 s on CPU) failed all three live models | Fail-closed gates: prompt parity, token-ID completion audit, file allowlist |

On failure 2, the author ruled out the adapter (the AWQ base without LoRA also scored 59.15%), the calibration data, `lm_head` quantisation and serving drift. Whether a smaller quant group size fixes the dense model was not tested.

## The checklist

1. **Prove the adapter is live.** Assert every LoRA key matches the served model's names, then fail the deploy if base and LoRA give identical answers at temperature 0.
2. **Gate every 4-bit quant on code that runs.** Run HumanEval or MBPP and log `SyntaxError` counts next to the pass rate.
3. **Check quant config targets against the names the server uses** after its own renaming, and grep the full log for `ValueError`, `RuntimeError` or `KeyError` before reading the tail.
4. **Prove prompt parity.** Compare, byte for byte and token for token, what the gateway really sends with what the trainer formatted. Make trainers refuse any input file not on an allowlist.

## Limits

Specific to the versions used (vLLM 0.26 to 0.28); newer releases may warn on some of these paths. All benchmarks are self-run. The checks catch plumbing bugs, not bad data or weak verifiers.

## What this means for an FDE

1. **A score that matches the base model means the pipeline is broken**, not that training needs another round.
2. **Test the capability the client cares about directly.** Prose evals could not see broken brackets; only running the code could.
3. **Make gates fail closed and cheap.** The parity check ran in seconds on a CPU and caught a bug across three production models.
4. **Read the whole log.** Wrapper messages hide the root cause.

**Interview line:** "After fine-tuning or quantising, I prove the change is live and harmless with direct checks: a base vs adapter diff at temperature 0, executed code tests for any 4-bit model, and a byte-level comparison of training and serving prompts. A health check that says 'adapter loaded' is not evidence."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| How can a LoRA load and do nothing? | Its tensor names don't match the served model's, so zero layers are patched, and the server still reports success |
| Why did AWQ pass prose checks but fail code? | It corrupted closing brackets; only running the code exposed it |
| What is prompt parity? | Training prompts and serving prompts must be identical, bytes and tokens |
| Why is a score equal to base suspicious? | It usually means the trained part is not being applied |

## Sources and changes

- **From the article:** the four failures, figures and checklist.
- **Added by me:** the FDE section, the interview line and the link to my LoRA pitfalls note.

---

[Foundations](./README.md) · [Home](../../README.md)
