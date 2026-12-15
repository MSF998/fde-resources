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
- Collect example inputs with expected outputs, including hard and hostile ones. This is the first [eval set](./evals-observability/applied-ai-05-evals-safety-and-agentic-systems.md#why-evals).

## 3. Pick the simplest shape that can work

Move down the table only when the row above fails your evals.

| Shape | Use when | Price you pay |
| --- | --- | --- |
| One model call | The input holds everything needed | Little |
| Model call with retrieval (RAG) | Answers depend on your documents | An ingestion pipeline and a search store |
| Fixed workflow of calls and tools | The steps are known in advance | More latency and calls |
| [Agent](./agents/applied-ai-03-building-agents.md#what-an-agent-is) (model chooses the steps) | The path cannot be written in advance | Unpredictable cost, harder to test |
| [Multi-agent](./agents/applied-ai-04-memory-and-multi-agent.md#multi-agent-systems) | Separate contexts or parallel specialists clearly help | Coordination and much higher cost |

## 4. Design the data and context

The model only knows its training data and what you put in front of it.

- **Sources:** what goes in, who owns it, how it is updated and deleted.
- **Retrieval:** chunking, keyword plus vector ([hybrid search](./rag/applied-ai-02-tool-use-and-rag.md#hybrid-search-and-reciprocal-rank-fusion)), re-ranking.
- **Access control:** filter by permission at retrieval, so restricted data never reaches the model.
- **Memory:** what persists across turns and sessions, and how you [keep the context small](./agents/applied-ai-04-memory-and-multi-agent.md#managing-the-context-window).

## 5. Break it into components and decide each one

Split the system as you would any other, one clear responsibility per box. A common set: API, queue, orchestrator, retriever, model gateway, tools, state store, guardrails, tracing.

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
| Provider outage or rate limit | [Fallback models](./evals-observability/applied-ai-06-productionization-and-gotchas.md#graceful-degradation), capped retries with jitter, queue |
| Runaway agent | Limits on turns, time, tokens and cost, plus a circuit breaker |
| Repeated side effects | Idempotency keys, saved progress |
| Harmful action | Human approval for anything irreversible |

Put hard limits in code. A prompt is a request, not a guarantee.

## 8. Evaluate, observe, improve

- **Before release:** run the eval set on every prompt, model or retrieval change ([regression harness](./evals-observability/applied-ai-05-evals-safety-and-agentic-systems.md#regression-harness)).
- **In production:** [trace every call](./evals-observability/applied-ai-06-productionization-and-gotchas.md#observability-and-cost-attribution) with inputs, outputs, tokens, latency and cost.
- **Feedback:** turn bad traces and user corrections into new eval cases.
- **Rollout:** shadow or suggest-only first, then give more autonomy as the scores earn it.

## Check the design

- Can you say why this shape and not a simpler one?
- Does each component have one clear responsibility?
- Is there a number for quality, latency and cost?
- What happens when the model is wrong, slow or unavailable?
- Is there a single point of failure?

**Interview line:** "I start with requirements and the cost of a wrong answer, define how I will measure quality, choose the simplest shape that passes, design what goes into the context, size it in model calls and tokens, then plan for failure and keep evaluating in production."

## Practise on worked designs

| Design | What it teaches |
| --- | --- |
| [RAG over 10 million documents](./rag/applied-ai-02-tool-use-and-rag.md#system-design-rag-over-10-million-documents) | Sizing, retrieval, ingestion |
| [Fact-checking agent](./prompting/applied-ai-01-prompting-llms-reliably.md#worked-system-design-fact-checking-agent) | Async processing, voting, idempotency |
| [Agentic code reviewer](./evals-observability/applied-ai-05-evals-safety-and-agentic-systems.md#system-design-agentic-code-reviewer) | Context building, ordering, capacity |
| [Incident auto-remediation](./agents/applied-ai-04-memory-and-multi-agent.md#system-design-incident-auto-remediation) | Priorities, human approval, resilience |
| [Natural language workflow engine](./evals-observability/applied-ai-06-productionization-and-gotchas.md#system-design-natural-language-workflow-engine-agent-studio) | Checkpointing, tool connectors, cost |

---

[AI Engineering](./README.md) · [Home](../README.md)
