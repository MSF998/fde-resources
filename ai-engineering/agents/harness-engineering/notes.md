# Harness Engineering

**Source:** FDE course, technical session 10

**Date:** 2026-07-29 | **Track:** Technical | **Session:** 10

**You are here:** stage 6 of 6 in the [agents flow](../README.md#the-flow). Before this: [several agents](../applied-ai-04-memory-and-multi-agent.md#part-2-several-agents-stage-5). Next: [evals](../../evals/) and [observability](../../observability/).

**Read first:** [Building agents](../applied-ai-03-building-agents.md), [Evals](../../evals/evals.md). See the [learning path](../../learning-tree.md#the-learning-path).

*Question this note answers: what surrounds the model in a real agent, and how do I see what it did?*

## 1. What a harness is

**Harness engineering** is managing models, tools, memory and skills effectively. The model is one part. The **harness** is everything around it that turns a model into an agent you can run in production.

| Part of the harness | What it does | Where it is covered |
| --- | --- | --- |
| System prompt | Sets the persona, rules and output | [Prompting](../../prompting/) |
| Tool definitions | What the agent can do | [MCP](../../frameworks/model-context-protocol/) |
| Memory | What it remembers and what stays in the context | [Memory](../applied-ai-04-memory-and-multi-agent.md#part-1-memory-stage-4) |
| Routing logic | Which agent or step runs next | [Several agents](../applied-ai-04-memory-and-multi-agent.md#part-2-several-agents-stage-5) |
| Output validation | Checks before anything is acted on | [Make it reliable](../../prompting/applied-ai-01-prompting-llms-reliably.md#part-2-make-it-reliable-stage-3) |
| Feedback loop | Results and errors go back to the model | [Agent loops](../applied-ai-03-building-agents.md#part-1-how-one-agent-runs-stage-2) |

The cohort put it this way: most real agents are loops inside loops, and the harness people talk about is exactly that.

```mermaid
flowchart LR
    U[User] --> H
    subgraph H["The harness"]
        SP[System prompt] --> M[Model]
        M --> T[Tools]
        T --> V[Output validation]
        V --> M
        MEM[Memory] --> M
    end
    H --> O[Result]
    H -.traces and metrics.-> OB[Observability]
```

The table of parts and the diagram are my summary. The list of parts follows the earlier writing-prompts note on harness engineering.

## 2. Seeing what the harness did

You cannot fix an agent you cannot see. The session introduced the vocabulary:

| Term | What it means |
| --- | --- |
| **OpenTelemetry (OTel)** | An open-source framework for collecting observability data from applications: traces, metrics and logs |
| **Trace** | One complete run, for example one request and response cycle |
| **Span** | One step inside a trace |
| **Metrics** | Logs, traces and spans aggregated and turned into charts |

A trace holds spans. A metric summarises many traces. For how to use them, including the five-layer way to diagnose a bad run, see [observability](../../observability/notes.md#diagnose-by-layer).

**AgentCore** (the managed AWS service) creates its own virtual environment for the agent. The one link the course gave is in [resources](./resources.md). For the AgentCore pieces see [AgentCore](../../cloud/amazon-bedrock/agent-core.md) and [AgentCore observability](../../observability/agent-core-observability.md).

**Interview line:** "The model is one part of an agent. The harness is the system prompt, tools, memory, routing, validation and feedback loop around it, and I trace every run with OpenTelemetry so I can see where it went wrong."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is harness engineering? | Managing models, tools, memory and skills effectively. It is the system around the model |
| What are the parts of a harness? | System prompt, tool definitions, memory, routing logic, output validation and a feedback loop |
| What is OpenTelemetry? | An open-source framework for collecting traces, metrics and logs |
| Trace vs span? | A trace is one complete run. A span is one step inside it |
| What is a metric? | An aggregate of logs, traces and spans, turned into a chart |

## Notes

- **Restructured** from a short outline. The session's points (the harness, OpenTelemetry, traces and spans, metrics, and AgentCore's own environment) are all kept.
- **Moved out:** none. OpenTelemetry stays here as a short glossary, and the full treatment is in [observability](../../observability/notes.md).
- **Added by me:** the stage line, the parts-of-a-harness table and diagram, the pointers, the interview line and the Q&A. The one-line meaning of a span is an expansion of the session's "within a trace we have spans".
- **Gap:** the session gave no detail on what AgentCore's virtual environment contains.

---

[Harness engineering](./README.md) · [Home](../../../README.md)
