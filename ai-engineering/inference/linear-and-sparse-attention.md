# Linear and sparse attention: how long-context models stop the cost from growing with every token

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Needed for:** [Mistral 5 architecture](./mistral-5-architecture.md)

**Read first:** [Attention variants and mixture of experts](./attention-variants-and-moe.md), [The math behind attention](../foundations/math-for-transformers.md), [GPU memory and precision](./gpu-memory-and-precision.md)

*Question this note answers: what are linear attention, delta-rule layers (DeltaNet, Gated DeltaNet, DeltaProduct) and sparse attention, and why do 2025-2026 models mix a few normal attention layers with many of these?*

You know that normal (softmax) attention compares each new token with every earlier token, and that the KV cache keeps every earlier key and value. Both grow with context length. This note covers the two families of fixes that newer long-context models combine.

## 1. The problem in numbers

For a sequence of n tokens:

| | Softmax attention | What we want |
| --- | --- | --- |
| Work per new token | grows with n (compare with all n past tokens) | constant, or a small fixed number |
| Memory per layer | KV cache grows with n | fixed size, or much smaller |
| Training cost for the whole sequence | about n² | about n |

At 1 million tokens the n² term dominates everything. Sliding windows ([attention variants](./attention-variants-and-moe.md#3-sliding-windows-and-attention-sinks)) cap it but forget anything older than the window.

## 2. Linear attention: a running summary instead of a cache

Softmax attention computes softmax(q · k) for every past key. **Linear attention** drops the softmax (or replaces it with a simple feature map), which lets the maths be reordered: instead of keeping every key and value, keep one running **state matrix** S that adds up kᵀv for each token. A new query just reads the state: output = q · S.

- The state has a fixed size (head dimension × head dimension), whatever the context length.
- So each new token costs the same, and there is no growing KV cache for that layer.
- It behaves like an RNN at inference time, which is why the 2020 paper was titled "Transformers are RNNs".

**The catch:** a fixed-size state cannot store everything. Plain linear attention only ever **adds** to S, so old information piles up and blurs. Recall of exact facts from far back ("what was the ticket number in message 3?") is weaker than softmax attention.

## 3. The delta rule: overwrite instead of only adding

**DeltaNet** fixes the piling up with the **delta rule**, an old idea from learning theory. Before writing a new key-value pair, it reads what the state currently returns for that key, and writes only the **difference** (the delta) between the new value and the old one. In effect it overwrites the slot for that key rather than adding on top.

| Variant | What it adds | Plain meaning |
| --- | --- | --- |
| **DeltaNet** | Delta-rule update | Overwrite what the state stored for this key |
| **Gated DeltaNet** | A learned **gate** (decay) on the state | The layer can also fade out the whole memory when the topic changes |
| **Gated DeltaProduct** | Applies the delta rule several times per token (for example 3), then reads once | More expressive state change per token, at more compute |
| **Mamba-2** (state-space model) | A different derivation, same family: fixed-size state with learned decay | NVIDIA's Nemotron hybrids use it for their linear layers |

Qwen3-Next uses Gated DeltaNet; Mistral 5 uses Gated DeltaProduct.

## 4. Sparse attention: keep softmax, but look at fewer tokens

The other family keeps normal softmax attention and the full KV cache, but each query only attends to a **chosen subset** of past tokens.

- **DeepSeek Sparse Attention** (DeepSeek-V3.2, 2025) adds a small, cheap **indexer** that scores past tokens for each query and keeps the top k (2,048 in DeepSeek's design). Full attention then runs only over those.
- **Saves:** compute per query. At 1M tokens, 2,048 positions is about 0.2% of the context.
- **Does not save:** KV cache memory. Every key and value must stay stored, because a later query may pick any of them.

## 5. Why models mix layer types

Linear layers are cheap but forgetful; softmax layers recall exactly but cost more as context grows. So **hybrid** models stack mostly linear layers and a few softmax (or sparse softmax) layers:

| Model | Linear layers | Softmax layers | Ratio |
| --- | --- | --- | --- |
| Qwen3-Next | Gated DeltaNet | gated attention | about 3 linear : 1 softmax |
| Nemotron hybrids | Mamba-2 | GQA | mostly Mamba |
| Mistral 5 Nano | 32 Gated DeltaProduct | 8 sparse MQA | 4 : 1 |
| Mistral 5 Flash | 40 Gated DeltaProduct | 12 sparse MQA | about 3.3 : 1 |

**What it does to memory:** only the softmax layers keep a KV cache that grows with context. If 8 of 40 layers are softmax, the growing part of the cache is about a fifth of an all-softmax model with the same heads, and using MQA (one KV head) shrinks it further. The linear layers add a fixed-size state per sequence.

## Worked example

An all-softmax model: 40 layers, GQA with 8 KV heads. A hybrid: 8 softmax layers with MQA (1 KV head) and 32 linear layers. Same head dimension and precision.

Growing KV cache, relative to the all-softmax model:

(8 layers × 1 KV head) ÷ (40 layers × 8 KV heads) = 8 ÷ 320 = **1/40**

So at 1M tokens, where the all-softmax cache might need hundreds of GiB, the hybrid's growing cache is 40 times smaller. This is an illustration with assumed shapes, not a measured figure for any real model.

## What this means for an FDE

- When a client wants very long context (whole case histories, long ServiceNow threads), ask which layers keep a full cache. A "1M context" hybrid can fit on hardware an all-softmax model cannot.
- Hybrids may be weaker at exact recall of a detail buried far back. Test needle-in-a-haystack style questions on the client's own documents before trusting long context over retrieval.
- Serving support lags: check that vLLM or llama.cpp supports the specific linear layer before promising self-hosting ([serving fine-tuned and quantised models](./serving-fine-tuned-and-quantised-models.md)).

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What does linear attention keep instead of a KV cache? | A fixed-size running state matrix |
| Why does plain linear attention forget badly? | It only adds to the state, so old information blurs |
| What does the delta rule change? | It writes the difference, overwriting the old value for that key |
| What does the gate in Gated DeltaNet do? | Lets the layer decay the whole state |
| Does sparse attention shrink the KV cache? | No, it cuts compute; all keys and values stay stored |
| Why hybrid models? | Linear layers are cheap, a few softmax layers keep exact recall |

## Sources

Written from background knowledge of these papers; not re-read for this note, so check details before quoting them in an interview.

- Katharopoulos et al., "Transformers are RNNs: Fast Autoregressive Transformers with Linear Attention", 2020 (arXiv 2006.16236).
- Yang et al., "Parallelizing Linear Transformers with the Delta Rule over Sequence Length" (DeltaNet), 2024 (arXiv 2406.06484).
- Yang, Kautz and Hatamizadeh, "Gated Delta Networks", 2024 (arXiv 2412.06464).
- Siems et al., "DeltaProduct", 2025 (arXiv 2502.10297).
- Dao and Gu, "Transformers are SSMs" (Mamba-2), 2024 (arXiv 2405.21060).
- DeepSeek-V3.2-Exp technical report, 2025 (DeepSeek Sparse Attention).
- Model layer counts for Mistral 5 from Sebastian Raschka's notes, see [Mistral 5 architecture](./mistral-5-architecture.md).
