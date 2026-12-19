# Persistence and recovery

Remember a conversation, pause for a person, and recover from failure. Stage 6 of 7.

**You are here:** stage 6 of 7. Before: [Agents with LangGraph](./agents-with-langgraph.md). Next: [Subgraphs and project layout](./subgraphs-and-project-layout.md).

```mermaid
flowchart LR
    R["run"] --> S["state saved after each step"]
    S --> M["1. Memory"]
    S --> P["2. Pause and resume"]
    S --> F["3. Recover from failure"]
```

## 1. Checkpointer and thread

A **checkpointer** saves the state after each step. A **thread ID** names one conversation or job.

```python
from typing import TypedDict
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt, Command

class Refund(TypedDict):
    amount: int
    status: str

def approve(state: Refund):
    ok = interrupt({"question": "Approve this refund?", "amount": state["amount"]})
    return {"status": "approved" if ok else "rejected"}

builder = StateGraph(Refund)
builder.add_node("approve", approve)
builder.add_edge(START, "approve")
builder.add_edge("approve", END)
graph = builder.compile(checkpointer=InMemorySaver())
```

`InMemorySaver` is lost on restart. Use a database one in production (`PostgresSaver`). Facts that must outlive a thread, across conversations, go in a **store**.

## 2. Pause for a person

`interrupt()` stops the run and saves it. You resume the same thread with the answer.

```python
config = {"configurable": {"thread_id": "refund-101"}}

paused = graph.invoke({"amount": 500, "status": ""}, config, version="v2")
print(paused.interrupts)                       # what to show the person

graph.invoke(Command(resume=True), config, version="v2")
```

Rules:

- **The node starts again from its first line** when you resume, so anything before `interrupt()` runs twice. Put side effects after it, or make them safe to repeat.
- Do not wrap `interrupt()` in a bare `try`/`except`.
- It needs a checkpointer and a thread ID.

## 3. Recover from failure

**Retry** a node that calls something flaky:

```python
from langgraph.types import RetryPolicy

builder = StateGraph(Refund)
builder.add_node("pay", lambda state: {"status": "paid"},
                 retry_policy=RetryPolicy(max_attempts=3))
```

A retry runs the whole node again, so a payment needs an **idempotency key**: an ID that makes a repeat do nothing.

**Resume after a crash:** call the graph again on the same thread with `None` as the input, and it continues from the last saved step.

```python
graph.invoke(None, config)
```

Newer versions also offer node **timeouts** (async nodes only) and an **error handler** that runs when retries are used up, for example to undo an earlier step.

**Look back:** `graph.get_state(config)` shows the current state and `graph.get_state_history(config)` shows earlier ones.

**Interview line:** "A checkpointer saves state per thread. That one feature gives memory, human approval and recovery. Anything that re-runs must be safe to repeat."

## Quick Q&A

| Question | Answer |
| --- | --- |
| What is a thread ID? | The name of one saved conversation or job |
| Checkpointer or store? | One thread's state, or facts across threads |
| What re-runs after an interrupt? | The whole node |
| How do you resume after a crash? | Invoke the same thread with `None` |

## Check yourself

1. Why must work before `interrupt()` be safe to repeat?
2. What do you need to recover a run that crashed halfway?

## Notes

- **Added by me:** this whole page. The class saved state to a file by hand to show the idea, and did not cover checkpointers, interrupts or retries.
- **Updated 2026-12-19:** from the LangGraph 1.3 docs.
- **Docs:** [persistence](https://docs.langchain.com/oss/python/langgraph/persistence), [interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts), [fault tolerance](https://docs.langchain.com/oss/python/langgraph/fault-tolerance).

**Next: [Stage 7: Subgraphs and project layout](./subgraphs-and-project-layout.md)** Split a big graph and ship it.

---

[LangGraph](./README.md) · [Home](../../../README.md)
