# LangChain

From one model call to an agent you could ship. Five pages in one straight line. Every page ends with a **Next** link, so you only need to open the first one.

**Start here: [1. Models and messages](./core-abstractions.md)**

**Before this:** prompting and agents.

## The flow

```mermaid
flowchart LR
    S1["1. Models and messages"] --> S2["2. Tool calling"]
    S2 --> S3["3. Structured output"]
    S3 --> S4["4. Agents"]
    S4 --> S5["5. Production"]
    S5 --> LG["LangGraph"]
```

| Stage | Question it answers | Open | Done when you can |
| --- | --- | --- | --- |
| 1 | Why does a chatbot forget, and what is a message? | [Models and messages](./core-abstractions.md) | Call a model and keep a history |
| 2 | Who runs a tool, and in what order? | [Tool calling](./tool-calling.md) | Write a capped tool loop |
| 3 | How do I get checked data out of text? | [Structured output](./pydantic-and-structured-output.md) | Separate shape checks from policy checks |
| 4 | How do I stop writing the loop myself? | [Agents](./create-agent.md) | Build an agent with memory and a limit |
| 5 | What breaks with real traffic? | [Production failure modes](./production-failure-modes.md) | Explain idempotency and partial failure |

Current as of LangChain 1.7 (2026-12-19), Python 3.11 or later.

---

[Up one level](../README.md) · [Home](../../../README.md)
