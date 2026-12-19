# Routing and loops

Branches, retries and how a graph stops. Stage 3 of 7.

**You are here:** stage 3 of 7. Before: [State and reducers](./state-and-reducers.md). Next: [Business workflows](./business-workflows.md).

```mermaid
flowchart LR
    G["ask for phone"] --> C["check"]
    C -->|retry| G
    C -->|valid| N["next step"]
    C -->|too many tries| X["hand to a person"]
```

## 1. Conditional edges

A **router** is a function that reads the state and returns where to go. It is not a node. The node does the work, and the router chooses the path.

```python
from typing import Literal, TypedDict
from langgraph.graph import StateGraph, START, END

class Phone(TypedDict):
    answers: list[str]
    attempts: int
    phone: str

def ask_phone(state: Phone):
    n = state["attempts"]
    return {"phone": state["answers"][n], "attempts": n + 1}

def route(state: Phone) -> Literal["ask_phone", "escalate", "__end__"]:
    if state["phone"].isdigit() and len(state["phone"]) == 10:
        return "__end__"
    return "ask_phone" if state["attempts"] < 3 else "escalate"

builder = StateGraph(Phone)
builder.add_node("ask_phone", ask_phone)
builder.add_node("escalate", lambda state: {"phone": "needs a person"})
builder.add_edge(START, "ask_phone")
builder.add_conditional_edges("ask_phone", route)
builder.add_edge("escalate", END)
graph = builder.compile()

graph.invoke({"answers": ["abc", "12", "9876543210"], "attempts": 0, "phone": ""})
```

- The `Literal` return type lists the possible destinations, so LangGraph can draw them.
- One router can have many branches.
- A router can also return a label, with a map from label to node as the third argument.

## 2. Loops

A loop is a branch that points back to an earlier node. **Always count the tries** and give the loop a way out.

LangGraph also has a **recursion limit**, the most steps one run may take. The current default is about 10,000, far too high to protect you. Set your own:

```python
start = {"answers": ["abc", "12", "9876543210"], "attempts": 0, "phone": ""}
graph.invoke(start, {"recursion_limit": 20})     # raises GraphRecursionError if passed
```

## 3. Command: update and jump together

A node can return a `Command` to write the state and choose the next node in one step.

```python
from langgraph.types import Command

def check(state: Phone) -> Command[Literal["ask_phone", "__end__"]]:
    done = state["phone"].isdigit()
    return Command(update={"attempts": state["attempts"] + 1}, goto="__end__" if done else "ask_phone")
```

| Use | When |
| --- | --- |
| Conditional edge | The choice depends only on the state |
| `Command` | The node that did the work also knows the next step |

For each node use fixed edges or dynamic routing, not both.

**Interview line:** "A conditional edge is a router function. A loop is a branch that points back, with a counter and a recursion limit as the safety net."

## Quick Q&A

| Question | Answer |
| --- | --- |
| What is a router? | A function that returns the next node |
| How do you build a loop? | A branch back to an earlier node, plus a counter |
| What stops a runaway graph? | Your counter first, then the recursion limit |
| What is `Command`? | A state update and a jump in one return value |

## Check yourself

1. Draw a retry loop with three outcomes.
2. When would you choose `Command` over a conditional edge?

## Notes

- **Source:** self-study, office hours and cohort session 1.
- **Updated 2026-12-19:** the recursion limit and `Command` code are from the current docs. The class only named `Command`.
- **Corrected:** one session said the model tells LangGraph where to go. A router you write decides, and it may read a model's output. The old example also edited the state inside nodes; nodes should return updates.
- **Docs:** [using the graph API](https://docs.langchain.com/oss/python/langgraph/use-graph-api).

**Next: [Stage 4: Business workflows](./business-workflows.md)** Turn a real process into these pieces.

---

[LangGraph](./README.md) · [Home](../../../README.md)
