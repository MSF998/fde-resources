# OXIL: a 500K-token cold resume from a quantised KV cache on disk

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

I want to run local models on my own PC as I build it up in stages, and the wall I'll hit is long context: the KV cache grows until the machine swaps, and restarting a long session means re-reading the whole prompt. This post shows a Rust engine that compresses the KV cache to 4-bit, saves it to SSD and reloads a 500K-token session in 3.3 seconds instead of about 17 minutes. It runs only on Apple Silicon, so I can't use it as is, but the idea (store the prefix's KV cache, reload it, prefill only the new tail) is the same one behind prompt caching on Bedrock, and it is a good example for interview questions on KV cache memory.

**Source:** [500K cold resume](https://oxil.dev/writing/500k-cold-resume), systems essay on oxil.dev for OXIL v0.2.3, 22 December 2026 (no author named on the page). Read from a stored copy dated 23 December 2026. Picked for the daily AI engineering reading list, 24 December 2026.

**Read first:** [GPU memory and precision](./gpu-memory-and-precision.md), [attention variants and mixture of experts](./attention-variants-and-moe.md) (the KV cache), [linear and sparse attention](./linear-and-sparse-attention.md) (Gated DeltaNet state), [quantisation methods](./quantisation-methods.md), [inference speedups](./inference-speedups.md) (KV offload)

*Question this note answers: how can a local engine resume a very long session in seconds, and what does it trade to fit the KV cache in memory?*

## The idea in one paragraph

Long-context local agents (Claude Code, OpenCode, Cline pointed at a local model) hit two walls on a laptop. First, the KV cache grows with every token until macOS starts swapping and speed collapses. Second, after a restart the engine must **prefill** the whole history again, which takes minutes at hundreds of thousands of tokens. OXIL attacks both: it stores the KV cache in **4-bit**, so a huge context fits in memory, and it **saves the cache for each prefix to SSD**, so a restart reloads it instead of recomputing it and only the new tail tokens are prefilled.

## How it works

| Part | What it does |
| --- | --- |
| **TQ4 KV cache** | "Block-H64 TurboQuant 4-bit": keys are rotated with a Hadamard transform before 4-bit packing, which spreads outlier channels across each 64-value block so they quantise better |
| **HYPIC persistence** | The prefix is split into content-addressed chunks saved to NVMe SSD. Each holds compressed attention blocks (stored before RoPE) and the Gated DeltaNet recurrent state, since the test model mixes attention and linear-attention layers |
| **Streamed restore** | Early versions loaded every chunk at once, spiking RAM by 8 to 18 GB. v0.2.3 loads four chunks at a time into pre-reserved slots, so the extra peak is about 350 MB |
| **Tail prefill** | Only tokens after the point where the new request differs from the saved prefix are computed live |
| **Session checkpoints** | Several checkpoints per session give a 0.19 s rewind |

It is an Apache-2.0 Rust engine with Anthropic `/v1/messages` and OpenAI `/v1/chat/completions` endpoints on localhost.

## The numbers (the author's own runs, mostly a 2021 M1 Max with 64 GB)

| Workload | OXIL | Without it |
| --- | --- | --- |
| 296,670-token cold restore | 2.05 s | about 8 min cold prefill |
| 500K-token cold restore | **3.29 s** | **about 17 min** cold prefill |
| About 1M-token cold restore | 24.1 s | out of memory on 64 GB |
| Turn-2 latency at 509K | 171.2 ms | swap or out of memory |

KV cache size for Qwen 4 35B-A3B in TQ4: 120.5 MiB at 17.5K tokens, 819.5 MiB at 130.6K, 3,037.5 MiB at 509.4K. At about 1M live tokens the whole process used 41.4 GiB with no swap. RAM stayed flat at about 36.1 GB during a 296K restore.

Decode at 131K context: 55.2 to 68.2 tokens a second with no swap, against 0.065 tokens a second in swap under another engine (oMLX 0.8.5).

## Quality

Every reported run passes OXIL's own 4-part check (Python execution, exact decimal finance maths, strict tool-call JSON, a small needle-in-a-haystack), with 2 of 2 needle tests at about 509K and 1M tokens. The essay warns that 3-bit weight quantisation "can occasionally produce 10x decimal slips" on strict finance problems, and suggests 2.5-bit FITQ, 4, 6 or 8-bit when exact decimals matter.

## Limits of the evidence

- Apple Silicon only (M1 to M6): no Linux, Windows or CUDA. That rules out my PC build as it stands.
- All main numbers are the author's on one machine; some faster figures are community runs.
- The quality check is small and the author's own; a 4-bit KV cache can change outputs, so it needs a real eval on your task.
- Some models are slower than llama.cpp at long prefill, and one checkpoint has an open first-request hang.

## What this means for an FDE

- KV cache memory, not weights, is what breaks long-context local deployments. Estimate it per token before promising "it runs on a laptop".
- Persisting a prefix's KV cache is the local version of provider prompt caching: same rule, the prefix must be identical, and only the changed tail is recomputed.
- Quantising the KV cache is a different trade from quantising weights. Test it with long-context checks such as needle-in-a-haystack and exact-value tasks, not only short prompts.
- For a client who needs on-premises long sessions (for example clinical notes that cannot leave the building), ask about restart time and swap, not just tokens a second.

**Interview line:** "Long local sessions fail on KV cache memory and on re-prefilling after a restart. OXIL stores the KV cache in 4-bit with a Hadamard rotation, saves each prefix's cache to SSD, and on restart reloads it and prefills only the new tail. A 500K-token session resumes in 3.3 seconds instead of about 17 minutes on an M1 Max. It's the same idea as prompt caching, done locally."

## Interview question

*A hospital wants a coding or notes assistant on local Macs, with sessions that run for days and restart often. What limits you, and what would you do?*

Answer outline: estimate KV cache size at the expected context and check it fits in unified memory without swap; quantise the KV cache and evaluate on long, exact tasks; persist prefix caches to disk so a restart reloads instead of re-prefilling; keep prompts' fixed parts first so prefixes stay identical; measure restore time, turn latency and swap on the client's actual machines.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What two problems does OXIL target? | Swap once the KV cache grows, and re-prefilling after a restart |
| What is TQ4? | A 4-bit KV cache format with a Hadamard rotation per 64-value block |
| Why rotate before quantising? | To spread outlier channels so 4-bit loses less |
| 500K-token cold resume? | 3.29 s against about 17 min of cold prefill |
| Why load chunks four at a time? | To keep the extra RAM peak near 350 MB instead of 8 to 18 GB |
| Can I run it on a Windows or Linux PC? | No, Apple Silicon only |

## Sources

- [500K cold resume](https://oxil.dev/writing/500k-cold-resume), oxil.dev (OXIL v0.2.3), 22 December 2026, stored copy retrieved 23 December 2026. All numbers above are from the essay.
