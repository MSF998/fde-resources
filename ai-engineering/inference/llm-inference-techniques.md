# LLM inference techniques: how serving runtimes make models fast and cheap

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Learn these first:** [Inference speedups](./inference-speedups.md), [Splitting models across GPUs](./splitting-models-across-gpus.md). The full order is in the [prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note).

**Overlap:** sections 1 to 3 (prefill and decode, the KV cache, batching and paging) repeat [how an inference engine works](./mini-inference-engine.md). If you have read that note, skim them and start at section 4.

**Source:** [Inference Infrastructure](https://iop.systems/blog/llm-inference/), IOP Systems, 2026 (a multi-part series; this note draws on the chapters on the KV cache, model sharding, batching, I/O-aware kernels, speculative decoding, prefill-decode disaggregation, KV cache offload and input sharding). Found via The Daily Diff (tdd.cat), 2026-12-13.

**Read first:** [Foundations: the generation loop](../foundations/notes.md#the-generation-loop), [Transformers: context window and output limits](../foundations/transformers.md#7-context-window-and-output-limits), [Prompt caching](../production/applied-ai-06-productionization-and-gotchas.md#prompt-caching).

When you call a model API, a serving runtime (vLLM, SGLang, TensorRT and others) decides how your request shares GPUs with thousands of others. IOP Systems' series is a systems view of that runtime. The common thread: generating text is limited less by arithmetic than by moving weights and cached state through GPU memory, and almost every technique below is a way to do more useful work per byte moved, or to keep prefill and decode from getting in each other's way.

## 1. Two phases: prefill and decode

| Phase | What happens | Bottleneck |
| --- | --- | --- |
| Prefill | The whole prompt is processed in parallel to build the model's internal state | Mostly compute-bound. Can saturate a GPU on its own |
| Decode | One new token per step, each depending on the last | Reads the whole prior state from memory for little compute. Memory-bound |

Both phases run the same operations. They differ in how many tokens go through at once. The CPU mainly acts as a controller: it allocates GPU memory, copies weights into HBM (the GPU's large, slower memory), picks kernels and waits for them.

## 2. The KV cache

Each attention head in each layer builds Q, K and V matrices with one row per token. With causal masking, earlier tokens never change when a new one is added, so the only new work per step is the new token's Q against all K, then V. The KV cache keeps past K and V and appends new rows, turning per-step attention cost from quadratic to linear in sequence length. It trades memory for compute: the cache grows with sequence length, layers and heads, per request.

- **Shrinking it:** multi-query and grouped-query attention (MQA, GQA) and multi-head latent attention (MLA) store less per token.
- **Capping it:** caches are usually capped and old tokens evicted. Plain sliding windows degrade once the first tokens go, because of **attention sinks**: softmax must sum to 1, so models park attention on early tokens. Keep the first few tokens, or balance recency with attention scores.

## 3. Batching, scheduling and paging

| Approach | Idea | Cost |
| --- | --- | --- |
| Static batching | Run a batch to completion | Every request waits for the longest one, and new arrivals wait for the batch (head-of-line blocking) |
| Continuous batching (Orca) | Rebuild the batch every token step: drop finished requests, add new ones | CPU-GPU switching per step, which a cited source puts at up to 50 percent overhead for smaller models. Orca also reserved memory for each request's maximum length, which wastes memory |
| PagedAttention (vLLM) | Split the KV cache into fixed-size blocks mapped through a page table, like OS virtual memory | Custom kernels and page-table bookkeeping. With no up-front reservation, memory can run out, so a request is evicted (swapped to CPU memory or recomputed later) |

Paging also lets requests **share blocks**, for example several answers from one prompt or a long shared prefix, with reference counts keeping shared blocks alive. Later work (Pensieve) let prefill and decode share one batch through paged memory, and mixed batches are now broadly supported. Continuous batching is now the main execution model across major runtimes.

## 4. I/O-aware kernels

GPUs compute in small, fast on-chip SRAM but store weights and the KV cache in HBM. Naive attention writes the full score matrix to HBM and reads it back, which hurts at long sequence lengths.

- **FlashAttention** fuses attention into one kernel over tiles of Q, K and V. The score matrix never reaches HBM. **Online softmax** (a running max and sum, with rescaling) makes this possible. It re-reads K and V per Q block, a deliberate trade for far less memory traffic. It started as a training optimisation and now matters for long-prompt prefill.
- **FlashInfer** is a set of inference kernels that implement this over paged KV caches (PagedAttention, RadixAttention) and support GQA.
- **Blockwise Parallel Transformers** run the feed-forward step block by block too, since it is per token. The series says this cuts per-layer activation memory by up to 4x.

## 5. Speculative decoding

Decode is limited by loading weights. So draft several tokens cheaply, then have the full model verify them in one parallel pass, and keep the ones that match. The weight-loading cost is shared by every accepted token.

| Method | How it drafts |
| --- | --- |
| Draft model | A smaller model proposes tokens. Both models sit in HBM. Lookahead is tuned, commonly 3 to 12 tokens |
| EAGLE | A light decoder that reads the target model's hidden states, raising acceptance |
| Medusa | Extra heads on a frozen model, each predicting a different future position, combined into a candidate tree |
| Multi-token prediction | Built in at training time (it cannot be added by fine-tuning). DeepSeek-V3 uses heavier sequential heads |
| Diffusion drafters (DFlash, DDTree) | Generate a block of tokens per pass, conditioned on target hidden states |
| DSpark (with DeepSeek-V4) | Parallel drafter plus a light Markov stage, a confidence filter and a load-aware scheduler for high concurrency |

Trade-off: compute is spent on drafts that are often thrown away. Gains are largest when memory-bound (large models, small batches) and shrink as batches grow and the work becomes compute-bound.

## 6. Prefill and decode interfere

Mixing prefill into decode batches raises throughput but stalls decode (worse latency). Decode-first scheduling does the reverse.

```mermaid
flowchart LR
    R[Request] --> PF[Prefill GPUs: compute-heavy]
    PF -->|KV cache transfer| DC[Decode GPUs: memory-heavy]
    DC --> T[Tokens streamed back]
```

- **Chunked prefill (Sarathi):** split the prompt into chunks and run them alongside decodes. Chunks too small become memory-bound and waste the GPU.
- **Disaggregation (DistServe):** run prefill and decode on separate devices and move the KV cache across. No interference, simpler scheduling, and each stage scales on its own. The cost is replicated weights. The series reports a latency impact of about 0.1 percent with p95 transfer under 30 ms on low-latency links. It does little for decode utilisation.
- **Splitwise** matches hardware to phase: decode needs memory more than compute, so it can use cheaper GPUs.
- Transfer can be pulled just in time (DistServe) or streamed layer by layer during compute (Splitwise, DejaVu). Disaggregation is in vLLM, SGLang, NVIDIA Dynamo and Ray Serve.

## 7. Keeping the KV cache across requests

- **Prefix caching (SGLang's RadixAttention):** a radix tree of cached prefixes. A new request starts prefill from the longest exact token match. Any edit or reordering is a miss. Eviction is LRU. Cached prefixes take HBM away from decoding, so concurrency drops.
- **Offload (LMCache):** move KV cache to host memory, storage or remote hosts, batching small pieces into large transfers and fetching layer by layer to overlap with compute. The series says offload works best without truncation.
- **CacheBlend:** reuse cached chunks even when documents arrive in a different order, and recompute about 15 percent of tokens (those with high cross-chunk attention) to protect quality.

## 8. Splitting very long inputs

Tensor and pipeline parallelism split the model, but each GPU still sees the full sequence. **Context parallelism** splits the sequence:

- **Ring Attention** passes K and V blocks around a ring of devices, overlapping transfer with compute. Causal masking unbalances the work (up to half the compute wasted), fixed by Striped Attention or work stealing (DistFlashAttn).
- **DeepSpeed-Ulysses** uses all-to-all to give each device full-sequence data for some heads. Less traffic, but capped by the number of KV heads.
- **USP** combines the two: all-to-all on fast links inside a group, ring across groups.
- **Ring Pass-Q** for decode moves the one new query around instead of the whole KV cache, which the series says is almost always better for long inputs on large models.

## 9. Sharding the model

| Strategy | Split | Traffic | Best fit |
| --- | --- | --- | --- |
| Pipeline | Whole layers per GPU | Point to point, low | Across nodes. Higher latency, needs batching to avoid idle stages (bubbles) |
| Tensor | Each layer's weights across GPUs, combined with AllReduce | High | Inside a node on fast links (about 1 TB/s NVLink or Infinity Fabric). Lower latency. Required when one layer does not fit one GPU |
| Expert | Mixture-of-experts experts spread across GPUs, tokens routed to them | Cluster-wide | MoE models. A slow expert stalls the pass |

These combine, for example tensor parallelism for attention and expert parallelism for feed-forward layers.

## What this means for an FDE

1. **Separate the two latency numbers in client SLOs:** time to first token is driven by prefill (prompt length), and streaming speed by decode. Long RAG prompts hurt the first; long answers hurt the second.
2. **Design prompts for cache hits.** Put stable content (system prompt, tool definitions, shared documents) first and in a fixed order, since prefix caches need exact token matches.
3. **When self-hosting, start with a runtime that has continuous batching and paged KV caches** (vLLM or SGLang), rather than a hand-rolled server.
4. **Expect throughput and latency to trade off.** Bigger batches and mixed prefill raise throughput and slow individual users. Pick the point per use case (chat versus batch jobs).
5. **Speculative decoding helps most at low concurrency.** Test it on the client's real load before promising speed-ups.
6. **Know the vocabulary** (KV cache, continuous batching, PagedAttention, speculative decoding, disaggregation) to talk credibly with infrastructure teams.

**Interview line:** "Decode is memory-bound, so serving tricks are about moving fewer bytes per useful token: a KV cache to avoid recomputation, paged memory and continuous batching to pack the GPU, FlashAttention to keep scores on-chip, speculative decoding to verify several tokens per weight load, and disaggregation so prefill does not stall decode."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Why is decode memory-bound? | Each step reads all weights and the KV cache to produce one token, with little arithmetic |
| What does the KV cache trade? | Memory for compute: per-step attention becomes linear instead of quadratic |
| What did PagedAttention fix? | Memory waste from reserving each request's maximum length. Blocks are allocated as needed and can be shared |
| When does speculative decoding help most? | Large models at small batch sizes, where decode is memory-bound |
| Why disaggregate prefill and decode? | They have different bottlenecks and interfere when batched together |
| Why do sliding-window caches degrade? | Models put attention on the first tokens (attention sinks), so evicting them shifts the output |

## Sources and changes

- **From the article series:** everything above unless marked. The series gives few benchmark numbers; the figures here (up to 50 percent overhead, up to 4x, 3 to 12 tokens, about 0.1 percent and under 30 ms, about 15 percent, about 1 TB/s) are the ones it states.
- **Added by me:** the diagram, the ordering into sections, the "What this means for an FDE" section (including the time-to-first-token framing, which the series does not use), the interview line and the Q&A.
- Not covered: the appendix chapters on training, GPU hardware, runtimes and recent research.

---

[AI engineering](../README.md) · [Home](../../README.md)
