# Inference memory: how to estimate whether a model fits a GPU, and how fast it runs

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Learn these first:** [GPU memory and precision](./gpu-memory-and-precision.md), [Attention variants and mixture of experts](./attention-variants-and-moe.md). The full order is in the [prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note).

**Source:** [LLM Memory Calculator](https://sebastianraschka.com/llm-architecture-gallery/memory-calculator/), Sebastian Raschka, part of his LLM Architecture Gallery (no date shown, page footer 2026). Found via The Daily Diff (tdd.cat), 2026-12-14.

**Read first:** [Foundations: weights, precision and architecture](../foundations/notes.md#weights-precision-and-architecture), [Transformers: size, parameters and dimensions](../foundations/transformers.md#6-size-parameters-and-dimensions), [AI system design: do the numbers](../ai-system-design.md#6-do-the-numbers).

"Will this model run on the client's GPU, and how fast?" is one of the first questions in any self-hosting conversation. Raschka's calculator answers it with two simple formulas, one for the weights and one for the KV cache, plus a bandwidth-based speed estimate. The key insight from its examples: at long contexts the KV cache can be bigger than a quantised model's weights, so context length and batch size matter as much as parameter count.

## The three parts of serving memory

| Part | What it is | Scales with |
| --- | --- | --- |
| Weights | The model's parameters | Parameter count and weight precision. Counted once, whatever the batch |
| KV cache | Saved keys and values for every token in every sequence | Layers, KV heads, head size, context length, batch size, cache precision |
| Overhead | Activations, temporary buffers, allocator overhead, quantisation scales | Not modelled. The calculator leaves a reserve (10 percent in its example) for other tensors |

## The formulas

**Weights:**

```
weight bytes = parameter count × weight bits ÷ 8
```

**KV cache:**

```
elements per token = 2 × KV heads × head dimension × layers
KV cache bytes     = elements per token × context tokens × batch size × cache bits ÷ 8
```

The 2 is for keys and values. With grouped-query attention, KV heads = query heads ÷ group size, which is why GQA shrinks the cache. Only the KV cache is multiplied by batch size.

**Speed (decode):** each generated token reads the active weights and the KV cache once, so

```
tokens per second ≈ memory bandwidth ÷ (weight bytes + KV bytes) × utilisation
```

**Units:** GB is 10^9 bytes, GiB is 2^30 bytes. Mixing them is a common source of "it should fit" surprises (16 GB is 14.90 GiB).

## Worked example: Qwen3 8B (numbers from the page)

Architecture: 8B parameters, 36 layers, 32 query heads in groups of 4, so 8 KV heads, head dimension 128.

| Step | Calculation | Result |
| --- | --- | --- |
| Elements per token | 2 × 8 × 128 × 36 | 73,728 |
| KV bytes per token, BF16 (2 bytes) | 73,728 × 2 | 147,456 bytes = 144 KiB |
| KV bytes per token, 8-bit | 73,728 × 1 | 72 KiB |
| KV cache, 32,768 tokens, batch 1, BF16 | 147,456 × 32,768 | 4,831,838,208 bytes, about 4.83 GB (4.5 GiB) |
| Same, 8-bit cache | half of the above | about 2.25 GiB |
| Weights, BF16 | 8B × 2 bytes | 16 GB (14.90 GiB) |
| Weights, 4-bit | 8B × 0.5 bytes | 4 GB (3.73 GiB) |
| Total, BF16 weights and cache | 16 + 4.83 | about 20.83 GB (19.40 GiB) |

Two things to notice:

- **4K context at batch 8 costs the same cache as 32K at batch 1** (both are 32,768 cached tokens), so the page gives the same 20.83 GB total for both.
- **With 4-bit weights, the 32K cache (4.5 GiB) is larger than the weights (3.73 GiB).** Quantising weights alone stops paying off at long contexts.

**Does it fit a 24 GB GPU?** The page: 24 − 20.83 = 3.17 GB left. My addition: with the example 10 percent reserve for other tensors, usable memory is 21.6 GB, leaving about 0.77 GB. It fits, but tightly, and activations and allocator overhead are not counted.

**Speed on a DGX Spark** (273 GB/s, from the page): with 4-bit weights and BF16 cache at 32K, 273 ÷ (4 + 4.83) ≈ 30.9 tokens per second at peak, about 21.6 at the example 70 percent utilisation.

**A cheaper variant (my arithmetic with the page's formulas):** 4-bit weights and 8-bit cache at 32K is about 4 + 2.42 = 6.4 GB, and 273 ÷ 6.4 × 0.7 ≈ 30 tokens per second. Halving the cache helps memory and speed.

## Special cases the page handles

| Case | How to count it |
| --- | --- |
| Mixture of experts | Weight memory uses total parameters (any token can hit any expert). Speed uses active parameters. Qwen3 30B-A3B (about 3B active) at 32K with 4-bit weights needs 18.22 GB against 8.83 GB for Qwen3 8B, but is estimated at 40.5 against 21.6 tokens per second |
| Sliding-window layers | Count only the window, if the runtime drops older entries. GPT-OSS 20B: half its layers attend to 128 tokens, half to the full 32,768. Tencent Hy4-flash: 12 global layers and 30 layers with a 512-token window |
| N-gram lookup tables | Qwen4 35B-A3B adds 20B table parameters (10 GB at 4 bits). They can be offloaded to CPU RAM, which frees nothing if CPU and GPU share memory |

## How much to trust it

The page's own caveats: it ignores activations, temporary buffers, allocator overhead, quantisation scales and zero points, padding, prefix sharing, beam search, speculative decoding and multi-token prediction layers, and assumes all weights are on one GPU. The 70 percent utilisation is an arbitrary example, and the speed estimate can be too high: for Qwen4 35B-A3B it predicts 123.7 tokens per second, while the author measured about 55 with llama.cpp (matching about 31 percent utilisation). Results also depend on the runtime supporting the precision mix.

## What this means for an FDE

1. **Size with the formula before buying or renting hardware.** Write down weights, KV cache at the client's real context length and concurrency, and a reserve. Use one unit (GB or GiB) throughout.
2. **Ask for context length and concurrency, not just "which model".** A RAG assistant with 32K prompts and 8 concurrent users needs eight times the cache of a single user.
3. **Quantise the cache as well as the weights** when long contexts dominate, after checking quality on the client's evals.
4. **Treat speed estimates as an upper bound.** Benchmark on the real runtime and hardware before promising latency.
5. **Remember MoE models need memory for all experts** even though they run as fast as a much smaller model.

**Interview line:** "Serving memory is weights plus KV cache plus overhead. Weights are parameters times bytes per weight. The cache is 2 × KV heads × head size × layers per token, times context, times batch, times bytes. For Qwen3 8B at 32K that is about 4.8 GB of cache, more than the model's 4-bit weights, so context and concurrency drive GPU sizing as much as model size."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| How do you compute weight memory? | Parameters × bits ÷ 8. 8B at BF16 is 16 GB |
| How do you compute KV cache memory? | 2 × KV heads × head dim × layers × tokens × batch × bytes |
| Why does GQA shrink the cache? | Fewer KV heads: query heads ÷ group size |
| What does batch size multiply? | Only the KV cache, not the weights |
| How do you estimate decode speed? | Bandwidth ÷ bytes read per token (weights plus cache), times utilisation |
| What does the calculator leave out? | Activations, buffers, allocator overhead, quantisation scales, multi-GPU splits |

## Sources and changes

- **From the page:** the formulas, the Qwen3 8B figures, the MoE, sliding-window and n-gram examples, the speed examples and the caveats.
- **Added by me:** the three-parts table, the 10 percent reserve check (0.77 GB left), the 4-bit plus 8-bit cache variant (about 6.4 GB, about 30 tokens per second), the "What this means for an FDE" section, the interview line and the Q&A. The calculator is interactive (it needs JavaScript); this note uses the formulas and examples the page states in text.

---

[AI engineering](../README.md) · [Home](../../README.md)
