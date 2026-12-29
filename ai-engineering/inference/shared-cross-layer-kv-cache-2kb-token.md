# The 2KB token: one shared, compressed KV cache for all layers

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

When my PC is built, a single 24 GB-class GPU is the realistic ceiling, and the KV cache, not the weights, is what stops a small model serving several long conversations at once. This paper claims that on such a card a 4B model goes from about 4 concurrent 32k-token sequences to 64, by squeezing each token's keys and values for all layers into 2 KB, with frozen weights and a codec trained in a few hours on one GPU. That is the kind of trade I'd weigh for a client who wants to self-host ServiceNow ticket summarisation for many agents at once, and KV cache maths is a standard FDE interview question. It builds directly on my [OXIL note](./oxil-kv-cache-persistence.md), which shrank the KV cache with 4-bit quantisation; this goes much further.

**Source:** [The 2KB Token: Attending Directly to a Shared Cross-Layer KV Cache](https://huggingface.co/papers/2612.40502), Lucian Bicsi (the only author the page names), Hugging Face Papers, arXiv 2612.40502, 24 December 2026. Read from a stored copy of the Hugging Face page dated 27 December 2026. **Only the abstract and the comments loaded**; the paper itself (architecture details, training loss, full tables) did not, so treat the numbers below as the abstract's claims. Picked for the daily AI engineering reading list, 29 December 2026.

**Read first:** [GPU memory and precision](./gpu-memory-and-precision.md), [attention variants and mixture of experts](./attention-variants-and-moe.md) (what the KV cache is and how GQA shrinks it), [inference memory](./inference-memory-calculator.md), [quantisation methods](./quantisation-methods.md), [OXIL: quantised KV cache persistence](./oxil-kv-cache-persistence.md)

*Question this note answers: how much can the KV cache shrink without retraining the model, and what does that buy on one 24 GB GPU?*

## The idea in one paragraph

Normally every layer stores its own keys and values for every token, so the cache grows with layers × KV heads × head size × context. The paper compresses one token's keys and values **across all layers** into a single shared 2 KB code in int4. A fused Triton kernel then **attends to the compressed code directly**, never unpacking it back to bf16, and each layer reads only its own cyclic slice of the code. The model's weights stay frozen; only a small linear encoder and decoder are trained, offline, by distilling the original model's outputs.

## The memory maths

My own check of the abstract's figures, using each model's config (KV bytes per token = 2 for K and V × layers × KV heads × head size × 2 bytes for bf16):

| Model | Layers, KV heads, head size | bf16 KV per token | At 2 KB | Ratio |
| --- | --- | --- | --- | --- |
| Qwen3-4B | 36, 8, 128 | 147 KB | 2 KB | about 72x |
| Llama-3.1-8B | 32, 8, 128 | 131 KB | 2 KB | about 64x |

That matches the paper's "64-72x". On a 24 GB card with a 4B model, one 32k-token sequence needs about 4.8 GB of KV cache in bf16, so after about 8 GB of weights only 3 fit (the paper says the GPU runs out of memory at four; at two for Llama-3.1-8B). At 2 KB a 32k sequence needs about 64 MB, so 64 sequences take about 4 GB, which is the paper's "over 2M cached tokens".

## The claims

| Claim | Number (from the abstract and comments) |
| --- | --- |
| Accuracy on an 8-task LongBench | 98.8 to 99.3% of exact bf16 |
| 32k RULER needle retrieval | Matches bf16 |
| Concurrency on one 24 GB L4 | Up to 64 sequences of 32k tokens |
| Batch size against bf16 | 21 to 32x larger |
| Peak throughput | 2.0 to 5.25x higher |
| Decode speed | Faster than FlashDecoding in bf16 at the same batch size; 7.9 to 9.0x faster than rebuilding K and V for each layer |
| Per-layer memory traffic | 2.67x below bf16 |
| With SnapKV eviction added | 1 KB per token (about 144x); a comment gives 99.37% of bf16 at 50% SnapKV |
| Training cost | A few hours on one GPU (a comment says 4 to 6 hours on an L4) |

## How it fits with what I already know

- **GQA and MLA** (see [attention variants](./attention-variants-and-moe.md)) shrink the cache by changing the model's architecture, so they need training from the start. This one is **retrofitted** to a frozen model, like KV quantisation.
- **KV quantisation**, such as OXIL's 4-bit cache, shrinks each layer's values about 4x. This one also **shares across layers**, which is where most of the 64-72x comes from.
- **Eviction** (SnapKV) drops tokens; this keeps every token but makes each one smaller, so the two combine.

## Limits of the evidence

- Only two models, Qwen3-4B and Llama-3.1-8B, and one GPU type for throughput.
- Each model needs its own trained codec.
- The page compares only with bf16 and kernel baselines, not with other KV compression methods, and reports no perplexity.
- A single-author paper, days old, not yet reviewed by others; I read only the abstract.

## Trying it

The page links code and trained codecs at `github.com/hashgrid-labs/kvbits`, with a drop-in Hugging Face `Cache` class so `model.generate()` works unchanged, and codec repos for both models. I haven't run it. On my PC, the first test would be the same model with and without the codec on a fixed long-context eval set, comparing accuracy, sequences that fit, and tokens per second.

## What this means for an FDE

- **Concurrency is a KV cache question.** When a client asks how many users one GPU can serve, do the table above first: weights are fixed, the cache grows with users × context.
- **Retrofit methods change the cost case.** If a few hours of codec training buys 16x more concurrent long sessions, self-hosting can beat the API sooner (see [self-hosting vs the API](../cost/05-self-hosting-vs-api.md)).
- **Measure on the client's task.** 99% of LongBench is an average; check the tasks that matter (exact IDs, ticket numbers, dates) before trusting a compressed cache.
