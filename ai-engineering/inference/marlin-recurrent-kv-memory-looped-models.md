# Marlin: recurrent KV memory for looped language models

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

My last two inference notes, [OXIL](./oxil-kv-cache-persistence.md) and [the 2KB token](./shared-cross-layer-kv-cache-2kb-token.md), used the KV cache as something to shrink. Marlin uses it the other way round: as scratch space where a model writes its intermediate reasoning, so a small model can answer two-step questions without spelling out a chain of thought. That is the kind of model I'd want on my planned PC or a client's own hardware: a 4-bit, 2.6 GB model that answers "which assignment group owns the service this CI belongs to?" in one pass, instead of a large model that writes paragraphs first. It is also a clear example for interviews of the difference between thinking in tokens and thinking in hidden states, and of why a benchmark table needs its grader and settings read before the numbers.

**Source:** [simeronAI/marlin](https://github.com/simeronAI/marlin) on GitHub, the README for "Marlin: Recurrent KV Memory for Looped Language Models" (arXiv 2612.39723) by Konstantinos and Gregory Sarantinos of Simeron Technologies, paper listed 23 December 2026. Read from a stored copy of the README dated 30 December 2026, plus the paper's abstract on [deeplearn.org](https://deeplearn.org/arxiv/903591/marlin:-recurrent-kv-memory-for-looped-language-models). **The paper itself did not load**, and on GitHub the "How Marlin Works" figure showed only a loading placeholder and the file list was cut short, so the mechanism below comes from the README text and the abstract. Picked for the daily AI engineering reading list, 31 December 2026.

**Read first:** [attention variants and mixture of experts](./attention-variants-and-moe.md) (what the KV cache holds), [inference speedups](./inference-speedups.md), [quantisation methods](./quantisation-methods.md), [OXIL](./oxil-kv-cache-persistence.md) and [the 2KB token](./shared-cross-layer-kv-cache-2kb-token.md)

*Question this note answers: what is a looped model, why does it fail at two-step questions, and how does Marlin's KV memory fix that without adding weights?*

## What a looped model is

A normal transformer runs each token once through a stack of different layers. A **looped** (or depth-recurrent) model reuses the same shared block several times per token, so it gets more "thinking depth" without more parameters. Ouro, Huginn and NVIDIA's Dory are the looped models the README tests.

## The problem

The abstract says pretrained looped models score **0.0%** on unseen two-hop questions (A relates to B, B relates to C, so what is A to C?) when they can't write out a chain of thought. It gives two reasons:

1. **Drift:** after each loop, the hidden states move away from the space of the input embeddings, so the next loop reads something unlike any real token.
2. **No place to keep the middle answer:** each loop overwrites the same token position in place, so the first hop's result has nowhere separate from the prompt to live.

## How Marlin fixes it

1. **Project back:** each intermediate loop state is decoded softly onto the input embedding table (top-k soft decoding, with RMS matching so the scale stays right). The result looks like a mix of real token embeddings again.
2. **Write to memory:** those projected states become latent slots that are written into dedicated KV entries right after the start token and before the prompt, like a virtual prefix. Later loops attend to them and resolve the second hop.

No new weights are added ("Marlin adds zero architectural parameters"); the fine-tuned models learn to use the slots. An optional function overwrites the slots in place, so multi-hop memory doesn't grow with the number of hops.

## The claims

All self-reported in the README, zero-shot, greedy decoding, up to 2,048 tokens, thinking turned off.

| Claim | Number |
| --- | --- |
| Unseen two-hop accuracy, four looped models | 0.0% natively, 98.4 to 99.6% with Marlin (n=243) |
| Prefill passes on Dory 1.0-4B | 72 instead of 96 (25% fewer) |
| Marlin-4B (on Qwen3.5-4B), 6-exam average | 66.0%, versus 68.8% for Qwen3.5-9B and 78.0% for Gemma 4 12B |
| Marlin-4B size and speed | 2.6 GB at 4-bit; 114.9 tokens/s on an M4 Max |
| Marlin-4B-Dory, 6-exam average | 61.1% versus 51.8% for the base Dory 2.0-4B; MATH-500 from 21.4% to 70.0% |
| Marlin-9B | 62.1% GPQA Diamond, 90.8% HumanEval, 93.2% GSM8K |

## How it fits with what I already know

| Note | What it does to the KV cache |
| --- | --- |
| [OXIL](./oxil-kv-cache-persistence.md) | Quantises it and saves it to disk so a session can resume |
| [The 2KB token](./shared-cross-layer-kv-cache-2kb-token.md) | Compresses every layer's entries for a token into one shared code |
| Marlin | Adds a few extra entries before the prompt that act as working memory between loops |

Marlin's slots are a small, fixed number per prompt, so they add little memory; the bigger cost is the looping itself. The README reports 25% fewer prefill passes on Dory 1.0-4B, and the abstract says Marlin runs faster than a fixed 24-token chain of thought on short prompts.

## Read the benchmark table carefully

- Marlin-4B's MATH-500 score is 71.8% in the main table but 82.8% under a different grader (`math_verify`), so the grader moves the number by 11 points.
- Some rows use different settings, for example a token-budget variant for Dory and `math_verify` for one competitor.
- Marlin-4B is behind its larger 9B sibling and well behind Gemma 4 12B; the case for it is size and speed, not top scores.
- The README claims a comparison with the base Qwen3.5-4B but gives no numbers for it.
- Results come from the authors, and I didn't check the raw files in the repository.

## Trying it

The README gives `ollama run hf.co/SimeronAI/Marlin-4B --hidethinking`, a llama.cpp command (build 13368 or later) and a vLLM command, under Apache-2.0 for Marlin-4B and Marlin-9B. On my PC, the first test would be a small set of two-hop questions over ServiceNow-style data (CI to service to owning group), run on Marlin-4B and on plain Qwen3.5-4B with and without chain of thought, comparing accuracy, tokens and time.
