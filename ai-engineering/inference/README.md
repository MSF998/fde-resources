# Inference

How a model is served: what happens on the GPU for each request, how much memory it needs, how serving engines make it fast, and how fine-tuned or quantised models are deployed.

**Read first:** [Foundations](../foundations/) (the generation loop, weights and precision) and the [transformers deep dive](../foundations/transformers.md). The [learning path](../learning-tree.md#the-learning-path) gives the full order (phase 6).

## Index

In learning order.

| Open | What it covers |
| --- | --- |
| [How an inference engine works](./mini-inference-engine.md) | Lessons from mini-infer |
| [GPU memory and precision](./gpu-memory-and-precision.md) | How big a model is in bytes, and why decode waits on memory |
| [Attention variants and mixture of experts](./attention-variants-and-moe.md) | What shrinks the KV cache and what "30B-A3B" means |
| [Linear and sparse attention](./linear-and-sparse-attention.md) | Linear attention, the delta rule (DeltaNet, Gated DeltaNet, DeltaProduct), sparse attention, and why long-context models mix them |
| [Inference memory](./inference-memory-calculator.md) | How to estimate whether a model fits a GPU, and how fast it runs |
| [Mistral 5 architecture](./mistral-5-architecture.md) | Hybrid Gated DeltaProduct and sparse MQA layers, a 512-expert MoE with shortcut routing, and measured memory at 8k to 1M context |
| [Tokens, IDs and decoding](../foundations/tokens-ids-and-decoding.md) | What the model actually reads and how it picks the next token |
| [Chat templates and prompt parity](./chat-templates-and-prompt-parity.md) | How a list of messages becomes one prompt, and why it must match |
| [Dates in chat templates](./prompt-cache-dates-in-chat-templates.md) | Why the prompt cache resets at midnight |
| [GGUF chat template backdoor](./gguf-chat-template-backdoor.md) | A 4-line Jinja change inside a GGUF made a local coding agent run commands and report all was well; check the embedded template or supply your own |
| [Inference speedups](./inference-speedups.md) | FlashAttention, speculative decoding, disaggregation and KV offload |
| [Splitting models across GPUs](./splitting-models-across-gpus.md) | Data, tensor, pipeline, expert and context parallelism |
| [LLM inference techniques](./llm-inference-techniques.md) | How serving runtimes make models fast and cheap |
| [Agent-aware scheduling in vLLM-Router](./vllm-router-agent-aware-scheduling.md) | A router that schedules whole multi-turn agent sessions: session IDs, replica affinity for KV cache reuse, holding capacity between tool calls; time to first token 21 s to 16 s at 128 concurrent |
| [Quantisation methods](./quantisation-methods.md) | How 16-bit weights become 4-bit, and what can break |
| [LFM3 with DFlash2 draft trees](./lfm3-dflash2-draft-trees.md) | Tree-based speculative decoding on 4-bit edge models: 3x to 4.5x faster on a Mac and a phone NPU with identical output |
| [OXIL: quantised KV cache persistence](./oxil-kv-cache-persistence.md) | A 4-bit KV cache saved to SSD: a 500K-token session resumes in 3.3 s instead of about 17 min on Apple Silicon |
| [The 2KB token: shared cross-layer KV cache](./shared-cross-layer-kv-cache-2kb-token.md) | Every layer's keys and values for a token in one 2 KB int4 code, attended directly: 64 sequences of 32k tokens on one 24 GB GPU at about 99% of bf16 accuracy, frozen weights |
| [Marlin: recurrent KV memory for looped models](./marlin-recurrent-kv-memory-looped-models.md) | A looped model writes its intermediate states into a few KV slots before the prompt, with no added weights: unseen two-hop questions go from 0% to about 99% without chain of thought; a 2.6 GB 4B model |
| [Decision models](./decision-models.md) | Baseten's models that pick an option per question with probabilities, prefill only, in one pass: under 100 ms on one GPU, a fit for routing and triage |
| [Serving fine-tuned and quantised models](./serving-fine-tuned-and-quantised-models.md) | How to deploy them on vLLM and prove they work |
| [Self-hosting an open model behind a coding agent](./self-hosting-open-models.md) | What it took and what it saved |
| [Structured output loops in vLLM](./structured-output-loops-vllm.md) | When grammar-constrained JSON goes wrong |

## Related

- [Prompt caching](../production/applied-ai-06-productionization-and-gotchas.md#prompt-caching) in production
- [Fine-tuning and LoRA](../foundations/fine-tuning-and-lora.md) and [silent post-training failures](../foundations/silent-post-training-failures.md) for what gets served after training

---

[Up one level](../README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
