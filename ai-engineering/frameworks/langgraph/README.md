# LangGraph

Agents and workflows as graphs. Seven pages in one straight line. Every page ends with a **Next** link, so you only need to open the first one.

**Start here: [1. Graph basics](./graph-basics.md)**

**Before this:** LangChain.

## The flow

```mermaid
flowchart LR
    S1["1. Graph basics"] --> S2["2. State"]
    S2 --> S3["3. Routing"]
    S3 --> S4["4. Business workflows"]
    S4 --> S5["5. Agents"]
    S5 --> S6["6. Persistence"]
    S6 --> S7["7. Subgraphs"]
```

| Stage | Question it answers | Open | Done when you can |
| --- | --- | --- | --- |
| 1 | What are nodes, edges and state? | [Graph basics](./graph-basics.md) | Build a one-node graph |
| 2 | What happens when a node returns a value? | [State and reducers](./state-and-reducers.md) | Explain overwrite versus merge |
| 3 | How do I branch and loop? | [Routing and loops](./routing-and-loops.md) | Write a retry loop with a limit |
| 4 | How do I model a real process? | [Business workflows](./business-workflows.md) | Map a process to nodes and edges |
| 5 | How does it become an agent? | [Agents with LangGraph](./agents-with-langgraph.md) | Draw the model and tool loop |
| 6 | How does it remember, pause and recover? | [Persistence and recovery](./persistence-and-recovery.md) | Pause for approval and resume |
| 7 | How do I split it and ship it? | [Subgraphs and project layout](./subgraphs-and-project-layout.md) | Choose a fixed order or a supervisor |

Current as of LangGraph 1.3 (2026-12-19), Python 3.11 or later.

---

[Up one level](../README.md) · [Home](../../../README.md)
