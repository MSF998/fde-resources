# Subgraphs, supervisors and project layout

Split a graph that has grown too big, and turn a notebook into a project. Stage 7 of 7.

**You are here:** stage 7 of 7. Before: [Persistence and recovery](./persistence-and-recovery.md). Next: [MCP](../../tools-and-mcp/model-context-protocol/notes.md).

```mermaid
flowchart LR
    A["1. Why split"] --> B["2. Subgraphs"]
    B --> C["3. Supervisor"]
    C --> D["4. Subgraph or tool"]
    D --> E["5. Project files"]
```

## 1. Why split a graph

A large graph is hard to test. A **subgraph** is a whole graph used as one node in a parent. You get reuse, separate tests and clearer ownership. Split along the business workflow: one person's job is one subgraph.

## 2. Two ways to plug one in

The class pipeline is research, then writing, then review.

| Situation | How |
| --- | --- |
| Parent and subgraph share state field names | `parent.add_node("research", research_graph)` |
| Their states differ | Call `research_graph.invoke(...)` inside a normal node and map the result back |

```python
def research_node(state):
    out = research_graph.invoke({"topic": state["topic"]})
    return {"research_notes": out["notes"]}
```

A subgraph uses the parent's checkpointer by default, so interrupts work, but it keeps no memory between calls. Compile it with `checkpointer=True` if it must remember.

## 3. Supervisor

A **supervisor** is a model that chooses which worker runs next. The current recommendation is to make each worker an agent and give it to the supervisor **as a tool**.

```python
from langchain.agents import create_agent
from langchain.tools import tool

researcher = create_agent("openai:gpt-5.4-mini", tools=[], system_prompt="You research a topic.")

@tool
def research(topic: str) -> str:
    """Research a topic and return notes."""
    result = researcher.invoke({"messages": [{"role": "user", "content": topic}]})
    return result["messages"][-1].text

supervisor = create_agent("openai:gpt-5.4-mini", tools=[research],
                          system_prompt="Research first, then answer.")
```

| Choose | When |
| --- | --- |
| **Fixed pipeline** | The order never changes and surprises are not acceptable |
| **Supervisor** | The next step depends on the content |

The `langgraph-supervisor` package is no longer maintained. Do not start with it.

## 4. Subgraph or tool?

| | Subgraph | Tool |
| --- | --- | --- |
| Models | A stretch of the workflow | A way to get data or act |
| Example | The review stage | A database lookup |

A node inside a subgraph can still call tools.

## 5. Notebook to project files

```text
my_project/
  my_agent/
    agent.py          # builds and compiles the graph
    state.py          # state classes
    nodes.py          # node functions
    tools.py
  tests/
  .env                # keys, never committed
  requirements.txt
  langgraph.json      # tells the server which graph to run
```

```json
{
  "dependencies": ["./my_agent"],
  "graphs": {"my_agent": "./my_agent/agent.py:graph"},
  "env": "./.env"
}
```

Test the routers and nodes, including the edge cases. Use logging, not `print`. Limits such as cost, speed and access control are **non-functional requirements** and need their own parts.

**Interview line:** "I split a graph along the business workflow, and add a supervisor only when the order depends on the content."

## Quick Q&A

| Question | Answer |
| --- | --- |
| What is a subgraph? | A compiled graph used as a node |
| Different state schemas? | Call it inside a node and map the fields |
| How do you build a supervisor today? | Workers wrapped as tools |
| What does `langgraph.json` do? | Names the dependencies and graphs to serve |

## Check yourself

1. Which of the two ways do you use when the states differ?
2. When is a fixed pipeline better than a supervisor?

## Notes

- **Source:** cohort sessions on subgraphs (2026-10-13) and project layout (2026-10-15), instructor Vinay Kumar.
- **Updated 2026-12-19:** the supervisor now uses workers as tools, replacing the class's router-based version. Shared-field behaviour is confirmed by the docs.
- **Added by me:** the code, which is not the class notebook's.
- **Docs:** [subgraphs](https://docs.langchain.com/oss/python/langgraph/use-subgraphs), [multi-agent](https://docs.langchain.com/oss/python/langchain/multi-agent), [application structure](https://docs.langchain.com/oss/python/langgraph/application-structure).

**Next: [MCP](../../tools-and-mcp/model-context-protocol/notes.md)** LangGraph is done. Now give agents a standard way to reach tools.

---

[LangGraph](./README.md) · [Home](../../../README.md)
