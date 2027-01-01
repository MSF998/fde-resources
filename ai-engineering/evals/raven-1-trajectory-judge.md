# raven-1: judging million-token agent trajectories cheaply

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

My ServiceNow ticket-resolution agents and EricaAgent produce long traces: every KB search, CMDB lookup, tool result and retry. Today I'd score only a sample of them with an LLM judge, because judging every run with a frontier model is too expensive, and a long trace has to be cut down before it fits. raven-1 is LangChain's answer to both problems: a tiny model picks the parts of the trace that matter, and a trimmed decision model answers yes or no questions about them, with pointers back to the evidence. It shows a pattern I can copy for a client ("score every resolved ticket, not 5% of them") and a cost argument I can redo by hand in an FDE interview.

**Source:** [How we built raven-1 to evaluate million-token agent trajectories](https://www.langchain.com/blog/how-we-built-raven-1-million-token-trajectories), Nick Hollon and Eugene Yurtsev, LangChain Labs, 16 December 2026. Read in full from a stored copy dated 31 December 2026. **The charts and diagrams are images and did not load as data**, so only their captions and the numbers in the text are used here. Picked for the daily AI engineering reading list, 1 January 2027.

**Read first:** [evals FAQ](./evals-faq.md) (binary judges), [classifier metrics](./classifier-metrics.md) (what "77.3" and "74.8% of evidence matched" mean), [real-session evals](./real-session-evals.md). Later, in phase 13: [decision models](../inference/decision-models.md), the kind of model raven-1's second step is, and [attention variants and mixture of experts](../inference/attention-variants-and-moe.md) for the pruning.

*Question this note answers: how do you run an LLM judge over every long agent trace without truncating it or paying frontier prices?*

## The three problems it targets

1. **Length:** traces run to hundreds of thousands or millions of tokens. Truncating or summarising can throw away the one step that went wrong.
2. **Interpretability:** a verdict is only useful with the evidence behind it.
3. **Volume:** a frontier model over every trace costs too much, so teams sample.

## How it works: two steps

| Step | Model | What it does |
| --- | --- | --- |
| 1. Projection | A 70M-parameter model | Reads the whole trace in 128-token chunks and scores each chunk against the eval questions. A fixed algorithm then keeps the top chunks, in their original order, until the decision model's context is full. Example in the post: 23,300 tokens cut to 1,400. |
| 2. Decision | Qwen3.6-35B-A3B (mixture of experts) with 8 of its 40 layers removed | Answers the questions. It uses 4 routed experts per token for trace tokens and 8 for question tokens, and reuses the trace's KV cache across every question in a request. |

It returns excerpts with JSONPath-style pointers into the original chat history, which LangSmith uses to highlight the cited parts.

**Rejected alternatives:** plain rule-based preprocessing, and a fine-tuned 0.8B model that writes JSON extraction programs. Both had to decide what to keep without reading the trace first.

**Training data:** 385,200 question and answer pairs: 83% from agent traces in NVIDIA's public Open-SWE-Traces and Nemotron-SFT-Agentic-v4 datasets, 13% synthetic questions about documents, 4% public classification data.

## The claims

All from LangChain's own internal benchmark: six internal agents, 23,767 question and answer pairs, median trace 72k tokens (5th percentile 16k, 95th percentile 1.6 million). Scores are macro-averaged over 27 questions. Competitor costs are modelled from list prices.

| System | Score | Cost per 1,000 traces |
| --- | --- | --- |
| raven-1 | 77.3 | $1.14 |
| A frontier Claude model | 85.3 | $497 |
| Jev 1.14 (standard) | 4.9 points below raven-1 | about the same |
| Liquid d1.3-ultra | 1.0 point above raven-1 overall | not given in the text |

- Evidence: 74.8% of returned evidence spans matched the reference evidence.
- On traces over one million tokens, raven-1 beat Liquid; only long-context Jev 1.14 and the frontier model scored higher, at much higher cost.
- The post says no configuration tested scored higher at the same or lower cost.

**My arithmetic on their headline:** 77.3 / 85.3 = 0.906, so "90% of the accuracy" holds. $497 / $1.14 = 436, so "450x cheaper" is a little generous on the rounded numbers shown.

## The cost reasoning, redone by hand

The post works backwards from a price target. This is a good interview exercise because every step is checkable:

1. Target: $0.04 per million input tokens on a GPU that costs $4 an hour.
2. $4 an hour buys 100 million tokens at that price, so the GPU must process 100,000,000 / 3,600 ≈ **28,000 tokens a second** of billed time.
3. The GPU sustains 400 TFLOP/s. Allow it to be busy 50% of the time: 200 TFLOP/s of useful work.
4. A 10,000-token input then gets 10,000 / 28,000 ≈ 0.36 s, so 0.36 × 200 ≈ **72 TFLOP** per input.
5. A dense 27B model needs about seven times that. The pruned 35B-A3B needs about 46 TFLOP, so it fits.

The authors call these back-of-the-envelope estimates, not measured throughput. It runs on Modal, with memory snapshots to cut start-up time, and the target they optimise is cost per completed evaluation.

**Launch price:** $0.00075 per request plus $0.0025 per million input tokens, with only 20% of tokens above 200k billed.

## What to be careful about

- Internal benchmark, six agents, no public dataset. Competitor costs are modelled, not measured.
- About a quarter of evidence spans don't match the reference, so a reviewer should still open the trace for anything that matters.
- The projection step decides what the judge sees. A failure hidden in a chunk it ranks low is invisible to step 2. That is the same risk as truncation, only smarter.
- No weights or source code linked; access is through LangSmith and OpenRouter.
- No limitations section in the post.

## What this means for an FDE

- **Split a judge into "find" and "decide".** For a ticket agent: a cheap pass picks the steps that touched the resolution (KB article chosen, CMDB record read, the final note), then a judge answers narrow yes or no questions on those steps.
- **Ask for evidence pointers, not just a verdict.** A ServiceNow reviewer should be able to click from "resolution not grounded in a KB article" to the exact tool call.
- **Price judging per 1,000 runs** alongside the agent itself. At $1.14 per 1,000, scoring every ticket costs almost nothing; at $497 per 1,000 you end up sampling.
- **Reuse the shared prefix.** Many questions over the same trace should share one cached read of it, just as prompt caching does for agents.

## Quick self-check

1. Why does truncating a long trace make a judge less trustworthy, and how does raven-1's projection step try to avoid that?
2. Redo the 28,000 tokens a second figure from the $4 an hour GPU and the $0.04 per million token target.
3. raven-1 scores 77.3 and the frontier model 85.3. When would you still pay for the frontier judge?
4. Design the two steps for judging EricaAgent runs: what does the cheap pass look for, and which yes or no questions does the judge answer?
