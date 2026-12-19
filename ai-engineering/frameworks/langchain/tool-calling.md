# Tool calling

How a model "uses" a function, and the loop that makes it work. Stage 2 of 5.

**You are here:** stage 2 of 5. Before: [Models and messages](./core-abstractions.md). Next: [Structured output](./pydantic-and-structured-output.md).

```mermaid
sequenceDiagram
    participant U as Your code
    participant M as Model
    participant T as Tool
    U->>M: messages + tool schemas
    M-->>U: AIMessage with tool_calls
    U->>T: invoke(tool_call)
    T-->>U: ToolMessage
    U->>M: messages + AIMessage + ToolMessage
    M-->>U: final AIMessage
```

## 1. The model does not call functions

A model cannot act. It can only **ask** for a function to be called, with arguments. **Your code** runs it and sends the result back.

**Interview line:** "LLMs do not call functions. They return a request to call one, and the application executes it."

## 2. Define a tool

```python
from langchain.tools import tool

@tool
def get_weather(city: str) -> str:
    """Get the current weather for a city. Use for weather questions."""
    fake = {"Delhi": "34 C, hot", "Mumbai": "31 C, humid"}
    return fake.get(city, "unknown city")
```

- The **docstring** is what the model reads to choose a tool. Say what it does and when to use it.
- **Type hints** are required. They become the argument schema.
- The names `config` and `runtime` are reserved, so do not use them as arguments.
- Always return something, including on failure.

## 3. The loop

```python
from langchain.messages import HumanMessage, ToolMessage

tools = [get_weather]
tools_by_name = {t.name: t for t in tools}
model_with_tools = model.bind_tools(tools)          # sends the schemas

messages = [HumanMessage("Compare the weather in Delhi and Mumbai")]

for _ in range(5):                                  # always cap the loop
    reply = model_with_tools.invoke(messages)
    messages.append(reply)                          # the AIMessage goes in first
    if not reply.tool_calls:
        break                                       # answered in text
    for call in reply.tool_calls:
        try:
            result = tools_by_name[call["name"]].invoke(call)   # a ToolMessage
        except Exception as error:
            result = ToolMessage(f"Error: {error}", tool_call_id=call["id"], status="error")
        messages.append(result)
else:
    raise RuntimeError("tool loop did not finish")

print(messages[-1].text)
```

Four rules:

1. Append the `AIMessage` before its `ToolMessage`s.
2. Answer **every** tool call, matched by `tool_call_id`.
3. Loop, do not use a single `if`, so that one call can depend on another.
4. Cap the rounds.

`model` is the one from stage 1.

## 4. Parallel or sequential

| | Parallel | Sequential |
| --- | --- | --- |
| Use when | The calls are independent | B needs A's result, or B may not be needed |
| Effect | Fewer model calls, lower latency and cost | More model calls |

The model asks for several tools in one reply. The `for` loop above still runs them one by one, so run them concurrently yourself if they are slow.

To steer the order:

1. **Say it in the system prompt**, for example "look up the order before refunding". The model usually follows, not always.
2. **Enforce it in code** when it matters: the second tool checks that the first one happened.
3. **Plan first:** one model call writes a plan, then another carries it out.

## Quick Q&A

| Question | Answer |
| --- | --- |
| Who runs the tool? | Your code |
| What does `bind_tools` do? | Sends the tool schemas with the request |
| Why append the `AIMessage` first? | Each result must follow its request |
| What if the tool fails? | Send the error back as the tool result |
| How do you stop an endless loop? | Cap the rounds, then fail |

## Check yourself

1. Draw the message order for one tool call.
2. When must two tools run one after the other?

## Notes

- **Source:** FDE course technical session, 2026-07-14.
- **Updated 2026-12-19:** one capped loop replaces the session's four variations. The manual "reply with the function name" prompt and the `DuckDuckGoSearchRun` demo were removed.
- **Added by me:** the error handling and the "enforce it in code" rule.
- **Docs:** [tools](https://docs.langchain.com/oss/python/langchain/tools).

**Next: [Stage 3: Structured output](./pydantic-and-structured-output.md)** Tool arguments and answers need a checked shape.

---

[LangChain](./README.md) · [Home](../../../README.md)
