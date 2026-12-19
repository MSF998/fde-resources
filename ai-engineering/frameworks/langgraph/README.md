# LangGraph

Building stateful agents as graphs. The notes are one flow, so read them in this order.

**Read first:** [LangChain](../langchain/), [Agents](../../agents/). See the [learning path](../../learning-tree.md#the-learning-path).

## The flow

```mermaid
flowchart LR
    S1["1. The idea: node, edge, state"] --> S2["2. State: overwrite or append"]
    S2 --> S3["3. Routing: branches and loops"]
    S3 --> S4["4. Business workflow into a graph"]
    S4 --> S5["5. Add LLM, memory, tools, RAG"]
    S5 --> S6["6. Subgraphs, supervisor, project files"]
```

| Stage | Question it answers | Open | Done when you can |
| --- | --- | --- | --- |
| 1. The idea | What are nodes, edges and state? | [Graph, state and routing](./notes.md#1-the-idea-nodes-edges-and-state) | Say what LangGraph does after every node |
| 2. State | What happens when a node returns a value? | [State](./notes.md#2-state-overwrite-or-append) | Explain a plain field versus a reducer field |
| 3. Routing | How do I branch and loop? | [Routing](./notes.md#3-routing-branches-and-loops) | Write a router and draw a retry loop |
| 4. Business workflow | How do I model a real process? | [Business workflows](./business-workflows.md) | Sort fields into five kinds and map steps to nodes |
| 5. Agent parts | How does it become an agent? | [Agents with LangGraph](./agents-with-langgraph.md) | Draw the agent, router and tool node loop |
| 6. Scale it up | How do I split a big graph and ship it? | [Subgraphs and project layout](./subgraphs-and-project-layout.md) | Split a graph into subgraphs and choose fixed order or supervisor |

## Jump to

**Stages 1 to 3: [Graph, state and routing](./notes.md)**
- [The idea: nodes, edges and state](./notes.md#1-the-idea-nodes-edges-and-state), [setup recipes](./notes.md#setup-recipes-self-study)
- [State: overwrite or append](./notes.md#2-state-overwrite-or-append)
- [Routing: branches and loops](./notes.md#3-routing-branches-and-loops), [a runnable loop](./notes.md#a-runnable-loop-self-study), [beyond one path](./notes.md#beyond-one-path-named-not-taught)

**Stage 4: [Business workflows](./business-workflows.md)**
- [The case](./business-workflows.md#1-the-case-claim-intake), [classify the fields](./business-workflows.md#2-classify-the-fields), [map steps to a graph](./business-workflows.md#3-map-steps-to-nodes-and-edges)
- [Keep it safe and extensible](./business-workflows.md#4-keep-it-safe-and-extensible), [the FDE angle](./business-workflows.md#5-the-fde-angle)

**Stage 5: [Agents with LangGraph](./agents-with-langgraph.md)**
- [The four parts](./agents-with-langgraph.md#1-the-four-parts-of-an-agent), [LLM](./agents-with-langgraph.md#2-add-the-llm), [memory](./agents-with-langgraph.md#3-add-memory)
- [Tools and the agent loop](./agents-with-langgraph.md#4-add-tools-and-the-agent-loop), [knowledge](./agents-with-langgraph.md#5-add-knowledge-agentic-rag)
- [Trace it and choose a framework](./agents-with-langgraph.md#6-trace-it-then-choose-a-framework)

**Stage 6: [Subgraphs and project layout](./subgraphs-and-project-layout.md)**
- [Why split](./subgraphs-and-project-layout.md#1-why-split-a-graph), [subgraphs in a pipeline](./subgraphs-and-project-layout.md#2-subgraphs-in-a-pipeline), [supervisor](./subgraphs-and-project-layout.md#3-supervisor-instead-of-a-fixed-order)
- [Subgraph or tool](./subgraphs-and-project-layout.md#4-subgraph-or-tool), [notebook to project files](./subgraphs-and-project-layout.md#5-notebook-to-project-files)

**Quick Q&A:** [stages 1 to 3](./notes.md#quick-qa), [stage 4](./business-workflows.md#quick-qa), [stage 5](./agents-with-langgraph.md#quick-qa), [stage 6](./subgraphs-and-project-layout.md#quick-qa)

## Check yourself

Answer from memory, then open the notes.

1. What are state, nodes and edges, and what are the two jobs LangGraph does after every node?
2. Who writes to the state, and why not the node itself?
3. What is the difference between a plain state field and a field with a reducer?
4. What is a router function, and why does it need a `Literal` return type?
5. How do you build a retry loop, and what stops it from running forever?
6. How do you sort the fields of a business schema, and what does each kind become in the graph?
7. How do you add memory and tools to a one-node LLM graph, and what is the loop that results?
8. Why can an agent give a correct answer while a tool call was wrong?
9. When do you split a graph into subgraphs, and when does a supervisor beat a fixed order?

## Related

- [LangChain](../langchain/) for prompts, structured output and tool calling
- [MCP](../../tools-and-mcp/model-context-protocol/) for the tool protocol
- [Agents](../../agents/) for the loops, checkpoints and human in the loop that LangGraph implements
- [Observability](../../observability/) for tracing
- [Choosing a framework](../choosing-a-framework.md) for LangGraph versus CrewAI and AutoGen

---

[Up one level](../README.md) · [Home](../../../README.md)
