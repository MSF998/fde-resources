# Graph basics: nodes, edges and state

How a workflow becomes a graph that LangGraph can run. Stage 1 of 7.

**You are here:** stage 1 of 7. Next: [State and reducers](./state-and-reducers.md).

```mermaid
flowchart LR
    A["1. Chain or graph"] --> B["2. The words"]
    B --> C["3. The two jobs"]
    C --> D["4. A first graph"]
```

## Before you start

```bash
pip install -U langgraph langchain "langchain[openai]"   # Python 3.11 or later
```

## 1. Chain or graph

A **chain** is a fixed line of steps: prompt, model, parser. A **graph** is for work where the next step depends on what just happened. You declare the steps and the allowed paths, and LangGraph walks them at run time.

## 2. The words

| Term | What it is |
| --- | --- |
| **State** | The shared notebook (a typed dictionary) that every step reads |
| **Node** | A Python function for one step. It can call a model, an API or a database |
| **Edge** | An allowed path from one node to the next. It carries control, not data |
| **START / END** | Markers for where a run begins and ends |
| **Compile** | Turns the builder into a runnable graph |

## 3. The two jobs

Nodes never call each other. After each node, **LangGraph** does two things.

1. **Update the state** with what the node returned.
2. **Choose the next node** by following an edge or calling your router.

A node reads the state and **returns only what it wants to change**. It does not edit the state itself, so your changes appear to the next node, not inside the current one.

```mermaid
flowchart LR
    S([START]) --> G["say_hello"] --> E([END])
    ST[("state: name, reply")] -.read.-> G
    G -.return reply.-> ST
```

## 4. A first graph

```python
from typing import TypedDict
from langgraph.graph import StateGraph, START, END

class HelloState(TypedDict):
    name: str
    reply: str

def say_hello(state: HelloState):
    return {"reply": f"Hello, {state['name']}"}

builder = StateGraph(HelloState)
builder.add_node("say_hello", say_hello)
builder.add_edge(START, "say_hello")
builder.add_edge("say_hello", END)
graph = builder.compile()

print(graph.invoke({"name": "Sameer"}))
```

- Sketch the state first, then the nodes, then the edges.
- A returned key must be a state field. Check the spelling.
- A node that reads a field nobody has set raises a `KeyError`.

**Interview line:** "A node reads the state and returns updates. Edges decide order. After each node, LangGraph writes the updates and picks the next node."

## Quick Q&A

| Question | Answer |
| --- | --- |
| What does an edge carry? | Control only. Data moves through the state |
| Who writes to the state? | LangGraph, from what the node returns |
| Do you need a model to use LangGraph? | No. Nodes are ordinary functions |

## Check yourself

1. What two jobs does LangGraph do after every node?
2. Why does a node not see its own update while it is still running?

## Notes

- **Source:** self-study, office hours (2026-10-12 and 2026-10-26) and cohort session 1 (2026-09-29).
- **Updated 2026-12-19:** this was one long note. It is now stages 1 to 3, one page each.
- **Docs:** [graph API](https://docs.langchain.com/oss/python/langgraph/graph-api).

**Next: [Stage 2: State and reducers](./state-and-reducers.md)** What happens when two nodes write the same field.

---

[LangGraph](./README.md) · [Home](../../../README.md)
