# State and reducers

What happens when a node returns a value. Stage 2 of 7.

**You are here:** stage 2 of 7. Before: [Graph basics](./graph-basics.md). Next: [Routing and loops](./routing-and-loops.md).

```mermaid
flowchart LR
    N["node returns an update"] --> Q{"field has a reducer?"}
    Q -->|no| R["replace the old value"]
    Q -->|yes| M["reducer merges old and new"]
```

## 1. Overwrite or merge

A **reducer** is a function that combines the old value with the new one.

```python
import operator
from typing import Annotated, TypedDict
from langchain.messages import AnyMessage
from langgraph.graph.message import add_messages

class State(TypedDict):
    number: int                                           # replaced
    log: Annotated[list[str], operator.add]               # appended
    messages: Annotated[list[AnyMessage], add_messages]   # appended, or updated by id
```

| Field | Node A returns | Node B returns | State holds |
| --- | --- | --- | --- |
| `number` | 5 | 7 | 7 |
| `log` | `["a"]` | `["b"]` | `["a", "b"]` |

- Use `add_messages` for chat history. A returned message with an existing ID **replaces** that message, which is how a person can edit one.
- `MessagesState` is a ready-made state with one `messages` field. Subclass it to add more.
- Never call `state["log"].append(...)` in a node. Return the new item.

## 2. Parallel branches need a reducer

If two nodes run in the same step and both write a plain field, LangGraph raises an error because it cannot choose. Give that field a reducer.

```python
from langgraph.graph import StateGraph, START

class Research(TypedDict):
    findings: Annotated[list[str], operator.add]

builder = StateGraph(Research)
builder.add_node("web", lambda state: {"findings": ["from web"]})
builder.add_node("docs", lambda state: {"findings": ["from docs"]})
builder.add_edge(START, "web")      # two edges from START: both run in the same step
builder.add_edge(START, "docs")
graph = builder.compile()
```

When the number of branches is only known at run time, a router returns a list of `Send` objects, one per branch (stage 3 names the router).

## 3. Shape of the state

- Build big states from small typed classes (claimant, policy, bill items).
- `TypedDict` is the usual choice. Type hints **do not check** values at run time. Use a Pydantic model when you need validation.
- Values the graph must not change, such as a user ID, belong in **context** (`context_schema`), not in the state.

**Interview line:** "Plain fields are overwritten and annotated fields are merged by a reducer. That is what makes parallel branches safe."

## Quick Q&A

| Question | Answer |
| --- | --- |
| What is a reducer? | A function that merges an update into the old value |
| Two parallel nodes write one plain field? | An error. Add a reducer |
| What does `add_messages` add over list addition? | It updates a message that has the same ID |

## Check yourself

1. Predict the state after two nodes each return `{"number": ...}` one after the other.
2. Which field type do parallel branches need?

## Notes

- **Source:** cohort session 1 (2026-09-29) and office hours.
- **Added by me:** the parallel-branch example, `Send` and context. The sessions named fan-out but did not show it.
- **Docs:** [graph API](https://docs.langchain.com/oss/python/langgraph/graph-api), [using the graph API](https://docs.langchain.com/oss/python/langgraph/use-graph-api).

**Next: [Stage 3: Routing and loops](./routing-and-loops.md)** Let the state decide where to go.

---

[LangGraph](./README.md) · [Home](../../../README.md)
