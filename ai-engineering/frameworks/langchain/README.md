# LangChain

From one model call to a tool-using chain you could ship. The notes are one flow, so read them in this order.

**Read first:** [Agentic AI](../../agents/what-is-an-agent.md), [Prompting](../../prompting/). See the [learning path](../../learning-tree.md#the-learning-path).

## The flow

```mermaid
flowchart LR
    S1["1. Core abstractions: messages, history"] --> S2["2. Tool calling: the loop"]
    S2 --> S3["3. Pydantic: structured output and tools"]
    S3 --> S4["4. Production failure modes"]
    S4 --> LG["LangGraph"]
```

| Stage | Question it answers | Open | Done when you can |
| --- | --- | --- | --- |
| 1. Core abstractions | Why does a chatbot forget, and what is a message? | [Core abstractions](./core-abstractions.md) | Name the four chatbot failures and their causes |
| 2. Tool calling | Who runs a tool, and in what order? | [Tool calling](./tool-calling.md) | Draw the AI, tool and final message sequence |
| 3. Pydantic | How do I get checked data out of text? | [Pydantic and structured output](./pydantic-and-structured-output.md) | Pick between structured output and a bound tool |
| 4. Production | What breaks at scale? | [Production failure modes](./production-failure-modes.md) | Explain idempotency, extract-once and a capped loop |

Code references (raw session code): [Tool calling code](./tools.md) · [Pydantic and order-kiosk code](./notes.md).

## Jump to

- Stage 1: [a chatbot that breaks](./core-abstractions.md#1-a-chatbot-that-breaks), [five design questions](./core-abstractions.md#2-five-design-questions), [API vs SDK](./core-abstractions.md#3-api-vs-sdk-vs-langchain), [messages and history](./core-abstractions.md#4-messages-and-history)
- Stage 2: [the key idea](./tool-calling.md#1-the-key-idea-the-model-does-not-call-functions), [the steps](./tool-calling.md#2-the-langchain-steps), [parallel or sequential](./tool-calling.md#4-parallel-or-sequential)
- Stage 3: [the problem](./pydantic-and-structured-output.md#1-the-business-problem), [Pydantic](./pydantic-and-structured-output.md#2-pydantic-in-one-idea), [three ways](./pydantic-and-structured-output.md#3-three-ways-to-combine-it-with-a-model), [prompt, model, loop](./pydantic-and-structured-output.md#5-prompt-model-loop-as-one-chain)
- Stage 4: [identity](./production-failure-modes.md#1-identity), [validation](./production-failure-modes.md#2-validation), [orchestration](./production-failure-modes.md#3-orchestration), [reliability](./production-failure-modes.md#4-reliability), [the build exercise](./production-failure-modes.md#5-the-build-exercise-meeting-to-github-issues)

## Check yourself

Answer from memory, then open the notes.

1. Why does a chatbot forget, and where should user text go?
2. Who executes a tool call: the model or your code?
3. Why append the `AIMessage` before the `ToolMessage`?
4. When can two tool calls run in parallel?
5. What does `with_structured_output` return, and how does a bound tool differ?
6. Why should an LLM never generate business identifiers?
7. What is idempotency, and where is the request ID created?
8. Why is Pydantic not enough for a discount rule?
9. How do you stop a tool loop that never ends?

---

[Up one level](../README.md) · [Home](../../../README.md)
