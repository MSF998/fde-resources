# Observability

Seeing what an AI app is doing in production, and running it reliably and affordably.

## Index

| Open | What it covers |
| --- | --- |
| [Notes](./notes.md) | OpenTelemetry, traces and spans, five layer monitoring, diagnosing by layer, the default LangSmith dashboard and its limits, building derived charts, a practice project |
| [Tracking every LLM request](./tracking-every-llm-request.md) | Request, trace and conversation ids, the OpenTelemetry GenAI attributes, cost per request, sampling and redaction |
| [AgentCore Observability](./agent-core-observability.md) | CloudWatch and OpenTelemetry example |
| [Deploy an agent with AgentCore](../cloud/amazon-bedrock/deploy-an-agent-with-agentcore.md) | Get something deployed first, plus the log, span, trace and metric vocabulary |
| [Cohort session 6](../production/applied-ai-06-productionization-and-gotchas.md) | Now in [Production](../production/): degradation, prompt caching, cost, production gotchas |
| [Self-hosting observability](./self-hosting-observability.md) | What you must know to run your own trace store |
| [Self-hosted Langfuse](./self-hosted-langfuse.md) | An audit trail for every prompt on your own server |

## Jump to: notes

- [Diagnose by layer](./notes.md#diagnose-by-layer)
- [The default LangSmith dashboard and its limits](./notes.md#the-default-langsmith-dashboard-and-its-limits)
- [Worked diagnoses](./notes.md#worked-diagnoses)
- [Metric catalogue by layer](./notes.md#metric-catalogue-by-layer)
- [Building a derived chart in LangSmith](./notes.md#building-a-derived-chart-in-langsmith)
- [Practice project: the distributor agent](./notes.md#practice-project-the-distributor-agent)

## Jump to: cohort session 6

- [Graceful degradation](../production/applied-ai-06-productionization-and-gotchas.md#graceful-degradation)
- [Prompt caching](../production/applied-ai-06-productionization-and-gotchas.md#prompt-caching)
- [Observability and cost attribution](../production/applied-ai-06-productionization-and-gotchas.md#observability-and-cost-attribution)
- [System design: natural language workflow engine (Agent Studio)](../production/applied-ai-06-productionization-and-gotchas.md#system-design-natural-language-workflow-engine-agent-studio)
- [Production gotchas (brainstorm)](../production/applied-ai-06-productionization-and-gotchas.md#production-gotchas-brainstorm)
- [Other notes from the close of the course](../production/applied-ai-06-productionization-and-gotchas.md#other-notes-from-the-close-of-the-course)
- [Interview questions](../production/applied-ai-06-productionization-and-gotchas.md#interview-questions)

## Check yourself

Answer from memory, then open the notes.

1. What are a session, a trace and a span?
2. Name the five monitoring layers, in the order you would check them.
3. How do offline and online evaluation differ?
4. Cost jumps but latency does not: which layer, and what do you compare?
5. Trace latency is 45 seconds but LLM and tool latency look normal. What is missing from the default dashboard, and what do you look at next?
6. Why is median tool latency not enough, and what do you add?

## Related

- [Evals](../evals/): offline evaluation in LangSmith, and how you decide the system is good enough before and after release.

---

[Up one level](../README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
