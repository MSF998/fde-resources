# How to approach AI system design

A guide for design interviews and real builds. It keeps the shape of [the general approach](../system-design/arpit-bhayani-for-beginners/01-approach.md#1-what-system-design-is-and-how-to-approach-it) (requirements, components, decisions per component, then check the design) and adds what changes when a model sits inside the system.

## What is different about AI systems

| General system | AI system |
| --- | --- |
| Same input, same output | Output varies, so quality is measured, not assumed |
| Tests pass or fail | Evals give a score against a bar |
| Bottleneck is often the database | Often the model: latency, rate limits and cost |
| Errors are loud | Errors can be fluent and confident |
| Input is data | Input can also be instructions (prompt injection) |

Everything from general system design still applies: storage, scaling, queues, fault tolerance.

## The approach

```mermaid
flowchart LR
    A[1. Requirements] --> B[2. Define good] --> C[3. Simplest shape] --> D[4. Data and context]
    D --> E[5. Components] --> F[6. Numbers] --> G[7. Failures] --> H[8. Evals and monitoring]
    H -.->|improve| C
```

## 1. Understand the problem

- Who uses it, and what decision or action does the output drive?
- **What does a wrong answer cost?** This drives most later choices.
- Latency: is someone waiting, or can it run in the background?
- Volume, peak load and budget per request.
- What data exists, how fresh must it be, and who may see it?
- How much may it do on its own: suggest, act with approval, or act?
- **Does it need a model at all?** If rules or a query solve it, use those.

## 2. Define "good" before designing

- Name the quality measure (accuracy, groundedness, task completion) and the bar to ship.
- Collect example inputs with expected outputs, including hard and hostile ones. This is the first [eval set](./evals/evals.md#build-the-eval-set).

## 3. Pick the simplest shape that can work

Move down the table only when the row above fails your evals.

| Shape | Use when | Price you pay |
| --- | --- | --- |
| One model call | The input holds everything needed | Little |
| Model call with retrieval (RAG) | Answers depend on your documents | An ingestion pipeline and a search store |
| Fixed workflow of calls and tools | The steps are known in advance | More latency and calls |
| [Agent](./agents/applied-ai-03-building-agents.md#what-an-agent-is) (model chooses the steps) | The path cannot be written in advance | Unpredictable cost, harder to test |
| [Multi-agent](./agents/applied-ai-04-memory-and-multi-agent.md#multi-agent-systems) | Separate contexts or parallel specialists clearly help | Coordination and much higher cost |

```mermaid
flowchart TD
    S[Start] --> R{Do rules or a query solve it?}
    R -->|yes| NM[No model needed]
    R -->|no| P{Does one call with the input solve it?}
    P -->|yes| ONE[One model call]
    P -->|no| D{Does it need your documents?}
    D -->|yes| RAG[Add retrieval]
    D -->|no| ST{Are the steps known in advance?}
    RAG --> ST
    ST -->|yes| WF[Fixed workflow]
    ST -->|no| AG{Does a single agent fail the evals?}
    AG -->|no| AGENT[Single agent]
    AG -->|yes| MA[Multi-agent]
```

"Solve it" always means "passes the evals from step 2". Without evals you are guessing which row you are on.

## 4. Design the data and context

The model only knows its training data and what you put in front of it.

- **Sources:** what goes in, who owns it, how it is updated and deleted.
- **Retrieval:** chunking, keyword plus vector ([hybrid search](./rag/applied-ai-02-tool-use-and-rag.md#hybrid-search-and-reciprocal-rank-fusion)), re-ranking.
- **Access control:** filter by permission at retrieval, so restricted data never reaches the model.
- **Memory:** what persists across turns and sessions, and how you [keep the context small](./agents/applied-ai-04-memory-and-multi-agent.md#managing-the-context-window).
- **Freshness:** decide how stale an answer may be. Re-index on change (events) or on a schedule, store a version or timestamp with each chunk, and delete chunks when the source is deleted, or the model will quote a document that no longer exists.
- **Many customers (multi-tenant):** put the tenant id on every chunk and every cache key, and filter on it at query time. One shared index with filters is cheapest. A separate index per tenant isolates better and costs more, so use it when contracts or regulation demand it. Never share a cache or memory across tenants.

## 5. Break it into components and decide each one

Split the system as you would any other, one clear responsibility per box. A common set: API, queue, orchestrator, retriever, model gateway, tools, state store, guardrails, tracing.

```mermaid
flowchart LR
    U[Client] --> API[API and auth]
    API -->|waiting user| ORC[Orchestrator]
    API -->|background| Q[(Queue)] --> W[Workers] --> ORC
    ORC --> CTX[Context builder]
    CTX --> RET[Retriever] --> IDX[(Search index)]
    CTX --> MEM[(State and memory)]
    ORC --> GW[Model gateway]
    GW --> M1[Small model]
    GW --> M2[Large model]
    ORC --> T[Tools and actions]
    ORC --> G[Guardrails in and out]
    ORC -.-> TR[Tracing and evals]
```

Read it left to right: the API decides whether the user waits or the work goes to a queue, the orchestrator builds the context and calls the model through one gateway (routing, retries, limits, cost), tools do the side effects, guardrails check both directions, and every step is traced.

For every component that calls a model, decide:

| Decision | Questions |
| --- | --- |
| Model | Smallest one that passes the evals? A fallback? |
| Context | What goes in, what stays out, what can be cached? |
| Output | Structured format? How is it validated? |
| Tools | Which actions, with [what schema](./rag/applied-ai-02-tool-use-and-rag.md#tool-schema-design)? Reversible or not? |
| State | Can it [checkpoint and resume](./agents/applied-ai-03-building-agents.md#checkpoint-and-resume)? |
| Sync or async | Stream to a waiting user, or queue it? |
| Guardrails and humans | What is checked before and after? Who [approves](./agents/applied-ai-03-building-agents.md#human-in-the-loop-hitl)? |

## 6. Do the numbers

| Number | How |
| --- | --- |
| Model calls per second | Requests per second × calls per request (use the peak) |
| Concurrent requests | Requests per second × seconds per request |
| Daily cost | Calls per day × (input tokens × input price + output tokens × output price) |
| Latency | Add the sequential calls; parallel calls count once |
| Storage | Vectors: chunks × dimensions × 4 bytes, plus index overhead |

**Example:** 10,000 support tickets a day, 3 calls each, 4,000 input and 500 output tokens per call.

- Average 0.12 tickets per second. At a 5x peak, about 0.6, so about 2 model calls per second.
- At 10 seconds per ticket, about 6 tickets in flight at peak.
- 120M input and 15M output tokens a day. At an assumed $3 and $15 per million, that is $585 a day, about 6 cents a ticket.

The first limit you usually hit is the provider's rate limit, so check it early.

## 7. Plan for failure

| Failure | Defence |
| --- | --- |
| Confident wrong answer | Ground in sources, cite them, allow "I don't know" |
| [Prompt injection](./prompting/applied-ai-01-prompting-llms-reliably.md#prompt-injection) | Treat retrieved and user text as data, least-privilege tools, checks at the action |
| Data leak | Permission filtering before retrieval results reach the model |
| Provider outage or rate limit | [Fallback models](./observability/applied-ai-06-productionization-and-gotchas.md#graceful-degradation), capped retries with jitter, queue |
| Runaway agent | Limits on turns, time, tokens and cost, plus a circuit breaker |
| Repeated side effects | Idempotency keys, saved progress |
| Harmful action | Human approval for anything irreversible |

Put hard limits in code. A prompt is a request, not a guarantee.

**Guardrails work in layers**, because no single check catches everything:

| Layer | Checks |
| --- | --- |
| Input | Size limits, authentication, rate limits, detect obvious injection and unsupported requests |
| Context | Permission filter on retrieval, strip or mark untrusted text |
| Model call | Clear instructions, structured output, least-privilege tools |
| Output | Schema validation, groundedness or citation check, policy and PII filters |
| Action | Allow-list of actions, limits on amounts and scope, human approval for irreversible ones |

## 8. Evaluate, observe, improve

- **Before release:** run the eval set on every prompt, model or retrieval change ([regression harness](./evals/evals.md#regression-harness)).
- **In production:** [trace every call](./observability/applied-ai-06-productionization-and-gotchas.md#observability-and-cost-attribution) with inputs, outputs, tokens, latency and cost.
- **Feedback:** turn bad traces and user corrections into new eval cases.
- **Rollout:** shadow or suggest-only first, then give more autonomy as the scores earn it.

## Levers: cost, latency and quality

Measure first, change one thing, re-run the evals. Work down each list in order, since the early items are cheap.

| Goal | Levers |
| --- | --- |
| **Lower cost** | Send less (trim context, fewer retrieved chunks) · cap output tokens · put the stable part of the prompt first so prompt caching applies · route easy requests to a small model · cache whole answers to repeated questions · use a batch interface for non-urgent work |
| **Lower latency** | Stream the answer · run independent calls in parallel · use a smaller model · shorten the output · remove sequential steps · precompute what you can at ingestion |
| **Better quality** | Better retrieval (hybrid search, re-ranking, chunk size) · clearer instructions and examples · structured output with validation · split a hard step into two simple calls · bigger model only for the hard step · sample several answers and vote, when the cost is worth it |

Most of these trade against each other: voting and re-ranking raise quality and cost, a small model lowers cost and may lower quality. The evals tell you which trade is acceptable.

## Check the design

- Can you say why this shape and not a simpler one?
- Does each component have one clear responsibility?
- Is there a number for quality, latency and cost?
- What happens when the model is wrong, slow or unavailable?
- Is there a single point of failure?

**Interview line:** "I start with requirements and the cost of a wrong answer, define how I will measure quality, choose the simplest shape that passes, design what goes into the context, size it in model calls and tokens, then plan for failure and keep evaluating in production."

## Worked example: support-ticket assistant

**Prompt:** "Design an assistant that helps support agents answer tickets."

1. **Requirements.** Drafts a reply for a human agent, who sends it. A wrong answer costs a refund or an angry customer, so a human stays in the loop. 10,000 tickets a day, answer within about 15 seconds. Knowledge is the help centre and past tickets, refreshed daily. Customers must not see each other's data.
2. **Good.** At least 90% of drafts accepted with no or small edits, and every claim cites a source article. Eval set: 300 past tickets with the reply the agent actually sent, plus hostile ones (injection in the ticket text, questions with no answer).
3. **Shape.** Retrieval plus a fixed workflow: classify, retrieve, draft, check. No agent, since the steps are known. Revisit only if evals fail on multi-step tickets.
4. **Data.** Help articles and resolved tickets, chunked, hybrid search, re-ranked. Index refreshed nightly, chunks carry a version. Tenant id and product filter applied at retrieval.
5. **Components.** API, queue (tickets arrive in bursts), workers, retriever, gateway with a small model for classification and a larger one for drafting, validator, agent UI with the cited sources, tracing.
6. **Numbers.** The ticket sum above: about 2 model calls per second at peak, about 6 tickets in flight, about $585 a day. Cheapest win: the classify call goes to a small model.
7. **Failure.** No relevant article found: say so and hand the ticket over untouched. Model unavailable: fall back to a second model, then to the plain queue. Injection in the ticket: ticket text is data, the drafter has no tools, so there is nothing to abuse.
8. **Evals and rollout.** Run the eval set on every change. Start in shadow mode (drafts hidden, compared with what agents wrote), then suggest-only, and add auto-reply for the safest categories only once the scores hold.

**Say out loud:** why not an agent, what a wrong answer costs, and how you will know it works.

## Interview questions

| Question | Short answer |
| --- | --- |
| How do you decide between RAG, fine-tuning and a bigger prompt? | Start with prompt, add RAG when answers depend on your changing documents, fine-tune only for style or format that prompts cannot get, and only after evals show the gap |
| How do you know the system works? | An eval set of real and hostile cases with a score and a bar, run on every change, plus production tracing and feedback turned into new cases |
| The model is too slow. What do you do? | Stream, parallelise independent calls, cut sequential steps, use a smaller model for easy steps, shorten the output |
| It is too expensive. | Measure tokens per step, trim context, cache the stable prefix and repeated answers, route to a small model, batch non-urgent work |
| How do you reduce hallucinations? | Ground in retrieved sources, require citations, allow "I don't know", validate output, escalate low-confidence answers to a human |
| How do you handle prompt injection? | Treat retrieved and user text as data, give tools least privilege, check at the action, require approval for irreversible steps |
| How do you stop one customer seeing another's data? | Permission and tenant filters at retrieval and on cache keys, so restricted data never reaches the model |
| When do you use an agent? | When the path cannot be written in advance. Otherwise a fixed workflow is cheaper and easier to test |
| What if the provider has an outage or rate limit? | Fallback model, capped retries with jitter, queue and degrade gracefully |
| How do you keep the agent from running away? | Limits on turns, time, tokens and cost in code, plus a circuit breaker |
| How do you roll it out safely? | Shadow mode, then suggest-only, then limited autonomy as the scores earn it |
| How do you keep the knowledge fresh? | Re-index on change or schedule, version chunks, delete with the source |

**Follow-ups interviewers like:** "What if volume is 100 times higher?" (queue, rate limits, smaller models, caching) · "What if the quality drops after a model upgrade?" (the regression eval set) · "Where would a human sit in this?" · "What is your biggest risk?" (say it, and say the control).

**Common traps:** jumping to an agent, no way to measure quality, ignoring cost until the end, trusting the prompt to enforce security, and forgetting that retrieved text can contain instructions.

## See a whole system built up

[Production architecture in layers](./production-architecture-layers.md) adds authentication, limits, router, guardrails, ingestion, tools, memory and observability one layer at a time. [Production concepts at scale](./production-concepts-at-scale.md) covers what changes with a real database: agentic RAG, table cards, a semantic layer, caching and intent routing.

## Practise on worked designs

| Design | What it teaches |
| --- | --- |
| [RAG over 10 million documents](./rag/applied-ai-02-tool-use-and-rag.md#system-design-rag-over-10-million-documents) | Sizing, retrieval, ingestion |
| [Fact-checking agent](./evals/worked-designs.md#system-design-fact-checking-agent) | Async processing, voting, idempotency |
| [Agentic code reviewer](./evals/worked-designs.md#system-design-agentic-code-reviewer) | Context building, ordering, capacity |
| [Incident auto-remediation](./evals/worked-designs.md#system-design-incident-auto-remediation) | Priorities, human approval, resilience |
| [Natural language workflow engine](./observability/applied-ai-06-productionization-and-gotchas.md#system-design-natural-language-workflow-engine-agent-studio) | Checkpointing, tool connectors, cost |

## Notes

- Checked: the ticket arithmetic (0.12 per second, 5x peak, 120M and 15M tokens, $585 a day) and the vector size rule (chunks × dimensions × 4 bytes, for 32-bit floats) are correct. All relative links and section anchors resolve.
- Prices are an assumption, so replace them with the current price list before you quote a cost.
- Added beyond the earlier version: shape decision flow, reference architecture, freshness and multi-tenant points, guardrail layers, levers, an inline worked example and interview questions.

---

[AI Engineering](./README.md) · [Home](../README.md) · [Tree](learning-tree.md)
