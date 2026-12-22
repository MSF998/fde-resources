# Serving fine-tuned and quantised models: how to deploy them on vLLM and prove they work

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Needed for:** [PR #58](../foundations/silent-post-training-failures.md) (Silent post-training failures)
**Read first:** [Fine-tuning and LoRA](../foundations/fine-tuning-and-lora.md), [Chat templates and prompt parity](./chat-templates-and-prompt-parity.md), [Quantisation methods](./quantisation-methods.md), [How models are trained](../foundations/how-models-are-trained.md), [Self-hosting open models](./self-hosting-open-models.md)

*Question this note answers: once I have an adapter and a quantised checkpoint, how do I serve them, and what checks catch the failures that raise no error?*

## vLLM recap

vLLM loads a model once onto the GPU and exposes an OpenAI-compatible API (`/v1/chat/completions`). It batches many requests together, keeps a KV cache per request and reuses shared prefixes (see [How an inference engine works](./mini-inference-engine.md)). On each request it applies the model's chat template, so the template is part of what you deploy.

## Serving LoRA adapters

```bash
vllm serve Qwen/Qwen3-8B --enable-lora --max-lora-rank 32 \
  --lora-modules '{"name": "ticket-triage", "path": "/adapters/triage-v2", "base_model_name": "Qwen/Qwen3-8B"}'
```

- A client picks the adapter by name: `"model": "ticket-triage"`. Sending `"model": "Qwen/Qwen3-8B"` gets the plain base. This is what makes the base vs adapter diff cheap: same server, two model names.
- **Multi-LoRA:** one base in memory, many small adapters, requests for different adapters batched together. `--max-loras` caps how many are active at once; `--max-lora-rank` must be at least the largest adapter rank.
- Runtime loading (`/v1/load_lora_adapter`) needs `VLLM_ALLOW_RUNTIME_LORA_UPDATING=True`, which vLLM's docs call a security risk outside trusted environments.

**The silent no-op.** vLLM attaches adapter tensors by name (note 12). In [PR #58](../foundations/silent-post-training-failures.md) the trainer saved `base_model.model.model.layers.3.self_attn.q_proj.lora_A.weight`, but vLLM built the model as a vision-language composite and expected `...model.language_model.layers.3...`. Zero of 80 tensors matched, the log still said "Loaded new LoRA adapter", and every answer was the base model's. The fix was to rekey the tensors and assert a 100% match. vLLM also skips some modules on purpose (embeddings and `lm_head` by default) with only a warning.

## Quantised checkpoints and their configs

A quantised checkpoint's `config.json` carries a `quantization_config` block: the method, bits, group size, and which modules are quantised. An `llm-compressor` W4A16 recipe looks like `GPTQModifier(targets="Linear", scheme="W4A16", ignore=["lm_head"])`; the saved config then lists module names to quantise or ignore.

Those names go through the same renaming as adapters. In [PR #58](../foundations/silent-post-training-failures.md) the config used a `language_model.` prefix that vLLM strips when it builds the model, so the scheme matched zero modules. The fix was editing the prefix in the config; no re-quantising was needed. All 192 modules then matched.

## Read the full log

The useful error is often hundreds of lines above the end. The last 25 lines in [PR #58](../foundations/silent-post-training-failures.md) showed only a generic wrapper message. Search the whole file first:

```bash
grep -nE "ValueError|RuntimeError|KeyError|WARNING.*(lora|LoRA|quant|skip)" vllm-worker.log | head -50
```

## Code benchmarks: why prose evals miss broken code

- **HumanEval** (OpenAI, 2021): 164 Python functions, each from a signature and docstring, checked by running unit tests.
- **MBPP** (Google, 2021): about 1,000 short crowd-sourced Python problems, also checked by execution.
- **pass@1:** the share of problems solved by one sample. At temperature 0 it is simply the share that passes.

A judge or rubric reading the answer as text can miss one extra `)`; the Python parser cannot. In [PR #58](../foundations/silent-post-training-failures.md) prose checks stayed at 100% while HumanEval fell to 57.93%. Log `SyntaxError` counts beside the pass rate so a parse failure is not mistaken for a logic failure.

## Worked example: a deploy checklist for an adapter on a 4-bit base

1. **Keys match.** For each adapter key, strip `base_model.model.` and `.lora_A.weight` / `.lora_B.weight`, then check the module exists in the model as the server builds it (for a vision-language model that includes the `language_model.` segment). The base checkpoint's `model.safetensors.index.json` is a first approximation, but the server may rename, so step 4 is the final proof. A q/v adapter has 2 modules x 2 tensors per layer, so 128 tensors on 32 layers; fail on anything less than all of them.
2. **Quant targets match.** Count quantised modules reported at load; compare to the expected number (192 in [PR #58](../foundations/silent-post-training-failures.md)). Grep the full log as above.
3. **Prompt parity.** Render 50 real gateway requests through the serving template and the training formatter; require identical bytes and token IDs (note 24).
4. **Adapter is live.** Send 20 task prompts at temperature 0 to `Qwen/Qwen3-8B` and to `ticket-triage`. If 20 of 20 answers are identical, fail the deploy.
5. **Code still runs.** Run HumanEval on the deployed endpoint. Suppose the BF16 baseline is 85% and the 4-bit build scores 84% with 2 `SyntaxError`s: pass. At 60% with 50 `SyntaxError`s: fail, whatever the prose evals say.
6. **Task evals.** Run the client's own eval set against the BF16 base, the 4-bit base, and the 4-bit base plus adapter, so you can see which change caused any drop.

Each step is cheap (seconds to minutes) and fails closed: the deploy stops unless the check passes.

**Interview line:** "After deploying a fine-tune or a quant, I treat 'loaded' as unproven. I assert every adapter and quant name matched, diff base against adapter at temperature 0, check prompt parity, and run code that the model writes, because each of those failures has shipped silently before."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| How does a client choose an adapter in vLLM? | By setting `model` to the adapter's registered name |
| What is multi-LoRA serving? | One base model in memory serving many adapters, batched together |
| How can a quant config apply to nothing? | Its module names carry a prefix the server strips, so no module matches |
| Why read the whole log? | The real error is often far above a generic final message |
| Why run code instead of judging it? | One stray bracket fails execution but looks fine to a text check |
| What proves an adapter is live? | Different outputs from base and adapter at temperature 0 on task prompts |

## Sources

- [LoRA adapters](https://docs.vllm.ai/en/stable/features/lora/) and [INT4 W4A16 with LLM Compressor](https://docs.vllm.ai/en/stable/features/quantization/llm_compressor/int4/), vLLM documentation
- [Evaluating Large Language Models Trained on Code](https://arxiv.org/abs/2107.03374), Chen et al., OpenAI, 2021 (HumanEval)
- [Program Synthesis with Large Language Models](https://arxiv.org/abs/2108.07732), Austin et al., Google, 2021 (MBPP)
- [Our LoRA was all zeros and nothing complained](https://praex.ai/blog/our-lora-was-all-zeros), Davor Jerković, Praex, December 2026

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
