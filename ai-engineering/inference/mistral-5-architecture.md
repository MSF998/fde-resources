# Mistral 5 architecture: hybrid attention and a 512-expert MoE

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

Clients in healthcare and in regulated companies often want an open model they can host themselves, and they ask about long context ("can it read the whole patient history or the whole ticket thread?"). Mistral 5 is a clear example of how 2026 open models get to 1M tokens: mostly linear-attention layers, a few sparse attention layers and a very wide mixture of experts. Reading it lets me explain why a 95B model can run on one workstation, what "95B-A7B" costs in memory, and where the trade-offs are. Those are FDE interview and client questions, and they feed my cost notes on self-hosting vs the API.

**Source:** [Mistral 5 architecture notes](https://sebastianraschka.com/blog/2026/mistral-5-architecture-notes.html), Sebastian Raschka, 18 December 2026. Read from a stored copy dated 21 December 2026. Picked for the daily AI engineering reading list, 22 December 2026.

**Read first:** [Attention variants and mixture of experts](./attention-variants-and-moe.md), [Linear and sparse attention](./linear-and-sparse-attention.md) (new prerequisite), [Inference memory](./inference-memory-calculator.md)

*Question this note answers: how is Mistral 5 built, and what does each design choice do to memory, speed and quality?*

## The two models

| Model | Total parameters | Active per token | Blocks |
| --- | --- | --- | --- |
| **Mistral 5 Flash** | 422B | about 24B | 52 |
| **Mistral 5 Nano** | 95B | about 7B | 40 |

Pretrained jointly by Mistral and NVIDIA's Nemotron team; post-trained by Mistral. Released three days after DeepSeek V4.1 Flash. Context window: 1M tokens.

## Attention: mostly linear, a few sparse

| | Nano | Flash |
| --- | --- | --- |
| Linear layers (Gated DeltaProduct) | 32 | 40 |
| Softmax layers (sparse MQA) | 8 | 12 |

- **Gated DeltaProduct** applies the delta rule three times per token, then reads the state once. Compared with Qwen3-Next's Gated DeltaNet (once per token), Mistral also moves RMSNorm to after the output gate.
- **Sparse MQA:** all query heads (16 in Nano) share one key head and one value head (MQA). An indexer, borrowed from DeepSeek Sparse Attention, picks up to 2,048 past positions per query, shared across heads. At 1M tokens that is about 0.2% of the context.
- **Not in the article:** positional encoding, sliding-window sizes, licence, training token counts.

## Mixture of experts

| | Flash | Nano |
| --- | --- | --- |
| Blocks with MoE | 36 | 28 |
| Blocks with a dense FFN | 4 | 4 |
| Blocks with no FFN | 12 | 8 |

- **512 routed experts** per MoE layer. Each token uses **10 routed + 1 shared** expert. (Nemotron 3 Super picks 22 routed experts.)
- **Latent experts:** routed experts work in a smaller space, 1,536 instead of 5,632 in Flash, so each expert is cheap.
- **Shortcut routing:** the router and routed experts take the block's input before attention. So 10 of the 11 experts run in parallel with attention; only the shared expert waits for attention's output. That hides expert compute behind attention.

**Active share:** Flash runs 24B of 422B, about 5.7% of its weights per token. Memory still follows the 422B total ([attention variants: MoE](./attention-variants-and-moe.md#4-mixture-of-experts-moe)).

## Memory and speed, measured by the author

Nano in llama.cpp, text-only GGUF, 4-bit MXFP4 experts and a BF16 backbone:

| Context window | Peak RAM |
| --- | --- |
| 8,192 tokens | 56.2 GiB |
| 32k (30,720-token prompt) | 56.8 GiB |
| 1M tokens | 77.5 GiB |

Going from a 1M window to 32k saved 20.7 GiB, about half from the smaller KV cache and half from smaller compute buffers. Sparse attention cuts compute per query, but **every key and value is still cached**, so the softmax layers' cache still grows with context.

On a DGX Spark, Nano generated about 22 tokens per second (8,192 context, FP16 KV cache, no speculative decoding) and processed prompts at 1,034 tokens per second at 4,096 input.

## How it compares

| | Score | Note |
| --- | --- | --- |
| Mistral 5 Flash, AA Intelligence Index | 40.38 | Max reasoning effort |
| DeepSeek V4.1 Flash 1214 | 40.64 | |
| Mistral 5 Nano | 35.64 | Max reasoning effort |
| Qwen4-35B-A3B | 24.71 | Generated about 2.5× faster than Nano locally (54.7 vs 22.2 tokens per second) |

On the Coding Agent Index, DeepSeek V4.1 Flash in its own harness scored 48.99 vs Mistral 5 Flash 43.07 and Nano 31.27; the author says changed benchmark sets explain part of that gap.

**Similar design:** Nemotron 3.5 Super VL is also a hybrid, but with GQA softmax layers and Mamba-2 linear layers.

## Caveats the author gives

- The models are new; real-world behaviour is not established.
- Nano and Qwen4 speed runs used different llama.cpp builds and different numbers of runs, so the speed comparison is rough.
- Benchmark figures use maximum reasoning effort.
- See also [benchmarks and contamination](../evals/benchmarks-and-contamination.md) before using index scores to pick a model.

## What this means for an FDE

- **"95B-A7B on one box"** is possible because of 4-bit experts and few growing-cache layers, but you still need memory for all 95B. Budget RAM for total parameters, speed for active ones.
- **Long context costs less, not nothing.** Sparse attention cuts compute; the KV cache of the softmax layers still grows. Size the window to the real need (the 32k window saved 20.7 GiB).
- **Check exact recall** on the client's own long documents; hybrids trade some far-back recall for cost.
- **Serving:** confirm the engine supports Gated DeltaProduct and the sparse indexer before promising a vLLM or llama.cpp deployment.

**Interview line:** "Mistral 5 gets to a million tokens by making four of every five layers linear attention with a fixed-size state, and the rest sparse MQA that reads only 2,048 positions per query. The MoE has 512 small experts with 11 active, and most of them run in parallel with attention. Memory follows the 95B or 422B total, speed follows the 7B or 24B active."

## Interview question

*A hospital wants to self-host an open model that reads a whole patient record of about 200k tokens. Why might a hybrid like Mistral 5 Nano fit where an all-softmax model of the same size would not, and what would you test before committing?*

Answer outline: only 8 of 40 layers keep a growing KV cache, and they use one KV head, so the cache is a small fraction of an all-softmax GQA model's; 4-bit experts keep weights near 56 GiB. Test exact recall of facts far back in real records, throughput at the target window, engine support, and compare with a RAG approach on the same questions.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What do 95B-A7B and 422B-A24B mean? | Total vs active parameters per token |
| What fraction of Nano's layers are softmax? | 8 of 40 |
| How many past tokens does each sparse query read? | Up to 2,048 |
| How many experts does each token use? | 10 routed plus 1 shared, out of 512 |
| What is shortcut routing? | Experts take the block input before attention, so they run in parallel with it |
| Does sparse attention shrink the KV cache? | No, all keys and values are still stored |

## Sources

- [Mistral 5 architecture notes](https://sebastianraschka.com/blog/2026/mistral-5-architecture-notes.html), Sebastian Raschka, 18 December 2026. All measurements and scores above are from this article.
