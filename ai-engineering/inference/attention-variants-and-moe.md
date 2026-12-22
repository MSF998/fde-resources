# Attention variants and mixture of experts: what shrinks the KV cache and what "30B-A3B" means

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Needed for:** [PR #48](./llm-inference-techniques.md) (LLM inference techniques), [PR #49](./inference-memory-calculator.md) (inference memory calculator), [PR #57](./prompt-cache-dates-in-chat-templates.md) (dates in chat templates)

**Read first:** [GPU memory and precision](./gpu-memory-and-precision.md), [Transformers: inside one block](../foundations/transformers.md#4-inside-one-block), [How an inference engine works](./mini-inference-engine.md#three-ideas-everything-else-builds-on)

*Question this note answers: how big is the KV cache, how do MQA, GQA, MLA and sliding windows make it smaller, and why does a mixture-of-experts model need memory for all its experts but run like a small model?*

You know each token makes a query, key and value, that multi-head attention repeats this in parallel, and that the KV cache stores past keys and values so decode does not recompute them. This note counts the bytes and shows the design choices that cut them.

## 1. Shapes you need

- **Layers (L):** how many transformer blocks are stacked. Each has its own attention and its own cache.
- **Query heads (H):** parallel attention heads per layer.
- **Head dimension (d):** numbers per head per token, often 128. Hidden size is usually H × d.
- **KV heads (H_kv):** how many distinct key/value sets are stored. In classic **multi-head attention (MHA)**, H_kv = H.

**KV cache bytes per token = 2 × H_kv × d × L × bytes per value** (2 for keys and values). Multiply by tokens and by batch for the total, as in [PR #49](./inference-memory-calculator.md).

## 2. Sharing or compressing keys and values

| Variant | What is stored per token per layer | Effect |
| --- | --- | --- |
| **MHA** | One K and one V per query head | Largest cache; the baseline |
| **MQA** (multi-query attention) | One K and V shared by all query heads | Cache shrinks by H; quality can drop |
| **GQA** (grouped-query attention) | One K and V per group of query heads | Middle ground; the GQA paper reports quality close to MHA at speed close to MQA. Used by most open models |
| **MLA** (multi-head latent attention) | One small compressed **latent** vector; per-head K and V are rebuilt from it with learned matrices | DeepSeek-V2 reports a 93.3 percent smaller cache than its earlier 67B model |

In DeepSeek-V2 the latent is 512 numbers plus a 64-number part that carries position, 576 per token per layer, against 2 × 128 heads × 128 = 32,768 for MHA with the same heads. One catch shows up in [Self-hosting open models](./self-hosting-open-models.md): tensor parallelism splits heads across GPUs, but an MLA latent belongs to all heads, so each GPU ends up holding a full copy unless the engine shards the cache by sequence instead.

## 3. Sliding windows and attention sinks

**Sliding-window attention** lets a layer look only at the last W tokens (Mistral 7B uses W = 4,096). Its cache stops growing at W tokens. Many recent models mix window layers with full ("global") layers, like GPT-OSS in [PR #49](./inference-memory-calculator.md), so the global layers still see the whole context.

Plain windows break once the first tokens are evicted. The StreamingLLM paper found models park a lot of attention on the first few tokens, called **attention sinks**, because softmax must give out a total of 1 somewhere. Keeping the first few tokens (the paper uses four) plus the window restores stable output.

**Link to [PR #57](./prompt-cache-dates-in-chat-templates.md):** a window layer throws away old keys and values, so after a change mid-prompt the engine cannot rewind those layers to the point of the change and must re-read the prompt. llama.cpp's `--swa-full` keeps the full cache for window layers to allow reuse, which is why memory rose from 20.2 to 31.9 GiB in that PR.

## 4. Mixture of experts (MoE)

In an MoE layer the single feed-forward network is replaced by E smaller **experts** plus a **router**: a small learned layer that scores the experts for each token and sends the token to the top k. Attention layers stay shared.

- **Total parameters:** everything stored, all experts included.
- **Active parameters:** what one token actually passes through (shared layers plus k experts). "Qwen3 30B-A3B" means about 30B total, about 3B active.
- **Memory follows total:** any token may pick any expert, so all experts must sit in GPU memory (or be fetched at a cost).
- **Speed follows active, partly:** at batch 1 a token reads only its experts' weights. In a large batch different tokens pick different experts, so more expert weights are read per step and the advantage shrinks.
- **Expert parallelism** spreads experts across GPUs ([splitting models across GPUs](./splitting-models-across-gpus.md)).

Mixtral 8x7B: 8 experts per layer, top 2, 47B total, 13B active (not 8 × 7B = 56B, because attention and embeddings are shared).

## Worked example

Qwen3 8B, figures from [PR #49](./inference-memory-calculator.md): L = 36, H = 32 query heads, d = 128, BF16 (2 bytes), context 32,768 tokens, batch 1.

| Variant | Per token | At 32,768 tokens |
| --- | --- | --- |
| MHA (H_kv = 32) | 2 × 32 × 128 × 36 × 2 = 589,824 bytes = 576 KiB | 19,327,352,832 bytes = 18 GiB |
| GQA as shipped (H_kv = 8) | 147,456 bytes = 144 KiB | 4.5 GiB |
| MQA (H_kv = 1) | 18,432 bytes = 18 KiB | 576 MiB |

GQA is why the [PR #49](./inference-memory-calculator.md) cache is 4.5 GiB rather than 18 GiB.

Hypothetical: if 18 of the 36 layers used a 4,096-token window (Qwen3 8B does not), each layer costs 2 × 8 × 128 × 2 = 4,096 bytes per token. Global layers: 18 × 32,768 × 4 KiB = 2.25 GiB. Window layers: 18 × 4,096 × 4 KiB = 288 MiB. Total about 2.53 GiB instead of 4.5 GiB.

MoE: Mixtral in BF16 stores 47B × 2 = 94 GB, more than one 80 GB GPU, yet at batch 1 each token reads about 13B × 2 = 26 GB of weights, 3.6 times fewer bytes than a dense 47B model.

**Interview line:** "The KV cache is 2 × KV heads × head size × layers × bytes per token, so the cheapest lever is fewer KV heads: GQA cuts Qwen3 8B's 32K cache from 18 GiB to 4.5 GiB. MoE is the opposite trade: memory for every expert, but bandwidth and compute only for the few a token uses."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| KV cache per token formula? | 2 × KV heads × head dim × layers × bytes per value |
| MQA vs GQA? | One shared K/V for all heads vs one per group of heads |
| What does MLA store? | A compressed latent per token per layer, expanded into K and V when needed |
| What is an attention sink? | Early tokens that soak up attention; evicting them breaks windowed models |
| Total vs active parameters? | All weights stored vs weights one token passes through |
| Why can't MoE skip storing idle experts? | The next token may route to any of them |

## Sources

- [GQA: Training Generalized Multi-Query Transformer Models from Multi-Head Checkpoints](https://arxiv.org/abs/2305.13245), Ainslie et al., Google Research, 2023.
- [DeepSeek-V2: A Strong, Economical, and Efficient Mixture-of-Experts Language Model](https://arxiv.org/abs/2405.04434), DeepSeek-AI, 2024.
- [Efficient Streaming Language Models with Attention Sinks](https://arxiv.org/abs/2309.17453), Xiao et al., ICLR 2024.
- [Mixtral of Experts](https://arxiv.org/abs/2401.04088), Jiang et al., Mistral AI, 2024.

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
