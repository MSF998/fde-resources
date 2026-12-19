# LoRA fine-tuning pitfalls: why a better perplexity can make a worse agent

**Source:** [Fine-Tuning a 35B Coding Model on 16 GB VRAM: Why v1 Regressed and What Actually Worked](https://varol.org/posts/fine-tuning-a-35b-coding-model-with-lora-on-16gb-gpu/), Ibrahim Varol, 16 December 2026. Found via The Daily Diff (tdd.cat), 17 December 2026.

**Read first:** [Open source and proprietary models](./notes.md#8-open-source-and-proprietary-models), [When to use RAG: if not retrieval, then what?](../rag/when-to-use-rag.md#step-3-if-not-retrieval-then-what), [Evals](../evals/evals.md)

Varol wanted a local coding agent so sensitive customer data would stay off cloud LLMs (a GDPR concern), with only one 16 GB consumer GPU. He trained a LoRA adapter for a 35B mixture-of-experts model twice. Version 1 improved held-out perplexity by 19.4% and still got worse at real agent tasks. Version 2 fixed the context length, the data mix and the chat template, and then cut a 4-file bugfix from 47.3 s to 31.4 s. The lesson: measure behaviour on live tasks, not perplexity.

## What LoRA is, in one paragraph

LoRA (low-rank adaptation) keeps the base model's weights frozen and trains a small add-on: for each target layer, two thin matrices `A` and `B` whose product `B @ A` is a small change to that layer's weights. Here the adapter added under 0.08% extra parameters, about 50 to 100 MB on disk. Rank `r` sets how thin the matrices are; alpha scales how strongly the change is applied.

## The setup

| Item | Value |
| --- | --- |
| GPU and RAM | One 16 GB NVIDIA RTX 5080, 32 GB system RAM |
| Model | Qwen4-35B-A3B: 35B mixture of experts, about 3B active parameters per token, Unsloth `UD-Q4_K_XL` quantisation (about 25 GB) |
| Serving | Strata engine, 170 to 270 tokens/s at 128K context, served on the LAN |
| Agent harness | OpenCode with skills, repo docs and MCP tools |
| Training | Unsloth |

**The split of effort.** The author frames the approach as about 80% skills, docs and tools, and 20% LoRA. Facts and tool boundaries live in live instructions that update with `git pull`. LoRA is only for workflow habits: tool discipline and recovering from errors.

## v1 vs v2

| | v1 | v2 |
| --- | --- | --- |
| Rank `r` / alpha | 16 / 16 | 32 / 32 |
| Training context | 3K tokens | 4K tokens |
| Learning rate, epochs | not stated | 4e-5, 1 epoch |
| Data | Mostly clean CLI sessions | 1,945 examples (2.79M tokens): CLI rollouts plus 117 recent multi-step IDE sessions |
| Started from | Base weights | Base weights again (not stacked on v1), so rollback stays simple |

## Why v1 regressed

v1 cut held-out perplexity by 19.4% with no category regressions, yet on live tasks it was slower than the base model (4-file bugfix 50.6 s vs 47.3 s, PR review 261 s vs 237 s) and it **missed a `CHANGES_REQUESTED` governance hold** in a PR review that the base model caught. Three causes:

1. **Context too short.** A 3K window clipped long debugging loops before the fix and the final verdict, so the model learned the start of tasks but not how they end.
2. **Data too narrow.** Mostly clean CLI runs: no messy IDE edits, no error recovery, no read-only review checks.
3. **Template drift.** Small mismatches in the `<think>` and `<tool_call>` tags between training and serving damaged tool-calling habits.

## What v2 changed

- **Data mix:** about 75% tool, edit and recovery trajectories, about 25% deep reviews and reasoning Q&A. Full `<think>` traces, multi-file patches and failure recoveries kept.
- **Exact template parity:** the training formatter was byte-checked against the engine's `chat_template.jinja`.
- **Data hygiene:** secrets, bearer tokens and identifiers stripped before tokenisation; token files moved over SSH with mode 0600; no conversation thread shared across train, validation and eval splits.
- **Memory tricks:** Unsloth's `offload_layers=28` kept peak VRAM flat at 11.5 GiB. Computing the validation loss over `lm_head` in chunks avoided building a full float32 `[seq_len, vocab_size]` tensor, which had caused out-of-memory errors.
- **Training:** 1 hour 50 minutes. Validation perplexity 4.11 to 3.43 at mid-epoch, 3.39 at the end.

## Results

| Test | Base | v1 | v2 |
| --- | --- | --- | --- |
| Held-out perplexity | baseline | -19.4% | -21.8% |
| Held-out top-1 accuracy | baseline | +2.17 pts | +2.52 pts |
| 4-file bugfix + 10 hidden tests | 47.3 s | 50.6 s | 31.4 s (-34%) |
| Safety guardrail suite (0 writes allowed) | not given | 3/3 in 62 s | 3/3 in 47 s |
| PR review (read-only) | 237 s, caught the hold | 261 s, missed the hold | 155 s, caught the hold plus a stale SHA and merge conflicts |
| Multi-step analytics | 187 s, 57 tool calls, 12.9K think tokens | 145 s, 36 tools, 10.8K | 120 s, 30 tools, 8.4K |

Look at the perplexity row: v1 and v2 differ by only 2.4 points, but on live tasks one is worse than base and the other clearly better.

## Shipping a 100 MB adapter instead of a 23 GB model

In the GGUF file layout used, all 130 LoRA target layers sit in the dense trunk file as `Q8_0` tensors (a float16 scale plus 32 int8 weights per block); the 4-bit experts are in a separate file. So a pure NumPy script can dequantise those 130 tensors, apply the inverse head permutations of the model's attention layout, add the scaled `B @ A`, and requantise. Results: no inference slowdown, maximum requantisation error 0.00125, untouched tensors byte-identical, about 30 s on a CPU. Teammates download 100 MB instead of the full model.

## Limits

Small, author-run evaluation: a handful of tasks, one model, one machine, no variance or repeated runs, all on the author's own codebase. The author also says LoRA cannot rescue a weak prompt harness, and should not hold customer data or fast-changing schemas.

## What this means for an FDE

1. **Exhaust the harness first.** Skills, docs, tools and guardrails give most of the gain and update instantly. Reach for fine-tuning only for behaviour the harness cannot fix, as in the [RAG decision steps](../rag/when-to-use-rag.md#step-3-if-not-retrieval-then-what).
2. **Never train on client secrets or identifiers.** Scrub before tokenising, and keep facts that change out of the weights.
3. **Match the chat template byte for byte** between the training formatter and the serving engine. Check it with a test, not by eye.
4. **Train on real multi-step traces that include failures and recoveries**, and long enough context to include how each task ends.
5. **Gate releases on live task evals**, including safety checks like "made zero writes" and "caught the governance hold". Perplexity is a sanity check, not a release metric.
6. **Retrain from base for each version** and ship adapters separately, so rollback is one file.

**Interview line:** "I treat fine-tuning as the last 20%. An adapter can improve perplexity and still miss a merge hold in a real review, so I gate on live, multi-step evals, keep the chat template identical between training and serving, and keep client data and fast-changing facts out of the weights."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What does LoRA train? | Small low-rank matrices added to frozen layers, here under 0.08% extra parameters |
| Why did v1 regress despite better perplexity? | 3K context clipped task endings, data lacked recoveries and reviews, and the chat template drifted |
| What is template drift? | Training text formatted differently from what the serving engine sends, such as different tool-call tags |
| How did a 35B model train on 16 GB? | A quantised MoE base, layer offloading to keep VRAM at 11.5 GiB, and chunked validation loss |
| Why retrain from base each time? | Rollback stays simple and errors do not stack |
| What should LoRA not hold? | Customer data and fast-changing facts; those belong in docs, tools or retrieval |

## Sources and changes

- **From the article:** everything above unless marked.
- **Added by me:** the one-paragraph LoRA explanation, the observation on the perplexity row, the FDE section and the interview line. I described the "inverse Gated DeltaNet head permutations" step in plainer words.

---

[Foundations](./README.md) · [Home](../../README.md)
