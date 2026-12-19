# Agents with LangGraph

A model, tools, memory and knowledge in one graph. Stage 5 of 7.

**You are here:** stage 5 of 7. Before: [Business workflows](./business-workflows.md). Next: [Persistence and recovery](./persistence-and-recovery.md).

```mermaid
flowchart TD
    S([START]) --> A["model node"]
    A --> R{"tool calls?"}
    R -->|yes| T["tool node"]
    R -->|no| E([END])
    T --> A
```

## 1. The four parts of an agent

| Part | Problem it fixes |
| --- | --- |
| **Model** | A scripted graph cannot understand language |
| **Memory** | The model forgets between calls |
| **Tools** | It cannot reach live data or act |
| **Knowledge** | It does not know your documents |

## 2. The model node and memory

A model call is just code inside a node. The model is stateless, so the state keeps the history with `MessagesState`, which appends each new message (stage 2). Keeping it **between** runs needs a checkpointer (stage 6).

## 3. Tools

A tool is a function with `@tool`, a remote API, or a tool from an **MCP** server (a standard way to publish tools). `bind_tools` tells the model what exists. The model chooses from the **name and docstring only**, never the code.

## 4. Add tools and the agent loop

```python
from langchain.chat_models import init_chat_model
from langchain.messages import SystemMessage, ToolMessage
from langchain.tools import tool
from langgraph.graph import StateGraph, START, END, MessagesState

@tool
def add(a: int, b: int) -> int:
    """Add two whole numbers."""
    return a + b

tools_by_name = {"add": add}
model = init_chat_model("openai:gpt-5.4-mini").bind_tools([add])

def call_model(state: MessagesState):
    system = SystemMessage("You are a helpful assistant.")
    return {"messages": [model.invoke([system] + state["messages"])]}

def run_tools(state: MessagesState):
    results = []
    for call in state["messages"][-1].tool_calls:
        try:
            results.append(tools_by_name[call["name"]].invoke(call))
        except Exception as error:
            results.append(ToolMessage(f"Error: {error}", tool_call_id=call["id"], status="error"))
    return {"messages": results}

def should_continue(state: MessagesState):
    return "tools" if state["messages"][-1].tool_calls else END

builder = StateGraph(MessagesState)
builder.add_node("model", call_model)
builder.add_node("tools", run_tools)
builder.add_edge(START, "model")
builder.add_conditional_edges("model", should_continue, ["tools", END])
builder.add_edge("tools", "model")           # always back to the model
agent = builder.compile()

result = agent.invoke({"messages": [{"role": "user", "content": "What is 40 plus 12?"}]},
                      {"recursion_limit": 12})
print(result["messages"][-1].content)
```

LangGraph has a prebuilt `ToolNode` that does the job of `run_tools`.

### The shortcut

```python
from langchain.agents import create_agent

agent = create_agent("openai:gpt-5.4-mini", tools=[add])
```

`create_agent` builds the same loop. **Start with it.** Draw your own graph when you need steps it does not give you, such as fixed stages, branches or parallel work.

## 5. Knowledge (agentic RAG)

Agentic RAG is not a new graph. Wrap your document search as a tool, and the model decides when to use it.

```python
@tool
def search_policy(question: str) -> str:
    """Search the company HR policy."""
    return "\n".join(doc.page_content for doc in vector_store.similarity_search(question, k=3))
```

## 6. Trace it

Turn on tracing (LangSmith or similar). **A correct answer does not prove correct steps.** In class, the add tool was broken and returned the wrong number, yet the model answered correctly, so only the trace showed the fault.

**Interview line:** "A model node, a router that checks for tool calls, a tool node, and an edge back to the model. RAG is a retriever exposed as a tool."

## Quick Q&A

| Question | Answer |
| --- | --- |
| How does the model pick a tool? | By name and docstring |
| Why does the tool node return to the model? | The model needs the results |
| `create_agent` or your own graph? | `create_agent` unless you need to control the steps |
| Why trace a correct answer? | A wrong tool step can hide behind it |

## Check yourself

1. Draw the agent loop from memory.
2. What must every tool call get back?

## Notes

- **Source:** office hours (2026-10-26) and cohort session 2 (2026-10-01).
- **Updated 2026-12-19:** `create_agent` replaces `create_react_agent`. The class advised always building the graph by hand; that is no longer the usual start. The manual list-appending memory steps were removed.
- **Added by me:** the code, including tool error handling.
- **Not verified:** `ToolNode` is not mentioned on the docs pages checked, so confirm its import before using it.
- **Docs:** [agents](https://docs.langchain.com/oss/python/langchain/agents).

**Next: [Stage 6: Persistence and recovery](./persistence-and-recovery.md)** Remember, pause and survive failures.

---

[LangGraph](./README.md) · [Home](../../../README.md)
