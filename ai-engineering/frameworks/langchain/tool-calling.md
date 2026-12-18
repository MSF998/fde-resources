# Tool calling in LangChain

How a model "uses" a function, the loop that makes it work, and when calls can run in parallel. Stage 2 of 4.

**You are here:** stage 2 of 4. Before: [Core abstractions](./core-abstractions.md). Next: [Pydantic and structured output](./pydantic-and-structured-output.md).

**Read first:** [Core abstractions](./core-abstractions.md). See the [learning path](../../learning-tree.md#the-learning-path).

**Source:** FDE course technical session, 2026-07-14. Runnable code is in [Tools (code reference)](./tools.md).

```mermaid
sequenceDiagram
    participant U as Your code
    participant M as Model
    participant T as Tool
    U->>M: messages + tool schemas
    M-->>U: AIMessage with tool_calls (no text)
    U->>T: invoke(tool_call)
    T-->>U: ToolMessage
    U->>M: messages + AIMessage + ToolMessage
    M-->>U: final AIMessage (text)
```

## 1. The key idea: the model does not call functions

A model is stateless, has a training cutoff, and cannot act. It can only **say** that a function should be called and with which arguments. **Your code** runs the function and sends the result back.

**Interview line:** "LLMs do not call functions. They return a request to call one. The application executes it."

Without LangChain, the manual version is a prompt that says "answer with only the function name if the question is about weather", then a Python `if` that calls it, then a second model call that includes the query, the answer and the function output. It works, but it is fragile string matching. LangChain replaces it with schemas.

## 2. The LangChain steps

| Step | Code idea | What it does |
| --- | --- | --- |
| Define | `@tool` on a function | Makes a `StructuredTool`. The docstring becomes its description, so write what it does, when to use it, args and returns, but do not pad it |
| Register | A dict `tool_repo` of name to tool | Lets you look a tool up by the name the model returns |
| Bind | `llm.bind_tools([...])` | Sends the tool schemas with each request |
| Call | `response = llm_with_tools.invoke(messages)` | `content` is empty and `tool_calls` is a list of name, args and id |
| Run | `tool_repo[name].invoke(tool_call)` | Returns a `ToolMessage` linked to the call id |
| Reply | Append the `AIMessage` first, then each `ToolMessage`, call the model again | The model writes the final answer |

The message list ends up as: System, Human, AI (tool_calls), Tool, then a final AI. The `AIMessage` must come before its `ToolMessage` so each result stays linked to its request.

Binding adds the tool descriptions to what the model sees, so the prompt is a little longer. A tool must always return something, success or failure, so the model is never left waiting.

## 3. One call, many calls, chains of calls

- **Several calls in one reply:** the `AIMessage` can hold many `tool_calls`. Loop over all of them.
- **Dependent calls:** if the second call needs the first one's result, one pass is not enough. Use `while response.tool_calls:` instead of `if`, so it keeps going until the model answers in text.
- **Search tool:** `DuckDuckGoSearchRun` (from `langchain_community`, needs the `duckduckgo-search` package) needs no key but is low accuracy. Tavily and others are alternatives. It calls an API, so a locked-down on-prem machine needs internet access.

## 4. Parallel or sequential

| | Parallel | Sequential |
| --- | --- | --- |
| Use when | Calls are independent | Tool B needs tool A's output, or B may not be needed |
| Effect | Fewer model round trips, lower latency and cost | More round trips |
| Demo | 2 model calls | 3 model calls for the same task, about a third more |

How to steer it:

1. **System prompt:** list each tool's latency and cost and add a rule such as "if a prerequisite call exists, do it first and wait". The model follows this most of the time, not always, because it is probabilistic.
2. **Planner LLM:** a model that only knows the tools by description and outputs a plan (an execution order, in effect a small DAG). A second tool-bound model runs it.
3. **Split across agents:** covered later with [LangGraph](../langgraph/agents-with-langgraph.md).

Worked timing from the session, recomputed: model planning 2s, search 3s, weather 1s, attractions 8s. If attractions depends on the search, sequential is 2 + 3 + 1 + 8 = 14s and running search and weather together saves 1s, so about 13s. If the attractions call must wait for both, it is 2 + 3 + 8 = 13s. The transcript quoted different numbers.

Deep-research style models loop on their own output, which gets costly. LangSmith shows what was called but does not decide the order.

## Quick Q&A

| Question | Answer |
| --- | --- |
| Who runs the tool? | Your code |
| What does `bind_tools` do? | Sends the tool schemas with the request |
| Why append the `AIMessage` before the `ToolMessage`? | Keeps each result tied to its request |
| `if` or `while` for the loop? | `while`, so dependent calls can chain |
| When can calls run in parallel? | When none needs another's output |

## Notes

- **Corrected:** the transcript's timing figures (40 and 10 seconds) were garbled. The arithmetic above is mine.
- **Added by me:** the step table and the Quick Q&A.
- **Not verified:** the "about 99 percent" system-prompt compliance figure is the instructor's guess, so treat it as unmeasured.
- **Gap:** an unbounded `while` can loop forever. The safe version is in [Production failure modes](./production-failure-modes.md#4-reliability).

---

[LangChain](./README.md) · [Home](../../../README.md)
