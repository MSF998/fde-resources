# Agents: create_agent, memory and middleware

The loop from stage 2, run for you, with memory and safety controls. Stage 4 of 5.

**You are here:** stage 4 of 5. Before: [Structured output](./pydantic-and-structured-output.md). Next: [Production failure modes](./production-failure-modes.md).

```mermaid
flowchart LR
    I["messages + context"] --> M["model"]
    M -->|tool calls| T["tools"]
    T --> M
    M -->|text| O["answer"]
    MW["middleware: limits, retries, approval, summary"] -.-> M
    MW -.-> T
```

## 1. The agent

`create_agent` is the current way to build an agent in LangChain. It runs the model and tool loop for you, on top of LangGraph.

```python
from langchain.agents import create_agent

agent = create_agent(
    model="openai:gpt-5.4-mini",
    tools=[get_weather],                      # from stage 2
    system_prompt="You are a travel assistant.",
)

result = agent.invoke({"messages": [{"role": "user", "content": "Weather in Delhi?"}]})
print(result["messages"][-1].text)
```

Write the loop by hand (stage 2) to understand it, or when you need control that middleware cannot give. Otherwise start here.

## 2. Memory per conversation

A **checkpointer** saves the messages. `thread_id` says which conversation.

```python
from langgraph.checkpoint.memory import InMemorySaver

agent = create_agent("openai:gpt-5.4-mini", tools=[get_weather], checkpointer=InMemorySaver())
config = {"configurable": {"thread_id": "user-42-trip-1"}}

agent.invoke({"messages": [{"role": "user", "content": "I am going to Japan."}]}, config)
agent.invoke({"messages": [{"role": "user", "content": "What should I pack?"}]}, config)
```

`InMemorySaver` is lost on restart. In production use a database checkpointer, such as `PostgresSaver`.

## 3. Values the model must not choose

User IDs and request IDs come from your app. Pass them as **context**. The tool reads them, and the model never sees them.

```python
from dataclasses import dataclass
from langchain.tools import tool, ToolRuntime

@dataclass
class RequestContext:
    user_id: str
    request_id: str

@tool
def save_note(text: str, runtime: ToolRuntime[RequestContext]) -> str:
    """Save a note for the current user."""
    return f"saved for {runtime.context.user_id} (request {runtime.context.request_id})"

agent = create_agent("openai:gpt-5.4-mini", tools=[save_note], context_schema=RequestContext)
agent.invoke(
    {"messages": [{"role": "user", "content": "Note: book the rail pass"}]},
    context=RequestContext(user_id="u42", request_id="req-001"),
)
```

## 4. Middleware

Middleware is code that runs around the model and tool calls.

| Need | Middleware |
| --- | --- |
| Stop a runaway loop | `ModelCallLimitMiddleware`, `ToolCallLimitMiddleware` |
| Retry a flaky call | `ModelRetryMiddleware`, `ToolRetryMiddleware` |
| Ask a person first | `HumanInTheLoopMiddleware` (needs a checkpointer) |
| Keep history short | `SummarizationMiddleware` |
| Switch model on failure | `ModelFallbackMiddleware` (`fallback_on` picks which errors switch) |
| Hide personal data | `PIIMiddleware` |
| Give the agent many tools without sending every schema | `ToolSearchMiddleware` (beta, LangChain 1.6+) |

```python
from langchain.agents.middleware import (
    ModelCallLimitMiddleware,
    HumanInTheLoopMiddleware,
)

agent = create_agent(
    "openai:gpt-5.4-mini",
    tools=[save_note],
    context_schema=RequestContext,
    checkpointer=InMemorySaver(),
    middleware=[
        ModelCallLimitMiddleware(run_limit=5, exit_behavior="error"),
        HumanInTheLoopMiddleware(interrupt_on={"save_note": True}),
    ],
)
```

With approval switched on, the run pauses before the tool and waits until you resume it with a decision.

Set a limit yourself. The built-in recursion limit is very high.

Retry only tools that are safe to run twice. Stage 5 explains how to make a write safe.

### Tool search and narrower fallback (LangChain 1.6)

**`ToolSearchMiddleware`** hides searchable tools from the model and gives it a `tool_search` tool instead. The model searches the catalog (BM25 keyword search by default, or an embedding retriever) and only the tools it finds are loaded, then stay loaded for the thread. Useful when an agent has dozens of tools, such as many MCP servers, and sending every schema each call wastes tokens and confuses tool choice. `loading="native"` hands the search to Anthropic's or OpenAI's server-side tool search instead. It is marked beta: the retriever signature may change.

```python
from langchain.agents.middleware import ToolSearchMiddleware

agent = create_agent(
    "openai:gpt-5.4-mini",
    tools=all_servicenow_tools,               # say, 60 tools
    middleware=[ToolSearchMiddleware(searchable_tools=all_servicenow_tools)],
)
```

Hiding a tool is not access control. Still check permissions when the tool runs.

**`fallback_on`** on `ModelFallbackMiddleware` says which errors move to the next model. It takes a tuple of exception types or a function that gets the exception and returns `True` to fall back. The default `(Exception,)` falls back on any error, as before. Narrow it so a bad request fails fast instead of being retried on every model:

```python
from openai import RateLimitError, APITimeoutError
from langchain.agents.middleware import ModelFallbackMiddleware

ModelFallbackMiddleware(
    "openai:gpt-6-luna",                             # primary is openai:gpt-5.4-mini
    fallback_on=(RateLimitError, APITimeoutError),   # a tuple, not a bare class
)
```

## Quick Q&A

| Question | Answer |
| --- | --- |
| What does `create_agent` do? | Runs the model and tool loop |
| How does it remember? | A checkpointer, keyed by `thread_id` |
| Where does a user ID go? | In context, not in the prompt or tool arguments |
| What is middleware? | Code around model and tool calls |

## Check yourself

1. What is the difference between `thread_id` and context?
2. Which middleware would you add before letting an agent send email?

## Notes

- **Added by me:** this whole page is newer than the class sessions, which wrote the loop by hand and described `create_agent` as giving the least control. Middleware now provides that control.
- **Updated 2026-12-19:** LangChain 1.7. `create_react_agent` from LangGraph is replaced by `create_agent`.
- **Updated 2026-12-21:** `ToolSearchMiddleware` and the `fallback_on` option were added in LangChain 1.6.0; both are still in 1.7.0, and tool search is still beta. Checked in the 1.6.0 and 1.7.0 package source.
- **Docs:** [agents](https://docs.langchain.com/oss/python/langchain/agents), [short-term memory](https://docs.langchain.com/oss/python/langchain/short-term-memory), [built-in middleware](https://docs.langchain.com/oss/python/langchain/middleware/built-in).

**Next: [Stage 5: Production failure modes](./production-failure-modes.md)** A working agent still breaks under real traffic.

---

[LangChain](./README.md) · [Home](../../../README.md)
