# Decision models: one forward pass, a choice with probabilities, under 100 ms

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

Most of what my ServiceNow ticket automation at Accenture decides is a choice from a list: which assignment group, which category, which priority, which known fix, and whether to hand off to a human. Today I use a generative LLM for that, which is slow, costs output tokens and returns text I have to parse. Baseten's decision models take the ticket as context, answer many such questions at once in one pass, and return a probability for every option in under 100 ms on one GPU. The probabilities give me a confidence threshold for routing to a human, and the design is a strong answer when an FDE interviewer asks how to make a triage step fast and cheap.

**Source:** [Inference engineering for decision models](https://www.baseten.co/blog/inference-engineering-for-decision-models/), Baseten blog, 23 December 2026. Read in full; the page has no separate conclusion section. Picked for the daily AI engineering reading list, 25 December 2026.

**Read first:** [tokens, IDs and decoding](../foundations/tokens-ids-and-decoding.md), [calibrated probabilities](../evals/calibrated-probabilities.md), [attention variants and mixture of experts](./attention-variants-and-moe.md), [inference speedups](./inference-speedups.md) (prefill vs decode), [quantisation methods](./quantisation-methods.md)

*Question this note answers: how do you serve a model that only has to pick an option, and why is it so much faster than generating text?*

## The idea in one paragraph

A **decision model** gets a request with a **state** (the context, which can include images) and a list of **questions**, each with a set of **options**. It picks an option for each question and returns a probability for every option. It is built on an LLM backbone, but inference is **prefill only**: no token-by-token decoding, so the answer comes straight out of one forward pass. All questions about the same state are answered in parallel. That, plus small sizes (2B to 31B), FP8 weights and one GPU per replica, puts latency under 100 ms, and 30 to 50 ms for the smallest. Uses named: model routing, web navigation and data labelling.

## Generative model vs decision model

| | Generative LLM | Decision model |
| --- | --- | --- |
| Output | Text, token by token | A chosen option and a probability for each option |
| Inference phases | Prefill, then decode | Prefill only |
| Several questions on one context | Usually one after another, or one long prompt | In parallel, in one request |
| Attention | Causal | Causal, plus some **block-bidirectional** layers |
| Prefix (KV) cache reuse across requests | Yes | **No**, because bidirectional layers mean the state's keys depend on the whole block; so no cached-token pricing |
| Typical size | Up to hundreds of billions | 2B to 31B, like embedding and reranking models |
| Latency target | Seconds | Under 100 ms |

## How Baseten makes them fast

| Technique | Detail |
| --- | --- |
| **Single forward pass** | The decision comes from prefill alone |
| **Bidirectional state, causal questions** | Attention inside the state block is bidirectional and the questions attend causally, so the state is processed **once per request** even with hundreds of questions. Usage is state tokens plus question tokens, not state tokens times question count |
| **Block-bidirectional layers** | bison-1 puts one after every five causal layers; groundhog-1 has 5 of its 30 layers block-bidirectional |
| **FP8** | Weights in FP8 keep each model on one chip even with long inputs |
| **Runtime** | Baseten Embedding Inference (BEI), the same runtime used for embedding models |
| **Small batches** | A single request of thousands of tokens can fill a GPU, so they don't rely on large batches |
| **Scale out, not across** | Many replicas behind a simple router and load balancer cut queue time. No model parallelism needed |
| **Fast cold starts** | Under 60 s even for the largest; elephant-1 averaged about 2 s for image and weights plus about 11 s runtime start, over 1,200 cold starts |

## The models (Baseten Base Labs)

| Model | Size | Based on |
| --- | --- | --- |
| bison-1 | 31B | Gemma 4 31B IT |
| mammoth-1 | 27B | Qwen3.5-27B |
| groundhog-1 | 26B total, 4B active (mixture of experts) | Gemma 4 26B A4B IT |
| elephant-1 | 9B | Qwen3.5-9B |
| joey-1 | 2B | Qwen3.5-2B |

Smaller models fit one H100; larger ones benefit from a B200's headroom. Baseten claims groundhog-1 runs like a dense model about a quarter of its size while keeping the quality of a dense model half its total size. Weights are on Hugging Face, and the models are offered as per-token APIs and dedicated deployments.

The worked example: a web agent buying two copies of a book sends a screenshot plus page text and asks which element to use next; the answer is "increase the quantity" with probability 0.984.

## How I'd use it for ticket triage

One request per ticket. State: the ticket's short description, description and the caller's department. Questions: assignment group (options: the 40 groups), category, priority 1 to 4, "is there a matching knowledge article?" (options: the top 5 retrieved articles plus "none"), and "needs a human?". One pass returns all five answers with probabilities; anything under a confidence threshold goes to a person. This is my own design, not the article's, and the threshold only means something if the probabilities are calibrated on my tickets.

## Limits of the evidence

- A vendor post about its own models and runtime; latency figures are Baseten's targets and measurements, with no head-to-head accuracy numbers against generative models or classifiers.
- No KV cache reuse means a long shared prefix (like a fixed system prompt) is paid for on every request.
- The options must be listed in the request, so open-ended answers still need a generative model.
- Returned probabilities aren't proven calibrated in the post; check them before using them as thresholds.

## What this means for an FDE

- Split agent steps into "pick from a list" and "write something". The first kind can often move to a decision model or classifier at a fraction of the latency and cost.
- Ask several questions about one context in one call instead of one LLM call per field.
- Use the option probabilities for routing to humans, after checking calibration on the client's data.
- Cost model changes: you pay state plus question tokens, with no output tokens and no cache discount.
- Size it like an embedding model: one GPU per replica, scale out with replicas, watch cold starts.

**Interview line:** "If a step only picks from known options, I don't need decoding. A decision model reads the context once with bidirectional attention, answers all the questions in one forward pass and returns a probability per option, so it runs under 100 ms on one GPU. For ticket triage that means group, category and priority in one call, with a confidence threshold for sending tickets to a human."

## Interview question

*Your ticket triage agent uses a large LLM for five classification fields and takes 4 seconds per ticket. How do you get it under 200 ms without losing accuracy?*

Answer outline: treat each field as a question with fixed options; send the ticket once as state with all five questions to a decision model or fine-tuned classifier; FP8 on one GPU, scaled with replicas; use option probabilities with a calibrated threshold to send uncertain tickets to a human or to the large LLM; measure accuracy on a labelled golden set against the current LLM before switching; keep the generative model only for writing the resolution note.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What does a decision model return? | A chosen option and a probability for each option, per question |
| Why is it fast? | Prefill only, no decoding, all questions in one pass |
| Why no prefix caching? | Bidirectional layers make the state's representation depend on the whole block |
| How is usage counted? | State tokens plus question tokens, not state times questions |
| What precision and hardware? | FP8, one H100 (or B200 for the larger models), no model parallelism |
| Latency target? | Under 100 ms; 30 to 50 ms for the smallest |
| Where does it fit an agent? | Routing, triage, choosing the next UI action, labelling |

## Sources

- [Inference engineering for decision models](https://www.baseten.co/blog/inference-engineering-for-decision-models/), Baseten blog, 23 December 2026. Model details and numbers are from the post; the ticket triage design is my own.
