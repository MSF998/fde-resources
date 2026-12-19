# How an inference engine works: lessons from mini-infer

**Source:** [mini-infer](https://github.com/shenli/mini-infer), Shen Li (GitHub, Apache-2.0), README read in December 2026. Found via The Daily Diff (tdd.cat), 18 December 2026.

**Read first:** [The generation loop](../foundations/notes.md#the-generation-loop), [Transformers: inside one block](../foundations/transformers.md#4-inside-one-block), [Prompt caching](../observability/applied-ai-06-productionization-and-gotchas.md#prompt-caching)

vLLM and SGLang are the engines behind most self-hosted LLMs, but their code is too large to learn from directly. mini-infer is a teaching engine that builds one from first principles: a single-GPU engine for dense Qwen3 models in PyTorch, grown step by step from a plain generation loop to the tricks real engines use. It comes with 25 chapters, an illustrated story and 12 labs that run on CPU without downloading a model. Its headline result: the same workload went from 222 to 2,815 output tokens per second, a 12.65× gain, purely from engine techniques.

## Three ideas everything else builds on

- **Prefill and decode.** Prefill reads the whole prompt once and produces the first output token. Each decode step then feeds the last token back in to get the next one. Prefill is one big parallel pass; decode is many small sequential steps.
- **KV cache.** Attention saves a key and a value for every position it has read, so later steps reuse them instead of recomputing. In the README's lab example, caching cut the positions the model processes from 12 to 5.
- **The engine loop.** Each turn has three parts: a **scheduler** picks the work, a **runner** executes the model and reads and writes the cache, and the **engine** samples tokens and updates or frees requests.

```mermaid
flowchart LR
    Q[Request queue] --> S[Scheduler: which requests, how many tokens]
    S --> R[Model runner: forward pass]
    R <--> KV[(KV cache)]
    R --> E[Engine: sample tokens]
    E -->|request not finished| S
    E -->|finished| F[Free its cache slots]
```

## The milestones, in the order you build them

| Milestone | Technique | The problem it solves |
| --- | --- | --- |
| M0 to M1 | Qwen3 in PyTorch, grouped-query attention, sampling | A working model and generation loop |
| M2 | KV caching | Stop recomputing earlier tokens on every step |
| M3 | Continuous batching | Admit a new request as soon as a place opens in a running batch, instead of waiting for the whole batch to finish |
| M4 to M5 | Paged KV storage and FlashInfer kernels | Map each token to any free memory slot, so memory is not reserved for the longest possible reply; the kernels read the scattered slots through that map |
| M6 | Packed prefill | Put prompts of different lengths side by side with offsets, instead of padding every prompt to the longest |
| M7 | Radix prefix caching | Find shared token prefixes in a tree, so requests with the same opening instructions reuse the history already computed |
| M8 to M9 | Chunked prefill and mixed batching | Split a long prompt into pieces that run alongside ongoing decode steps, so one long prompt does not freeze everyone else |
| M10 | Batched cache writes and CUDA Graph replay | Update many requests' cache slots together, and replay a recorded sequence of GPU operations when the decode batch size matches |

## The numbers

Measured on an RTX 4070 Ti SUPER with Qwen3-0.6B. Workload: 16 identical prompts, each 128 input and 128 output tokens, median of five warmed BF16 runs.

| Measurement | Result |
| --- | --- |
| Uncached generation to CUDA Graph replay | 222 to 2,815 output tokens/s (12.65×); the batch took 0.73 s instead of 9.21 s |
| Contiguous KV vs paged KV | 1,557 vs 887 tokens/s: paging alone made it slower |
| Paged KV with batched writes | 1,711 tokens/s |
| Batched writes plus graph replay | 3.17× the throughput of plain paged execution |
| Refilling a padded batch as requests finish (8 requests, 4 at a time) | Mean time to first token from 525 ms to 254 ms |

Two honest details from the README are worth remembering:

- **Paging costs speed before it pays off.** Its value is memory flexibility (more requests fit), and you need batched writes and graph replay to win the speed back.
- **Cached and uncached runs chose a different token at output token 51.** So the speed comparison is not a comparison of identical answers. Small numeric differences change greedy decoding.

## How to use it

- Setup uses Python 3.12, uv and Make, for example `make CUDA=0 sync`, then `uv run --frozen python -m scripts.lab 2`.
- Labs ask you to predict the work first and then check it. Lab 2 is called "Count work before timing it": predict how many token positions the model processes, then compare with a full pass.
- Key code: `mini_infer/scheduler/scheduler.py` and `mini_infer/model_runner.py`. The README also links architecture notes, interactive diagrams and tensor-shape docs, plus outside write-ups on vLLM internals.

## Limits

It is a teaching engine: one device, no network service, no preemption (pausing a request to free memory) and no multi-GPU execution. Benchmarks use a small model and one fixed workload.

## What this means for an FDE

1. **Know which knob fixes which metric.** Continuous batching and chunked prefill help time to first token under load; paged KV raises how many users fit; CUDA graphs and batched writes raise tokens per second.
2. **Design prompts for prefix caching.** Put the long, unchanging system prompt and tool definitions first and identical across requests, so radix or provider prefix caching can reuse them.
3. **Separate prefill and decode in latency budgets.** Long RAG contexts make prefill (time to first token) the bottleneck; long answers make decode the bottleneck.
4. **Expect tiny output differences between engine settings.** When you change batching or caching, rerun your evals rather than assuming identical outputs.
5. **Use it as interview prep.** Being able to sketch the scheduler, runner, KV cache loop is a strong answer to "how would you serve this model yourself?"

**Interview line:** "An inference engine is a loop of scheduler, model runner and KV cache. Throughput comes from keeping the GPU full with continuous batching, paged KV and prefix reuse, and latency comes from not letting one long prefill block everyone's decode steps."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is the difference between prefill and decode? | Prefill reads the whole prompt in one pass and gives the first token; decode produces one token per step |
| What does continuous batching change? | New requests join as soon as a slot frees, instead of waiting for the batch to finish |
| Why page the KV cache? | Tokens go to any free slot, so memory is not reserved per request for the worst case |
| What does radix prefix caching reuse? | The computed history of shared prompt prefixes, such as a common system prompt |
| Why chunk prefill? | So a long prompt runs in pieces alongside decodes and does not stall other users |
| Was paging faster on its own? | No: 887 vs 1,557 tokens/s; batched writes and graph replay won the speed back |

## Sources and changes

- **From the article:** everything above unless marked (the README of the repo).
- **Added by me:** the "problem it solves" wording for M0 to M2, the diagram, the FDE section and the interview line. The note on preemption's meaning is mine.

---

[AI engineering](../README.md) · [Home](../../README.md)
