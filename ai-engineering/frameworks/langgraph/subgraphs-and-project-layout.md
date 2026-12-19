# LangGraph: subgraphs, supervisors and project layout

**Source:** Cohort sessions on subgraphs (2026-10-13) and on moving from a notebook to project files (2026-10-15). Instructor Vinay Kumar.

**You are here:** stage 6 of 6 in the [LangGraph flow](./README.md#the-flow). Before this: [agents with LangGraph](./agents-with-langgraph.md). Next: [choosing a framework](../choosing-a-framework.md).

**Read first:** [Graph, state and routing](./notes.md), [agents with LangGraph](./agents-with-langgraph.md). See the [learning path](../../learning-tree.md#the-learning-path).

*Question this note answers: when one graph gets too big, how do I split it, who decides the order, and how do I turn the notebook into a real project?*

```mermaid
flowchart LR
    A["1. Why split a graph"] --> B["2. Subgraphs in a pipeline"]
    B --> C["3. Supervisor instead of a fixed order"]
    C --> D["4. Subgraph or tool?"]
    D --> E["5. Notebook to project files"]
```

## 1. Why split a graph

A production graph can have a hundred nodes. That is hard to debug and test. A **subgraph** is a complete graph that you plug into a parent graph as a single node. You gain four things: modularity, reuse by other teams, independent testing, and clarity.

**How to split.** Think of the people who do the job today. If one person handles steps 1 to 4 (a business analyst, say), that is one subgraph. The next person's steps are the next subgraph. Subgraphs follow the business workflow. Tools follow the data (section 4).

## 2. Subgraphs in a pipeline

The demo is a content pipeline with three subgraphs:

| Subgraph | Nodes | Its own state |
| --- | --- | --- |
| Research | generate research notes, extract key facts | topic, research notes, key facts |
| Writing | create outline, write the draft | topic, research notes, outline, draft |
| Review | review the draft, finalise the article | draft, review feedback |

The **parent state** is the union of all of these plus the final article. Each subgraph keeps its own state class, so the state is part shared and part private to each subgraph.

Building the parent is the same as building any graph. The only change is that a node is a compiled subgraph, not a function:

```python
parent = StateGraph(PipelineState)
parent.add_node("research", research_graph)   # a whole graph as one node
parent.add_node("writing", writing_graph)
parent.add_node("review", review_graph)
parent.add_edge(START, "research")
parent.add_edge("research", "writing")
parent.add_edge("writing", "review")
parent.add_edge("review", END)
pipeline = parent.compile()
```

(The code is my sketch of the demo, not copied from the notebook.)

- **Initial state:** you do not have to fill every state field at the start. Only the topic is needed. The rest are written as the graph runs.
- **Fixed order:** this pipeline is linear. Nothing depends on the content. It is the right choice when you want no chance of the flow going somewhere unexpected.

### Parsing model output safely

The key-facts node returns a list as text. Indexing a string gives you one character, not the first fact. Convert with `ast.literal_eval`, which turns the text into a real Python list. Do not use plain `eval`: it can run arbitrary code.

## 3. Supervisor instead of a fixed order

A **supervisor** is an LLM node that decides which worker runs next. The workers are the same researcher, writer and reviewer. After each worker the flow returns to the supervisor.

```mermaid
flowchart TD
    S(["START"]) --> SUP["Supervisor (LLM)"]
    SUP -->|"research"| R["Researcher"]
    SUP -->|"write"| W["Writer"]
    SUP -->|"review"| V["Reviewer"]
    SUP -->|"finish"| E(["END"])
    R --> SUP
    W --> SUP
    V --> SUP
```

The straight arrows back to the supervisor are fixed edges. The arrows out of it are one conditional edge, whose router function returns the name of the next worker or finish.

**Tighten the supervisor with rules in its prompt**, as the demo did: always start with the researcher, call the writer once research exists, call the reviewer once a draft exists, finish after review.

| Choose | When |
| --- | --- |
| **Fixed pipeline** | The order never changes and surprises are not acceptable |
| **Supervisor** | The next step depends on the content and you accept a model making the call |

## 4. Subgraph or tool?

A student asked: tools can do the same job, so why subgraphs? The answer:

| | Subgraph | Tool |
| --- | --- | --- |
| **Models** | A stretch of the business workflow, the work one person does | A way to get data or act |
| **Typical use** | BA step, build step, deploy step | RAG lookup, API call, local function, MCP server, memory read and write |

They combine: inside a subgraph's nodes, the model may call tools. The instructor's summary: subgraphs follow the business unit's workflow, tools follow the data.

## 5. Notebook to project files

A notebook is fine to learn. For anything deployable, split it. There is no single standard, because the layout is a team choice. The demo split looked like this:

| Piece | Holds |
| --- | --- |
| Config files | Agent, model, environment and logging settings |
| State file | All state classes, kept apart (some teams split these further for big projects) |
| One file per subgraph | Its nodes and its builder |
| Prompts | The prompt text, separate from code |
| Pipeline file | Stitches the subgraphs into the parent graph |
| Supervisor and workers | The router and worker nodes for the supervisor version |
| API file | Serves the graph over HTTP |
| Tests and a smoke test | Check the graph, the parsing and the supervisor |
| Dockerfile, requirements, readme | Packaging and run instructions |

For a LangGraph project you also add a graph config file that names the graph so it can be served.

**Functional versus non-functional.** The files above satisfy the functional requirements: the agent does its job. Non-functional requirements are the limits around it: how many users, how many tokens per user, who may ask what, how fast. They need extra parts such as a rate limiter and authentication. See [production architecture in layers](../../production/architecture-layers.md).

**Tests and linting.** Test the graph, the parsing and the router, including edge cases. Run a linter to catch unused imports, naming problems, undocumented code and leftover `print` calls. A `print` in production is slow, and worse inside a loop. Use logging, or a trace tool.

**Interview line:** "I split a big graph into subgraphs along the business workflow, each with its own state and tests, and use a supervisor only when the order depends on the content."

## Quick Q&A

| Question | Answer |
| --- | --- |
| What is a subgraph? | A compiled graph used as a node in a parent graph |
| Why use them? | Modularity, reuse, independent tests, clarity |
| Fixed pipeline or supervisor? | Fixed when order is known and safety matters. Supervisor when the content decides the order |
| Subgraph versus tool? | Subgraph models a workflow stretch. A tool fetches data or acts |
| Why not `eval`? | It can execute arbitrary code. Use `ast.literal_eval` |
| Why keep state in its own file? | Every graph imports it, so it is the one thing that must stay consistent |

## Notes

- **Restructured** from a notebook walkthrough and a file-layout tour into a five-part flow.
- **Added by me:** the parent-graph code sketch, the supervisor diagram, the chooser tables, and the interview line.
- **Not verified:** how state keys are shared between a parent and a subgraph. In LangGraph, keys with the same name pass between them. I stated it loosely as "part shared, part private". Check the current LangGraph docs before relying on it.
- **Left out:** the notebook install delays, the CrewAI and AutoGen halves of the notebook (see [choosing a framework](../choosing-a-framework.md)), and the long Docker, career and domain discussion that opened the session (see [deployment](../../production/deployment-and-cicd.md#why-docker-helps-you-scale), [verticals and horizontals](../../../consulting/domain-context/verticals-and-horizontals.md)).

---

[LangGraph](./README.md) · [Home](../../../README.md)
