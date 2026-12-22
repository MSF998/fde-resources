# AI engineering tree: from system design to the branches

Start at [how to approach AI system design](./ai-system-design.md). It is the trunk. Each step of it raises a question, and each question sends you down one branch. Read the trunk first, then go down a branch only when a step needs it.

## The tree

The tree diagram lives in one place, on the [AI Engineering README](./README.md#the-tree), which also has a branch index linking every folder. This page keeps the branches in order and the learning path.

The notes added in December 2026 (agents deep dives, evals, security, the platform, inference and post-training, and the ontologies, vision and computer use branches) are in [the deep track](#the-deep-track) of the learning path. The [prerequisites tree](#the-prerequisites-tree-note-by-note) shows what to learn before each one.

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
2. **The deep track** (phases 1 to 6 and four branches). The notes added in December 2026, in the same order as the [learning progress checklist (issue #62)](https://github.com/MSF998/fde-resources/issues/62), where you tick them. Each row says which core layer to finish first. The note-by-note order and what to read before each note are in the [prerequisites tree](#the-prerequisites-tree-note-by-note).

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

In the order of the [learning progress checklist (issue #62)](https://github.com/MSF998/fde-resources/issues/62). Open each phase in the [prerequisites tree](#the-prerequisites-tree-note-by-note) for its notes in order, with what to read before each. Notes marked *prerequisite* there explain background the later notes assume. Notes added after the tree was built are in its [new reads](#new-reads) section and in their phase of the checklist.

| Phase or branch | Start after | Read | Done when you can | Build to prove it |
| --- | --- | --- | --- | --- |
| Phase 1: agents and tools | Layer 3, alongside it | [Phase 1](#phase-1-agents-and-tools-light-on-new-background): the agents deep dives in [Agents in detail](#agents-in-detail), plus [usability heuristics](./tools-and-mcp/usability-heuristics.md), [code graphs and ASTs](./tools-and-mcp/code-graphs-and-asts.md) and [code graphs for coding agents](./tools-and-mcp/code-graphs-for-coding-agents.md) | Spot goal drift, explain durable execution and memory controls, say when one agent beats many, and design a tool with the AX heuristics | Give your agent loop a checkpoint per turn and a memory file, kill it mid-task and resume it |
| Phase 2: evals you can run | Layer 5 | [Phase 2](#phase-2-evals-you-can-run) | Do error analysis, build a binary judge and measure it against your own labels, put a confidence interval on a pass rate, and grade the final state rather than the transcript | 20 real cases for your agent, a binary judge checked against your labels, and the pass rate with its interval, run on every change |
| Phase 3: how training shapes agent behaviour | Phase 2 | [Phase 3](#phase-3-how-training-shapes-agent-behaviour), then [scaling laws](./foundations/scaling-laws.md), [GRPO](./foundations/grpo-group-relative-policy-optimisation.md) and [end-to-end scaling](./foundations/end-to-end-scaling.md) | Explain LoRA, reward hacking and GRPO, say why a benchmark can mislead, and say how a monitor catches a hidden mistake | Compare what your agent says it did with its tool log, and flag every mismatch |
| Branch: authentication and OAuth | Phase 3, before phase 4 | [Auth branch](../system-design/auth/README.md#the-flow), A1 to A8 | Tell sessions from tokens, validate a JWT, and pick the OAuth grant for a case | Log in to a small app with authorization code and PKCE, and validate the JWT on its API |
| Phase 4: security | The auth branch | [Phase 4](#phase-4-security) | Trace an SSRF through a tool, authorise an agent action with least privilege, and explain layered defences and supply-chain attacks on agents | A permission check in front of every tool your agent calls, an allowlist for outbound URLs, and one test that proves each holds |
| Branches: vision, then computer use | Agents stage 6 and phase 4 note 18 ([authorising agent actions](./safety/authorising-agent-actions.md)) | [Vision](./vision/README.md#the-flow) V1 to V4, then [computer use and NVIDIA NOCA](./computer-use/README.md#the-flow) C1 to C9 | Say how a screenshot becomes tokens, how an agent clicks the right spot, and how NOCA keeps a computer-use agent in scope | A browser agent in a sandbox that does one task from screenshots, with an allowlist and a log of every action |
| Phase 5: running the platform yourself | Layer 6 and phase 4 | [Phase 5](#phase-5-running-the-platform-yourself) | Say what self-hosting observability and an agent platform takes, and when it is worth it | Run Langfuse yourself in Docker and send your agent's traces to it |
| Phase 6: inference and post-training | Phase 3 (it only needs layer 0 and note 04, so it can move earlier) | [Phase 6](#phase-6-inference-and-post-training), then the [inference folder](./inference/) | Estimate a model's GPU memory, choose a quantisation, explain the KV cache, speedups and splitting across GPUs, and name silent post-training failures | Serve a small quantised open model, measure tokens per second and memory, and check its chat template |

Two more branches sit inside the core layers: [ontologies](./ontologies/README.md#the-flow) after RAG stage 6 (see [RAG in detail](#rag-in-detail)), and [cost estimation](./cost/) as step 7 of [Production in detail](#production-in-detail).

### The prerequisites tree: note by note

What to read before each deep-track note. Built on 20 December 2026 from 29 notes that arrived as pull requests and were merged together. Each was read in full. Every term it uses that it does not explain was checked against the rest of this tree. A term that was not explained properly got a prerequisite note. Each prerequisite note's own prerequisites were traced the same way, until every branch reached a note that was already here or everyday developer knowledge (HTTP, JSON, Python, SQL, git basics, Docker).

Result: **30 prerequisite notes**, numbered so that every note comes after the notes it depends on, and the 29 notes in **6 phases**. Progress is ticked in the [learning progress checklist (issue #62)](https://github.com/MSF998/fde-resources/issues/62). Every note added here starts with **Status: unreviewed** until it has been read.

#### How to use the prerequisites tree

1. Go through the phases in order. Inside a phase, read the prerequisite notes, then the notes, in the order listed.
2. Before each note, read the prerequisite notes it needs (column "Read first").
3. Each prerequisite note has a worked example, an interview line and a Quick Q&A. Answer the Q&A from memory before moving on.
4. Tick each note in the learning progress issue when done, and remove its **Status: unreviewed** line.

#### The prerequisite diagram

Arrows point from a prerequisite to what it unlocks. Grey boxes are notes that were already in the tree.

```mermaid
flowchart LR
    classDef main fill:#eee,stroke:#999,color:#333

    M1[existing: foundations notes and transformers]:::main
    M2[existing: evals, LLM judge, retrieval precision and recall]:::main
    M3[existing: CI/CD, deployment]:::main
    M4[existing: MCP auth, AgentCore identity, DNS, HTTP]:::main
    M5[existing: mini inference engine, prompt caching]:::main
    M6[existing: tracing, observability]:::main
    M7[existing: multi-agent systems, graphRAG, UI/UX]:::main

    M7 --> N01[01 Usability heuristics]
    M7 --> N02[02 Group behaviour of agents]
    M7 --> N03[03 Code graphs and ASTs]

    M1 --> N04[04 How models are trained]
    M2 --> N05[05 Statistics for evals]
    M2 --> N06[06 Classifier metrics]
    N04 --> N07[07 Prompt optimisation and data flywheels]
    N06 --> N07
    M3 --> N08[08 Git and GitHub beyond basics]
    M3 --> N09[09 Testing beyond unit tests]
    N08 --> N09
    N04 --> N10[10 Benchmarks and contamination]
    N05 --> N10
    M2 --> N11[11 Incidents and vulnerability IDs]

    N04 --> N12[12 Fine-tuning and LoRA]
    N12 --> N13[13 Reinforcement learning and reward hacking]
    N10 --> N13
    N06 --> N14[14 Interpretability and monitors]
    N13 --> N14

    M4 --> N15[15 Network basics for security]
    N15 --> N16[16 OAuth in depth]
    M4 --> N16
    N15 --> N17[17 SSRF and the confused deputy]
    N16 --> N18[18 Authorising agent actions]
    N17 --> N18
    N18 --> N19[19 Database-level permissions]
    N08 --> N20[20 Supply-chain attacks on agents]
    N11 --> N20
    N18 --> N20

    M6 --> N21[21 Self-hosting observability]
    N15 --> N21
    N21 --> N22[22 Self-hosting agent platforms]
    N16 --> N22

    M1 --> N23[23 Tokens, IDs and decoding]
    N23 --> N24[24 Chat templates and prompt parity]
    M5 --> N24
    M1 --> N25[25 GPU memory and precision]
    M5 --> N25
    N25 --> N26[26 Quantisation methods]
    N04 --> N26
    N25 --> N27[27 Attention variants and MoE]
    N27 --> N28[28 Inference speedups]
    N27 --> N29[29 Splitting models across GPUs]
    N12 --> N30[30 Serving fine-tuned and quantised models]
    N24 --> N30
    N26 --> N30
```

The longest chain is the one behind #58: foundations, then 04 (training), 12 (LoRA), 23 (tokens), 24 (chat templates), 25 (GPU memory), 26 (quantisation), 30 (serving), then #58.

#### The order, by phase

##### Phase 1: Agents and tools (light on new background)

| Order | # | Note | Read first |
| --- | --- | --- | --- |
| 1 | #59 | [Goal drift in long-running agents](./agents/04-keep-it-alive/02-goal-drift-in-long-running-agents.md) | nothing new |
| 2 | #29 | [Designing tools for agents (AX)](./agents/07-harness/09-llm-first-interfaces.md) | [01](./tools-and-mcp/usability-heuristics.md) |
| 3 | #24 | [Governing groups of agents](./agents/06-several-agents/05-multi-agent-governance.md) | [02](./agents/06-several-agents/04-group-behaviour-of-agents.md) |
| 4 | #60 | [Code graphs for coding agents](./tools-and-mcp/code-graphs-for-coding-agents.md) | [03](./tools-and-mcp/code-graphs-and-asts.md) |

##### Phase 2: Evals you can run

| Order | # | Note | Read first |
| --- | --- | --- | --- |
| 5 | #33 | [Grade the final state](./evals/grade-the-final-state.md) | nothing new |
| 6 | #30 | [Evals FAQ: error analysis, binary judges](./evals/evals-faq.md) | [04](./foundations/how-models-are-trained.md), [06](./evals/classifier-metrics.md), [07](./prompting/prompt-optimisation-and-data-flywheels.md) |
| 7 | #34 | [Real-session evals](./evals/real-session-evals.md) | [05](./evals/statistics-for-evals.md), [08](./production/git-and-github-beyond-basics.md) |
| 8 | #35 | [Measuring agent reliability](./evals/measuring-agent-reliability.md) | [05](./evals/statistics-for-evals.md), [09](./production/testing-beyond-unit-tests.md) |
| 9 | #32 | [Postmortems as evals](./evals/postmortems-as-evals.md) | [09](./production/testing-beyond-unit-tests.md), [10](./evals/benchmarks-and-contamination.md), [11](./safety/incidents-and-vulnerability-ids.md) |

##### Phase 3: How training shapes agent behaviour

| Order | # | Note | Read first |
| --- | --- | --- | --- |
| 10 | #31 | [Flawed benchmarks (after #30)](./evals/flawed-benchmarks.md) | [10](./evals/benchmarks-and-contamination.md), [12](./foundations/fine-tuning-and-lora.md), [13](./foundations/reinforcement-learning-and-reward-hacking.md) |
| 11 | #36 | [Agent action reporting](./evals/agent-action-reporting.md) | [13](./foundations/reinforcement-learning-and-reward-hacking.md) |
| 12 | #37 | [Concealed mistakes](./evals/concealed-mistakes.md) | [14](./evals/interpretability-and-monitors.md) |
| 13 | #38 | [Guardrails for multi-agent coding loops](./evals/guardrails-for-coding-loops.md) | [02](./agents/06-several-agents/04-group-behaviour-of-agents.md), [03](./tools-and-mcp/code-graphs-and-asts.md), [09](./production/testing-beyond-unit-tests.md), [10](./evals/benchmarks-and-contamination.md) |
| 14 | #26 | [Stanford CS 329Z study map](./agents/cs329z-agentic-systems-course.md) | [07](./prompting/prompt-optimisation-and-data-flywheels.md), [10](./evals/benchmarks-and-contamination.md) |

##### Phase 4: Security

| Order | # | Note | Read first |
| --- | --- | --- | --- |
| 15 | #41 | [SSRF in MCP servers](./safety/ssrf-in-mcp-servers.md) | [15](./safety/network-basics-for-security.md), [17](./safety/ssrf-and-confused-deputy.md) |
| 16 | #42 | [MCP OAuth across clients](./safety/mcp-oauth-across-clients.md) | [16](./safety/oauth-in-depth.md) |
| 17 | #40 | [State of MCP security](./safety/state-of-mcp-security.md) | [16](./safety/oauth-in-depth.md), [18](./safety/authorising-agent-actions.md) |
| 18 | #44 | [Layered agent security](./safety/layered-agent-security.md) | [18](./safety/authorising-agent-actions.md) |
| 19 | #47 | [Agent privilege escalation](./safety/agent-privilege-escalation.md) | [18](./safety/authorising-agent-actions.md) |
| 20 | #43 | [MCP guard inside MySQL](./safety/mcp-inside-mysql.md) | [19](./safety/database-level-permissions.md) |
| 21 | #45 | [LiteLLM key exposure](./safety/litellm-key-exposure.md) | [20](./safety/supply-chain-attacks-on-agents.md) |
| 22 | #46 | [Agent config worms](./safety/agent-config-worms.md) | [20](./safety/supply-chain-attacks-on-agents.md) |
| 23 | #6 | [Running Claude Code unsupervised](./agents/07-harness/04-claude-code-best-practices.md) | [08](./production/git-and-github-beyond-basics.md), [09](./production/testing-beyond-unit-tests.md), [18](./safety/authorising-agent-actions.md) |

##### Phase 5: Running the platform yourself

| Order | # | Note | Read first |
| --- | --- | --- | --- |
| 24 | #39 | [Self-hosted Langfuse](./observability/self-hosted-langfuse.md) | [21](./observability/self-hosting-observability.md) |
| 25 | #52 | [Self-hosted Managed Agents](./cloud/self-hosted-managed-agents.md) | [22](./cloud/self-hosting-agent-platforms.md) |

##### Phase 6: Inference and post-training

| Order | # | Note | Read first |
| --- | --- | --- | --- |
| 26 | #49 | [Inference memory calculator](./inference/inference-memory-calculator.md) | [25](./inference/gpu-memory-and-precision.md), [27](./inference/attention-variants-and-moe.md) |
| 27 | #57 | [Dates in chat templates break the prompt cache](./inference/prompt-cache-dates-in-chat-templates.md) | [23](./foundations/tokens-ids-and-decoding.md), [24](./inference/chat-templates-and-prompt-parity.md) |
| 28 | #48 | [LLM inference techniques](./inference/llm-inference-techniques.md) | [28](./inference/inference-speedups.md), [29](./inference/splitting-models-across-gpus.md) |
| 29 | #58 | [Silent post-training failures](./foundations/silent-post-training-failures.md) | [26](./inference/quantisation-methods.md), [30](./inference/serving-fine-tuned-and-quantised-models.md) (and everything before them) |

Phase 6 can move to the front: its notes depend only on notes that were already here and on note 04.

#### Prerequisite notes, in reading order

| # | Note | Needed for |
| --- | --- | --- |
| 01 | [Usability heuristics](./tools-and-mcp/usability-heuristics.md) | #29 |
| 02 | [Group behaviour of agents](./agents/06-several-agents/04-group-behaviour-of-agents.md) | #24, #38 |
| 03 | [Code graphs and ASTs](./tools-and-mcp/code-graphs-and-asts.md) | #60, #38 |
| 04 | [How models are trained](./foundations/how-models-are-trained.md) | #30, #38, #58 |
| 05 | [Statistics for evals](./evals/statistics-for-evals.md) | #31, #32, #34, #35, #38 |
| 06 | [Classifier metrics](./evals/classifier-metrics.md) | #30, #37, #38 |
| 07 | [Prompt optimisation and data flywheels](./prompting/prompt-optimisation-and-data-flywheels.md) | #26, #30 |
| 08 | [Git and GitHub beyond basics](./production/git-and-github-beyond-basics.md) | #6, #32, #34, #36, #37, #46 |
| 09 | [Testing beyond unit tests](./production/testing-beyond-unit-tests.md) | #6, #32, #35, #38 |
| 10 | [Benchmarks and contamination](./evals/benchmarks-and-contamination.md) | #26, #31, #32, #36, #38 |
| 11 | [Incidents and vulnerability IDs](./safety/incidents-and-vulnerability-ids.md) | #32, #40, #41, #45, #46 |
| 12 | [Fine-tuning and LoRA](./foundations/fine-tuning-and-lora.md) | #58 |
| 13 | [Reinforcement learning and reward hacking](./foundations/reinforcement-learning-and-reward-hacking.md) | #31, #36, #37, #38 |
| 14 | [Interpretability and monitors](./evals/interpretability-and-monitors.md) | #37 |
| 15 | [Network basics for security](./safety/network-basics-for-security.md) | #39, #41, #42, #45 |
| 16 | [OAuth in depth](./safety/oauth-in-depth.md) | #40, #42, #44, #52 |
| 17 | [SSRF and the confused deputy](./safety/ssrf-and-confused-deputy.md) | #41, #42, #44, #47 |
| 18 | [Authorising agent actions](./safety/authorising-agent-actions.md) | #6, #40, #44, #47, #52 |
| 19 | [Database-level permissions](./safety/database-level-permissions.md) | #43 |
| 20 | [Supply-chain attacks on agents](./safety/supply-chain-attacks-on-agents.md) | #45, #46, #47 |
| 21 | [Self-hosting observability](./observability/self-hosting-observability.md) | #39 |
| 22 | [Self-hosting agent platforms](./cloud/self-hosting-agent-platforms.md) | #52 |
| 23 | [Tokens, IDs and decoding](./foundations/tokens-ids-and-decoding.md) | #57, #58 |
| 24 | [Chat templates and prompt parity](./inference/chat-templates-and-prompt-parity.md) | #57, #58 |
| 25 | [GPU memory and precision](./inference/gpu-memory-and-precision.md) | #48, #49, #58 |
| 26 | [Quantisation methods](./inference/quantisation-methods.md) | #49, #58 |
| 27 | [Attention variants and MoE](./inference/attention-variants-and-moe.md) | #48, #49, #57 |
| 28 | [Inference speedups](./inference/inference-speedups.md) | #48 |
| 29 | [Splitting models across GPUs](./inference/splitting-models-across-gpus.md) | #48 |
| 30 | [Serving fine-tuned and quantised models](./inference/serving-fine-tuned-and-quantised-models.md) | #58 |

#### New reads

Notes added after the tree was built, with their own prerequisites.

| Note | Read first |
| --- | --- |
| [Calibrated probabilities](./evals/calibrated-probabilities.md) (prerequisite) | [06](./evals/classifier-metrics.md), [05](./evals/statistics-for-evals.md), [23](./foundations/tokens-ids-and-decoding.md) |
| [System One models and Jev](./foundations/system-one-models-jev.md) | [Calibrated probabilities](./evals/calibrated-probabilities.md), [06](./evals/classifier-metrics.md), [23](./foundations/tokens-ids-and-decoding.md) |
| [Eggshell: memory as a cache](./agents/05-memory/04-eggshell-memory-as-a-cache.md) | [Agent memory](./agents/05-memory/01-agent-memory.md), [Memory vs cached context](./agents/05-memory/03-memory-vs-cached-context.md), [Persistent agent patterns](./agents/05-memory/07-persistent-agent-patterns.md) |
| [Linear and sparse attention](./inference/linear-and-sparse-attention.md) (prerequisite) | [27](./inference/attention-variants-and-moe.md), [25](./inference/gpu-memory-and-precision.md) |
| [Mistral 5 architecture](./inference/mistral-5-architecture.md) | [Linear and sparse attention](./inference/linear-and-sparse-attention.md), [27](./inference/attention-variants-and-moe.md), [Inference memory](./inference/inference-memory-calculator.md) |
| [Scaling laws](./foundations/scaling-laws.md) (prerequisite) | [04](./foundations/how-models-are-trained.md) |
| [End-to-end scaling favours smaller models](./foundations/end-to-end-scaling.md) | [Scaling laws](./foundations/scaling-laws.md), [04](./foundations/how-models-are-trained.md), [13](./foundations/reinforcement-learning-and-reward-hacking.md), [GRPO](./foundations/grpo-group-relative-policy-optimisation.md) |
| [The rise and fall of hallucinated citations](./evals/hallucinated-citations.md) | [06](./evals/classifier-metrics.md), [05](./evals/statistics-for-evals.md), [10](./evals/benchmarks-and-contamination.md) |

#### Cost estimation

Added on 21 December 2026 as a branch of its own: [cost estimation](./cost/). It is step 7 of [Production in detail](#production-in-detail). Read in order; the [calculator](./cost/cost_calculator.py) reproduces every example.

| Order | Note | Read first |
| --- | --- | --- |
| 1 | [Counting tokens](./cost/01-counting-tokens.md) | [23](./foundations/tokens-ids-and-decoding.md) |
| 2 | [API pricing: input, output, cache and batch](./cost/02-api-pricing-and-discounts.md) | 1 |
| 3 | [Worked examples: triage bot, RAG chatbot, agent](./cost/03-worked-examples.md) | 1, 2 |
| 4 | [Embeddings and vector database costs](./cost/04-embeddings-and-vector-db-costs.md) | 2 |
| 5 | [Self-hosting vs the API](./cost/05-self-hosting-vs-api.md) | 2, [25](./inference/gpu-memory-and-precision.md), [inference memory](./inference/inference-memory-calculator.md) |
| 6 | [AWS costs around the model](./cost/06-aws-costs-around-the-model.md) | 2 |
| 7 | [Presenting a cost estimate to a client](./cost/07-presenting-an-estimate.md) | 1 to 6 |
| 8 | [Monitoring cost once live, and cutting it](./cost/08-monitoring-and-cutting-cost.md) | 1 to 7 |

#### Ontologies

Added on 21 December 2026 as a branch of its own: [ontologies](./ontologies/README.md#the-flow). Notes O1 and O2 are prerequisites written from zero; each later note needs the ones listed.

| Order | Note | Read first |
| --- | --- | --- |
| O1 | [Graphs and triples](./ontologies/graphs-and-triples.md) (prerequisite) | nothing new |
| O2 | [Sets and logic for ontologies](./ontologies/sets-and-logic-for-ontologies.md) (prerequisite) | O1 |
| O3 | [What an ontology is](./ontologies/what-is-an-ontology.md) | O1, O2, [taxonomy](./rag/taxonomy.md) |
| O4 | [RDF, RDFS and Turtle](./ontologies/rdf-rdfs-and-turtle.md) | O3 |
| O5 | [OWL and reasoning](./ontologies/owl-and-reasoning.md) | O2, O4 |
| O6 | [SPARQL and SHACL](./ontologies/sparql-and-shacl.md) | O4 (O5 helps) |
| O7 | [Enterprise ontologies and semantic layers](./ontologies/enterprise-ontologies-and-semantic-layers.md) | O3, [Unity Ontology article note](./rag/unity-ontology-context-layer.md) |
| O8 | [Healthcare ontologies](./ontologies/healthcare-ontologies.md) | O3, O5 |
| O9 | [Ontologies with LLMs](./ontologies/ontologies-with-llms.md) | O6, [GraphRAG](./rag/graphrag.md) |
| O10 | [Ontologies as agent context](./ontologies/ontologies-as-agent-context.md) | O7, O9, [18](./safety/authorising-agent-actions.md) |
| O11 | [Designing an ontology as an FDE](./ontologies/designing-an-ontology-as-an-fde.md) | all of the above |

#### Authentication and OAuth

Added on 22 December 2026 as a branch of its own: [auth](../system-design/auth/README.md#the-flow). Read it after phase 3 and before [OAuth in depth](./safety/oauth-in-depth.md) (note 16, phase 4), which is the MCP-specific version. Notes A1 to A3 are prerequisites written from zero.

| Order | Note | Read first |
| --- | --- | --- |
| A1 | [Sessions, cookies and CSRF](../system-design/auth/01-sessions-cookies-and-csrf.md) (prerequisite) | nothing new |
| A2 | [Hashes, signatures and TLS](../system-design/auth/02-hashes-signatures-and-tls.md) (prerequisite) | A1 |
| A3 | [JWTs and token validation](../system-design/auth/03-jwts-and-token-validation.md) (prerequisite) | A2 |
| A4 | [OAuth: the problem, roles and tokens](../system-design/auth/04-oauth-roles-and-tokens.md) | A1 to A3 |
| A5 | [Grant types](../system-design/auth/05-grant-types.md) | A4 |
| A6 | [OpenID Connect, SSO and SAML](../system-design/auth/06-openid-connect-and-sso.md) | A5 |
| A7 | [Attacks and mitigations](../system-design/auth/07-attacks-and-mitigations.md) | A5, A6 |
| A8 | [OAuth in system design and AI systems](../system-design/auth/08-oauth-in-system-design-and-ai.md) | A1 to A7 |

#### Vision models, applied

Added on 22 December 2026 as a branch of its own: [vision models](./vision/README.md#the-flow), the prerequisites for computer use (V1 to V3) and for document work (V4). Applied only: no CNNs, no training vision models, no image generation.

| Order | Note | Read first |
| --- | --- | --- |
| V1 | [How an image becomes tokens](./vision/01-how-an-image-becomes-tokens.md) (prerequisite) | [Transformers](./foundations/transformers.md), sections 2 to 4 |
| V2 | [How a vision-language model is built](./vision/02-how-a-vision-language-model-is-built.md) (prerequisite) | V1 ([12](./foundations/fine-tuning-and-lora.md) helps for section 4) |
| V3 | [Pointing at the screen: grounding](./vision/03-pointing-at-the-screen-grounding.md) (prerequisite) | V2 |
| V4 | [OCR versus vision models, and image costs](./vision/04-ocr-vs-vision-models-and-image-costs.md) (prerequisite) | V2, [counting tokens](./cost/01-counting-tokens.md), [API pricing](./cost/02-api-pricing-and-discounts.md) |

#### Computer use and NVIDIA NOCA

Added on 22 December 2026 as a branch of its own: [computer use](./computer-use/README.md#the-flow). Notes C1 to C3 are prerequisites written from zero, after the vision notes V1 to V3; each later note needs the ones listed.

| Order | Note | Read first |
| --- | --- | --- |
| C1 | [How computer-use agents see and act](./computer-use/01-how-computer-use-agents-see-and-act.md) (prerequisite) | [What an agent is](./agents/01-what-an-agent-is/01-what-is-an-agent.md), [agent loops](./agents/03-loops/01-agent-loops.md), V1 to V3 |
| C2 | [Transactions for agent actions](./computer-use/02-transactions-for-agent-actions.md) (prerequisite) | C1, [making agents robust](./agents/04-keep-it-alive/01-making-agents-robust.md) |
| C3 | [Sandboxes, egress and credential brokers](./computer-use/03-sandboxes-egress-and-credential-brokers.md) (prerequisite) | [18](./safety/authorising-agent-actions.md), [hashes, signatures and TLS](../system-design/auth/02-hashes-signatures-and-tls.md) |
| C4 | [NOCA architecture](./computer-use/04-noca-architecture.md) | C1, C3 |
| C5 | [Task runtime](./computer-use/05-noca-task-runtime.md) | C2, C4 |
| C6 | [Controllers](./computer-use/06-noca-controllers.md) | C1, C2, C4 |
| C7 | [Security model](./computer-use/07-noca-security-model.md) | C3, C4, C6, [17](./safety/ssrf-and-confused-deputy.md) |
| C8 | [Results and measuring](./computer-use/08-noca-results-and-measuring.md) | C5, C7, [10](./evals/benchmarks-and-contamination.md) |
| C9 | [Computer use as an FDE](./computer-use/09-computer-use-as-an-fde.md) | C4 to C8, V4 |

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
