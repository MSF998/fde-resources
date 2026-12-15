# Observability

Seeing what an AI app is doing in production, and running it reliably and affordably.

## Index

| Open | What it covers |
| --- | --- |
| [Notes](./notes.md) | OpenTelemetry, traces and spans, five layer monitoring, LangSmith |
| [AgentCore Observability](./agent-core-observability.md) | CloudWatch and OpenTelemetry example |
| [Cohort session 6](./applied-ai-06-productionization-and-gotchas.md) | Degradation, prompt caching, cost, production gotchas |

## Jump to: cohort session 6

- [Graceful degradation](./applied-ai-06-productionization-and-gotchas.md#graceful-degradation)
- [Prompt caching](./applied-ai-06-productionization-and-gotchas.md#prompt-caching)
- [Observability and cost attribution](./applied-ai-06-productionization-and-gotchas.md#observability-and-cost-attribution)
- [System design: natural language workflow engine (Agent Studio)](./applied-ai-06-productionization-and-gotchas.md#system-design-natural-language-workflow-engine-agent-studio)
- [Production gotchas (brainstorm)](./applied-ai-06-productionization-and-gotchas.md#production-gotchas-brainstorm)
- [Other notes from the close of the course](./applied-ai-06-productionization-and-gotchas.md#other-notes-from-the-close-of-the-course)
- [Interview questions](./applied-ai-06-productionization-and-gotchas.md#interview-questions)

## Check yourself

Answer from memory, then open the notes.

1. What are a session, a trace and a span?
2. Name the five monitoring layers, in the order you would check them.
3. How do offline and online evaluation differ?
4. Cost jumps but latency does not: which layer, and what do you compare?

## Related

- [Evals](../evals/): offline evaluation in LangSmith, and how you decide the system is good enough before and after release.

---

[Up one level](../README.md) · [Home](../../README.md)
