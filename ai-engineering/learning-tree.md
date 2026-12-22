# AI engineering tree: from system design to the branches

Start at [how to approach AI system design](./ai-system-design.md). It is the trunk. Each step of it raises a question, and each question sends you down one branch. Read the trunk first, then go down a branch only when a step needs it.

## The tree

The tree diagram lives in one place, on the [AI Engineering README](./README.md#the-tree), which also has a branch index linking every folder. This page keeps the branches in order and the learning path.

The notes added in December 2026 (agents deep dives, evals, security, the platform, inference and post-training, and the ontologies, vision and computer use branches) are in [the deep track](#the-deep-track) of the learning path. The [prerequisites tree](./prerequisites-tree.md) shows what to learn before each one.

## The branches in order

| Step in the trunk | Question it raises | Go to |
| --- | --- | --- |
| Before the trunk | What is a model, and what can it do? | [Foundations](./foundations/) |
| 2. Define good | How do I measure quality? | [Evaluation](./evals/) |
| 4. Data and context | What does the model see, and what is remembered? | [RAG](./rag/), [memory](./agents/05-memory/01-agent-memory.md) |
| 4. Data and context | What do the business's words mean, and how do I give agents that structure? | [Ontologies](./ontologies/README.md#the-flow), after RAG stage 6 |
| 5. Components | How do I ask the model reliably? | [Prompting](./prompting/) |
| 5. Components | How does a model read an image, a screenshot or a scanned form? | [Vision models, applied](./vision/README.md#the-flow) |
| 5. Components | How does the answer become a screen? | [Generative UI](./generative-ui/) |
| 5. Components | How do tools connect? | [Tools and MCP](./tools-and-mcp/), [tool use](./rag/applied-ai-02-tool-use-and-rag.md) |
| 5. Components | Which library runs the flow? | [LangChain](./frameworks/langchain/), [LangGraph](./frameworks/langgraph/), [Strands](./frameworks/strands-agents-sdk/), [choosing a framework](./frameworks/choosing-a-framework.md), [masterclass](./frameworks/framework-masterclass.md) |
| 5. Components | Where does it run? | [Bedrock and AgentCore](./cloud/amazon-bedrock/), [deploying an AI service](./production/deployment-and-cicd.md) |
| 5. Components | What changes at real scale? | [Production](./production/): [architecture in layers](./production/architecture-layers.md), [production concepts at scale](./production/concepts-at-scale.md) |
| 5. Components | How does an agent work a desktop, browser or terminal? | [Computer use](./computer-use/README.md#the-flow), after [vision](./vision/README.md#the-flow) |
| 6. Do the numbers | What will it cost, and what does serving it take? | [Cost estimation](./cost/), [inference](./inference/) |
| 7. Failures | What goes wrong and how do I limit it? | [Safety and guardrails](./safety/), [adversarial evals and prompt injection](./evals/adversarial-testing.md), [productionization](./production/applied-ai-06-productionization-and-gotchas.md), [harness engineering](./agents/07-harness/), [authentication and OAuth](../system-design/auth/README.md#the-flow) |
| 8. Evals and monitoring | How do I know a change did not break it before release? | [Regression harness](./evals/evals.md#regression-harness) |
| 8. Evals and monitoring | How do I see it in production? | [Observability](./observability/) |
| After the build | How do I plan and prove the delivery to a client? | [Project delivery in the agentic era](../consulting/delivery/notes.md) |

## AgentCore branch

| Piece | Note |
| --- | --- |
| Overview | [AgentCore](./cloud/amazon-bedrock/agent-core.md) |
| Runtime | [Runtime](./cloud/amazon-bedrock/agent-core-runtime.md) |
| Memory | [Memory](./cloud/amazon-bedrock/agent-core-memory.md) |
| Gateway | [Gateway](./cloud/amazon-bedrock/agent-core-gateway.md) |
| Identity | [Identity](./cloud/amazon-bedrock/agent-core-identity.md) |
| Tools | [Tools](./cloud/amazon-bedrock/agent-core-tools.md) |
| Deploying | [Deploy an agent with AgentCore](./cloud/amazon-bedrock/deploy-an-agent-with-agentcore.md) |
| Observability | [AgentCore observability](./observability/agent-core-observability.md) |
| Choosing a model | [Model selection](./cloud/amazon-bedrock/model-selection.md) |

## The learning path

The tree above is a **map**: it shows which topics connect. It does not say what to read before what. This path does. It has two parts:

1. **The core layers** (trunk, then 0 to 7). Go down them in order. Layers 2 to 5 are broken down in [RAG in detail](#rag-in-detail), [Agents in detail](#agents-in-detail), [Frameworks in detail](#frameworks-in-detail) and [Production in detail](#production-in-detail). Inside a layer, read the notes in the order listed, and read the evals note beside it.
2. **The deep track** (phases 1 to 6 and four branches). The notes added in December 2026, in the same order as the [learning progress checklist (issue #62)](https://github.com/MSF998/fde-resources/issues/62), where you tick them. Each row says which core layer to finish first. The note-by-note order and what to read before each note are in the [prerequisites tree](./prerequisites-tree.md).

Every layer, phase and branch ends with a check and a build. If you can answer the check and finish the build, move on. Read on weekdays and do the build at the weekend.

```mermaid
flowchart LR
    T[Trunk: system design] --> L0[0 Foundations]
    L0 --> L1[1 Prompting]
    L1 --> L2[2 RAG]
    L2 --> L3[3 Agents: stages 1 to 6]
    L3 --> L4[4 Frameworks]
    L4 --> L5[5 Production]
    L5 --> L6[6 Cloud and deploy]
    L6 --> L7[7 Delivery]
    L2 -.-> ON[Branch: ontologies]
    L3 -.-> P1[Phase 1: agents and tools]
    L5 --> P2[Phase 2: evals you can run]
    P2 --> P3[Phase 3: how training shapes agents]
    P3 --> AU[Branch: auth and OAuth]
    AU --> P4[Phase 4: security]
    P4 --> VC[Branches: vision, then computer use]
    L6 --> P5[Phase 5: running the platform yourself]
    P4 --> P5
    P3 --> P6[Phase 6: inference and post-training]
```

Solid arrows are the order. Dotted arrows are deep dives you read with that layer.

### The core layers

| Layer | Read in this order | Evals beside it | Done when you can | Build to prove it |
| --- | --- | --- | --- | --- |
| Trunk | 1. [AI system design](./ai-system-design.md) | none | Name the steps and say which branch each sends you to | Sketch the steps for a system you know |
| 0 | 1. [Foundations](./foundations/) | none | Explain what an LLM is, the context window, context rot, and why RAG and agents exist | Explain it aloud in two minutes |
| 1 | 1. [Prompting](./prompting/) | [Evals](./evals/evals.md): metrics, golden sets, LLM judges | Write a prompt, version it, and say how you would test it | A prompt plus a 10-case golden set |
| 2 | [RAG](./rag/README.md#the-flow), stages 1 to 8. Steps are in [RAG in detail](#rag-in-detail) below | RAG half of [RAG and agent evals](./evals/rag-and-agent-evals.md) | Decide whether you need RAG, name each stage from chunking to retrieval at scale, and answer the 150 ms to 4 s question | A small index over your own notes |
| 3 | [Agents](./agents/README.md#the-flow), stages 1 to 6, each stage's main note then its deep dives. Steps are in [Agents in detail](#agents-in-detail) below | Agent half of [RAG and agent evals](./evals/rag-and-agent-evals.md), after stage 4 | Explain the agent loop, pick a pattern, survive a crash, choose a memory strategy, and say when several agents are justified | Write the loop for one task, following [build an agent loop](./agents/07-harness/06-build-an-agent-loop.md), and mark which steps must be idempotent |
| 4 | [Frameworks](./frameworks/README.md), then build. Steps are in [Frameworks in detail](#frameworks-in-detail) below | [Evals in LangSmith](./evals/langsmith-evals.md). Re-read the agent half of [RAG and agent evals](./evals/rag-and-agent-evals.md) | Build a flow, make it stateful, connect a tool through MCP, pick between LangGraph, CrewAI and Microsoft Agent Framework, scope a small agent project with a PRD and a definition of done, and say how a model can build a UI without writing code that runs | The meeting-to-issues build in [production failure modes](./frameworks/langchain/production-failure-modes.md), then the test-each-tool-first exercise from the sales agent, then one tool result drawn as a card |
| 5 | Production. Steps are in [Production in detail](#production-in-detail) below | [Adversarial testing](./evals/adversarial-testing.md) | Name what fails (injection, loops, cost), test for it, and see it in traces | Add tracing and one injection test to your agent |
| 6 | 1. [Bedrock and AgentCore](./cloud/amazon-bedrock/). 2. [Deploying an AI service](./production/deployment-and-cicd.md). 3. [Deploy an agent with AgentCore](./cloud/amazon-bedrock/deploy-an-agent-with-agentcore.md) | none | Say where it runs and how it ships: model choice, runtime, memory, gateway, identity, containers and CI/CD | Walk the eight deployment steps on paper |
| 7 | 1. [Project delivery in the agentic era](../consulting/delivery/notes.md) | Evals are the proof in the delivery sheet | Turn a plan into checkable deliverables with named owners and evidence | Rewrite "testing is complete" as evidence |

### RAG in detail

The [RAG folder](./rag/README.md#the-flow) has nine stages. Stages 1 to 8 are layer 2 above. Stage 9 (managed RAG on AWS) comes with cloud, in layer 6.

| Stage | Layer | Read | Done when you can | Build to prove it |
| --- | --- | --- | --- | --- |
| 1 | 2 | [Foundations of RAG](./rag/notes.md) | Say what RAG is, why it exists, and name its three stages | Draw the three stages for your own documents |
| 2 | 2 | [When to use RAG](./rag/when-to-use-rag.md) | Say when retrieval is the wrong tool, and what to use instead | Decide RAG, long context or fine-tuning for one case |
| 3 | 2 | [Chunking and ingestion](./rag/chunking-and-ingestion.md) | Name four chunking strategies and when each fits, and say what metadata to store | Chunk one document two ways and compare |
| 4 | 2 | [Retrieval](./rag/retrieval.md) | Explain BM25 and embeddings, and why a reranker only runs on a short list | A small index over your own notes |
| 5 | 2 | [Retrieval at scale](./rag/retrieval-at-scale.md) | Compare pre and post filtering, KNN and ANN, and answer the 150 ms to 4 s question | Write down where the time goes in your pipeline |
| 6 | 2 | [Taxonomy and hierarchical retrieval](./rag/taxonomy.md) | Say why a narrow filter hides answers, and when to use a soft filter | Label ten documents and one query |
| 7 | 2 | [GraphRAG](./rag/graphrag.md) | Say which questions plain vector search fails on, and when a graph pays off | Sketch the entities and links for one document set |
| 8 | 2 | [RAG and agent evals](./evals/rag-and-agent-evals.md), the RAG half | Name the RAGAS metrics and find which part of a RAG system is failing | A 10-question golden set for your index |
| 9 | 6 | [Bedrock knowledge bases](./cloud/amazon-bedrock/knowledge-bases.md) | Say when managed RAG beats building your own | Compare it with your own index on paper |

After stage 6, the [ontologies branch](./ontologies/README.md#the-flow) goes deeper: graphs and logic from zero, RDF and OWL, SPARQL and SHACL, enterprise and healthcare ontologies, and how LLMs and agents use them. Read it before or alongside stage 7 (GraphRAG). Done when you can say what an ontology adds over a taxonomy, read Turtle, and query it with SPARQL. Build to prove it: a small ontology for one domain you know in Turtle, one SHACL shape, and one SPARQL query an agent could call.

The [revision sheet](./rag/revision.md) is for revising, and the [cohort session](./rag/applied-ai-02-tool-use-and-rag.md) is a deep dive to read after stage 5.

### Agents in detail

The [agents folder](./agents/README.md#the-flow) has eight stages, one numbered folder each. Inside a folder the main note is `01` and the deep dives follow in reading order. Stages 1 to 6 are layer 3 above, and their deep dives are phase 1 of the deep track. Stage 8 comes after the frameworks (layer 4), and stage 7 is part of layer 5, because each needs something from another layer.

| Stage | Layer | Read | Deep dives, in order | Done when you can | Build to prove it |
| --- | --- | --- | --- | --- | --- |
| 1 | 3 | [What an agent is](./agents/01-what-an-agent-is/01-what-is-an-agent.md#1-what-an-agent-is) | none | Name an agent's three parts, and say what AG-UI, A2A and MCP connect | Draw the three parts for one agent you know |
| 2 | 3 | [When to use an agent](./agents/02-decide/01-when-to-use-an-agent.md) | none | Decide whether a use case needs an agent, and place it on the agency spectrum | Place one use case on the spectrum |
| 3 | 3 | [Agent loops](./agents/03-loops/01-agent-loops.md): OTA, Ralph, ReAct, plan and execute | none | Choose a loop for a task and say what stops it | Write the loop for one task in plain steps |
| 4 | 3 | [Making agents robust](./agents/04-keep-it-alive/01-making-agents-robust.md): checkpoint, idempotency, human in the loop | [Goal drift](./agents/04-keep-it-alive/02-goal-drift-in-long-running-agents.md), [durable execution](./agents/04-keep-it-alive/03-durable-execution-for-agents.md) | Explain how an agent survives a crash, name four ways to add a human, and say why one workflow per turn beats one workflow for life | Mark which steps must be idempotent |
| 5 | 3 | [Agent memory](./agents/05-memory/01-agent-memory.md): types, context window, eviction, summarization | [Memory controls](./agents/05-memory/02-memory-controls.md), [memory vs cached context](./agents/05-memory/03-memory-vs-cached-context.md), [Eggshell](./agents/05-memory/04-eggshell-memory-as-a-cache.md), [search is not learning](./agents/05-memory/05-search-is-not-learning.md), [always-on agents](./agents/05-memory/06-always-on-agents.md), [persistent agent patterns](./agents/05-memory/07-persistent-agent-patterns.md) | Pick eviction, summarization or external storage for a case, and say what "forget that" must do | Choose a memory type for a support agent |
| 6 | 3 | [Several agents](./agents/06-several-agents/01-multi-agent-systems.md): orchestrator, critic, deadlock | [One agent vs many](./agents/06-several-agents/02-one-agent-vs-many.md), [swarms at scale](./agents/06-several-agents/03-swarms-at-scale.md), [group behaviour of agents](./agents/06-several-agents/04-group-behaviour-of-agents.md), [governing groups of agents](./agents/06-several-agents/05-multi-agent-governance.md) | Say when one agent is enough, and stop two agents deadlocking | Argue for one agent or many on one case |
| 7 | 5 | [Harness engineering](./agents/07-harness/README.md#the-flow): what a harness is, Claude Code, running it unsupervised, [build an agent loop](./agents/07-harness/06-build-an-agent-loop.md) | [Harness tax](./agents/07-harness/03-harness-cost.md), [loop engineering](./agents/07-harness/05-loop-engineering.md), [programmatic tool calling](./agents/07-harness/07-programmatic-tool-calling.md), [unhobbling](./agents/07-harness/08-unhobbling-harnesses.md), [AX](./agents/07-harness/09-llm-first-interfaces.md), [orchestrator pattern](./agents/07-harness/10-orchestrator-pattern.md), [sharing context](./agents/07-harness/11-sharing-context-with-subagents.md), [production primitives](./agents/07-harness/12-production-agent-primitives.md) | Name the six areas of a harness, match a symptom to an area, and write a loop with a step cap | Debug one failing agent by symptom |
| 8 | 4 | [Sales agent](./agents/08-build/01-applied-project-sales-agent.md), then [recovery agent](./agents/08-build/02-applied-project-recovery-agent.md) | none | Scope a small agent project, test each tool alone, and write a PRD with a definition of done | The test-each-tool-first exercise from the sales agent |

The harness stage is the one place to read ahead: [build an agent loop](./agents/07-harness/06-build-an-agent-loop.md) only needs stages 1 to 3, so you can write your first loop while you are still in layer 3.

Computer use builds on stage 6: see the vision and computer use row of [the deep track](#the-deep-track).

### Frameworks in detail

Layer 4 has six steps. LangChain, LangGraph and MCP each have their own stages inside their folder.

| Step | Read | Done when you can | Build to prove it |
| --- | --- | --- | --- |
| 1 | [LangChain](./frameworks/langchain/README.md#the-flow), five stages: models and messages, tool calling, structured output, agents, production | Draw the tool calling message sequence, and get checked data out of text | A chat with one tool and a typed result |
| 2 | [LangGraph](./frameworks/langgraph/README.md#the-flow), seven stages: basics, state, routing, business workflows, agents, persistence, subgraphs | Say what a reducer does, write a router, and draw the agent and tool node loop | The same tool flow as a graph with a retry loop |
| 3 | [MCP](./tools-and-mcp/model-context-protocol/README.md#the-flow), five stages: why, architecture, primitives, build, enterprise | Explain M x N versus M + N, and choose tool, resource or prompt | Run a small server, inspect it and call it from a client |
| 4 | [Choosing a framework](./frameworks/choosing-a-framework.md), then the [masterclass](./frameworks/framework-masterclass.md) | Pick between LangGraph, CrewAI and Microsoft Agent Framework for a team, and say why | Argue the choice for one use case |
| 5 | [Sales agent](./agents/08-build/01-applied-project-sales-agent.md), then [recovery agent](./agents/08-build/02-applied-project-recovery-agent.md) (agents stage 8) | Scope a small agent project, and write a PRD with a definition of done | Test each tool alone before wiring it up |
| 6 | [Generative UI](./generative-ui/notes.md) | Say how a model can build a UI without writing code that runs | One tool result drawn as a card |

[Strands Agents SDK](./frameworks/strands-agents-sdk/) is extra reading, useful if you work on AWS.

### Production in detail

Layer 5 has seven steps. Read them in order.

| Step | Read | Done when you can | Build to prove it |
| --- | --- | --- | --- |
| 1 | [Harness engineering](./agents/07-harness/) (agents stage 7) | Name the six areas of a harness and match a symptom to an area | Debug one failing agent by symptom |
| 2 | [Productionization and gotchas](./production/applied-ai-06-productionization-and-gotchas.md) | Explain graceful degradation, prompt caching and cost attribution | Write what your agent does when the model or a tool is down |
| 3 | [Architecture in layers](./production/architecture-layers.md) | Say what to add to a proof of concept, in what order, and why | Draw the layers for your own project |
| 4 | [Concepts at scale](./production/concepts-at-scale.md) | Say what changes with a real database and real traffic: context size and routing by intent | List which requests of your app need no large model |
| 5 | [Observability](./observability/) | Follow one request through a trace and diagnose by layer | Add tracing to your agent |
| 6 | [Adversarial testing](./evals/adversarial-testing.md) | Name the attack types and put the guard where the model cannot talk past it | Add one injection test |
| 7 | [Cost estimation](./cost/) | Estimate tokens, monthly cost and self-hosting break-even by hand, and present it as a range | Price your own agent with the calculator, low, expected and high |

**Worked designs, for practice at any point after layer 3:** [worked designs](./evals/worked-designs.md) and the [Applied AI cohort index](./applied-ai-cohort.md).

### The deep track

In the order of the [learning progress checklist (issue #62)](https://github.com/MSF998/fde-resources/issues/62). Open each phase in the [prerequisites tree](./prerequisites-tree.md) for its notes in order, with what to read before each. Notes marked *prerequisite* there explain background the later notes assume. Notes added after the tree was built are in its [new reads](./prerequisites-tree.md#new-reads) section and in their phase of the checklist.

| Phase or branch | Start after | Read | Done when you can | Build to prove it |
| --- | --- | --- | --- | --- |
| Phase 1: agents and tools | Layer 3, alongside it | [Phase 1](./prerequisites-tree.md#phase-1-agents-and-tools-light-on-new-background): the agents deep dives in [Agents in detail](#agents-in-detail), plus [usability heuristics](./tools-and-mcp/usability-heuristics.md), [code graphs and ASTs](./tools-and-mcp/code-graphs-and-asts.md) and [code graphs for coding agents](./tools-and-mcp/code-graphs-for-coding-agents.md) | Spot goal drift, explain durable execution and memory controls, say when one agent beats many, and design a tool with the AX heuristics | Give your agent loop a checkpoint per turn and a memory file, kill it mid-task and resume it |
| Phase 2: evals you can run | Layer 5 | [Phase 2](./prerequisites-tree.md#phase-2-evals-you-can-run) | Do error analysis, build a binary judge and measure it against your own labels, put a confidence interval on a pass rate, and grade the final state rather than the transcript | 20 real cases for your agent, a binary judge checked against your labels, and the pass rate with its interval, run on every change |
| Phase 3: how training shapes agent behaviour | Phase 2 | [Phase 3](./prerequisites-tree.md#phase-3-how-training-shapes-agent-behaviour), then [scaling laws](./foundations/scaling-laws.md), [GRPO](./foundations/grpo-group-relative-policy-optimisation.md) and [end-to-end scaling](./foundations/end-to-end-scaling.md) | Explain LoRA, reward hacking and GRPO, say why a benchmark can mislead, and say how a monitor catches a hidden mistake | Compare what your agent says it did with its tool log, and flag every mismatch |
| Branch: authentication and OAuth | Phase 3, before phase 4 | [Auth branch](../system-design/auth/README.md#the-flow), A1 to A8 | Tell sessions from tokens, validate a JWT, and pick the OAuth grant for a case | Log in to a small app with authorization code and PKCE, and validate the JWT on its API |
| Phase 4: security | The auth branch | [Phase 4](./prerequisites-tree.md#phase-4-security) | Trace an SSRF through a tool, authorise an agent action with least privilege, and explain layered defences and supply-chain attacks on agents | A permission check in front of every tool your agent calls, an allowlist for outbound URLs, and one test that proves each holds |
| Branches: vision, then computer use | Agents stage 6 and phase 4 note 18 ([authorising agent actions](./safety/authorising-agent-actions.md)) | [Vision](./vision/README.md#the-flow) V1 to V4, then [computer use and NVIDIA NOCA](./computer-use/README.md#the-flow) C1 to C9 | Say how a screenshot becomes tokens, how an agent clicks the right spot, and how NOCA keeps a computer-use agent in scope | A browser agent in a sandbox that does one task from screenshots, with an allowlist and a log of every action |
| Phase 5: running the platform yourself | Layer 6 and phase 4 | [Phase 5](./prerequisites-tree.md#phase-5-running-the-platform-yourself) | Say what self-hosting observability and an agent platform takes, and when it is worth it | Run Langfuse yourself in Docker and send your agent's traces to it |
| Phase 6: inference and post-training | Phase 3 (it only needs layer 0 and note 04, so it can move earlier) | [Phase 6](./prerequisites-tree.md#phase-6-inference-and-post-training), then the [inference folder](./inference/) | Estimate a model's GPU memory, choose a quantisation, explain the KV cache, speedups and splitting across GPUs, and name silent post-training failures | Serve a small quantised open model, measure tokens per second and memory, and check its chat template |

Two more branches sit inside the core layers: [ontologies](./ontologies/README.md#the-flow) after RAG stage 6 (see [RAG in detail](#rag-in-detail)), and [cost estimation](./cost/) as step 7 of [Production in detail](#production-in-detail).

### Why evals is spread across layers

Evals is not one block you read at once. It has three layers, and each needs different background:

| Evals note | Needs first |
| --- | --- |
| [Evals](./evals/evals.md) | Foundations only. Read it early, with prompting |
| [RAG and agent evals](./evals/rag-and-agent-evals.md) | RAG for the first half, agents for the second half |
| [Adversarial testing](./evals/adversarial-testing.md) and [Evals in LangSmith](./evals/langsmith-evals.md) | Agents and tools, then a framework |

Each of these notes now has a **Read first** line at the top that says what to read before it.

### How to use it

1. Read the trunk once.
2. Go down the layers. Do not skip a layer, but do not wait to finish everything before touching evals: read each layer's evals note after the layer it belongs to.
3. When you are in a note and a term is new, follow its **Read first** line back up.
4. If you are building something specific, jump to its layer and read the layers above it as short refreshers.
5. Start each deep-track phase once the layer in its "Start after" column is done, and tick its notes in the [learning progress checklist](https://github.com/MSF998/fde-resources/issues/62).

The order is my suggestion. Change it to match what you are building.

---

[AI Engineering](./README.md) · [Home](../README.md)
