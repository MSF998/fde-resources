# Durable objects for agents: an agent that lives forever, one short workflow per turn

**Source:** [Introducing Durable Objects: Build AI Agents That Can Run Forever](https://www.dbos.dev/blog/intro-durable-objects), Peter Kraft, DBOS, 2026-12-15. Found via The Daily Diff (tdd.cat), 2026-12-16.

**Read first:** [Checkpoint and resume](./01-making-agents-robust.md#checkpoint-and-resume), [Orchestrator and specialist pattern](../06-several-agents/01-multi-agent-systems.md#orchestrator-and-specialist-pattern) (which names DBOS among durable engines)

Agents run longer and longer, and some may live indefinitely. A durable workflow (a function whose every step is checkpointed so it resumes after a crash) can already drive a long-running chat agent. DBOS argues that one workflow for an agent's whole life breaks down after months, and introduces **durable objects**: a persistent entity with state and methods, where each method call is its own short durable workflow.

## Why one long workflow is not enough

The article's starting point: a chat agent written as one durable workflow that loops forever, receiving messages with `DBOS.recv` and replying with `DBOS.set_event`. It works, but has three problems.

| Problem | Why it hurts a long-lived agent |
| --- | --- |
| **Poor interactivity** | The agent only gets input by checking notifications. There is no easy way to query or update its state while it works |
| **Growing history** | Every step is recorded and kept, and recovery replays the full history. Costly for an agent running "for months with millions of turns" |
| **Hard code upgrades** | One workflow may span "dozens of active code versions", so changing code is risky |

## What a durable object is

A durable object has identity, state and methods, like an actor in Orleans or Akka. Two things make it durable:

- **Durable state:** kept in Postgres behind a key-value interface. It survives crashes, restarts and deployments.
- **Durable methods:** each method is a durable workflow, so it gets checkpointing, failure recovery and durable queuing.

The object lives indefinitely. Each method runs for "milliseconds, minutes, or even months".

```mermaid
flowchart LR
    subgraph Before["One workflow for life"]
        W[chat_agent loop] --> W
    end
    subgraph After["Durable object"]
        O[(ChatAgent state in Postgres)]
        M1[on_message workflow, turn 1] --> O
        M2[on_message workflow, turn 2] --> O
        M3[query or update method] --> O
    end
```

## The API

The article's example is a chat agent. The pieces it shows:

- `@DBOS.durable_object("ChatAgent")` on a class that extends `DurableObject`.
- `@DBOS.workflow()` on a method `on_message(self, text: str) -> str`.
- State read and written with `self.state.get("history", default=[])` and `self.state.set("history", history)`.

Each `on_message` call appends the user message, calls the LLM, appends the reply, saves the history and returns the reply. A sketch built from those pieces (not the article's exact code, and `call_llm` is a placeholder):

```python
@DBOS.durable_object("ChatAgent")
class ChatAgent(DurableObject):

    @DBOS.workflow()
    def on_message(self, text: str) -> str:
        history = self.state.get("history", default=[])
        history.append({"role": "user", "content": text})
        reply = call_llm(history)          # placeholder for your model call
        history.append({"role": "assistant", "content": reply})
        self.state.set("history", history)
        return reply
```

DBOS runs as a library inside the application and uses Postgres for durability, with no extra infrastructure. Durable objects are open source, in Python, TypeScript and Go, with Rust and Java "coming soon".

## How it fixes the three problems

| Problem | Fix |
| --- | --- |
| Interactivity | Several methods share the state, so you can query or update the agent while it runs |
| Growing history | Each workflow covers one turn. The conversation history is object data, which you can compact or archive |
| Code upgrades | No workflow spans code versions. The main rule is to keep the state format backward-compatible |
| Reliability | A crashed workflow resumes from its last completed step. A durable queue with concurrency 1 handles messages one at a time. Methods can durably wait for events, timers or human input |

**Workflows or objects?** Durable workflows suit **processes** (AI tasks, payments, pipelines). Durable objects suit **entities** (agents, accounts, devices, sessions). They combine: an agent keeps its memory in an object and runs its tasks as workflows.

## Limits

- The article has no benchmarks or measured results.
- History in object state still grows, and compacting or archiving it is up to you.
- State format changes must stay backward-compatible.
- It compares only with actor systems and with a plain class backed by a Postgres table. It does not compare with Temporal or Cloudflare's own durable objects.
- Storage schema, queue APIs and scaling behaviour are not covered.

## What this means for an FDE

1. **Separate the agent from the run.** Model a long-lived assistant (per customer, per account, per device) as an entity with state, and each turn or task as a short checkpointed workflow. This keeps recovery fast and upgrades safe.
2. **Keep state in the client's existing Postgres** where possible. A library on Postgres is an easier sell than a new cluster to run.
3. **Version the state format.** Plan backward-compatible changes from day one, because the object outlives every deploy.
4. **Serialise per agent.** A concurrency-1 queue per agent stops two messages corrupting one history.
5. **Still make side effects idempotent.** Resume from the last completed step only avoids repeats if the step that crashed was safe to run again, as the [checkpoint note](./01-making-agents-robust.md#checkpoint-and-resume) explains.

**Interview line:** "For agents that run for months I split the entity from the execution: the agent is a durable object with its state in Postgres, and each turn is a short checkpointed workflow. Recovery replays one turn, not months of history, and deploys don't break running work."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is a durable object? | An entity with identity, state in Postgres and methods, where each method is a durable workflow |
| Why not one long workflow per agent? | Poor interactivity, a history that grows and replays forever, and code upgrades across many versions |
| How does it keep recovery cheap? | Each workflow covers one turn, so only that turn replays |
| What is the main constraint on upgrades? | Keep the state format backward-compatible |
| Workflows vs objects? | Workflows for processes, objects for entities. Combine them |
| What does it need to run? | The DBOS library in your app and Postgres |

## Sources and changes

- **From the article:** everything above unless marked. Read on 2026-12-19.
- **Added by me:** the diagram, the Python sketch (assembled from the decorator and method names the article shows, not copied), the "What this means for an FDE" section with the idempotency point, the interview line and the Q&A.

---

[Agents](../README.md) · [Home](../../../README.md)
