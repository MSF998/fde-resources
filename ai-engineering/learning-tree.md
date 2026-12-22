# AI engineering tree: from system design to the branches

Start at [how to approach AI system design](./ai-system-design.md). It is the trunk. Each step of it raises a question, and each question sends you down one branch. Read the trunk first, then go down a branch only when a step needs it.

## The tree

The tree diagram lives in one place, on the [AI Engineering README](./README.md#the-tree), which also has a branch index linking every folder. This page keeps the branches in order and the learning path.

For the notes added in December 2026 (evals, security, inference and post-training), the [prerequisites tree](./prerequisites-tree.md) shows what to learn before each one and in what order.

## The branches in order

| Step in the trunk | Question it raises | Go to |
| --- | --- | --- |
| Before the trunk | What is a model, and what can it do? | [Foundations](./foundations/) |
| 2. Define good | How do I measure quality? | [Evaluation](./evals/) |
| 4. Data and context | What does the model see, and what is remembered? | [RAG](./rag/), [memory](./agents/agent-memory.md) |
| 4. Data and context | What do the business's words mean, and how do I give agents that structure? | [Ontologies](./ontologies/README.md#the-flow), after RAG stage 6 |
| 5. Components | How do I ask the model reliably? | [Prompting](./prompting/) |
| 5. Components | How does a model read an image, a screenshot or a scanned form? | [Vision models, applied](./vision/README.md#the-flow) |
| 5. Components | How does the answer become a screen? | [Generative UI](./generative-ui/) |
| 5. Components | How do tools connect? | [Tools and MCP](./tools-and-mcp/), [tool use](./rag/applied-ai-02-tool-use-and-rag.md) |
| 5. Components | Which library runs the flow? | [LangChain](./frameworks/langchain/), [LangGraph](./frameworks/langgraph/), [Strands](./frameworks/strands-agents-sdk/), [choosing a framework](./frameworks/choosing-a-framework.md), [masterclass](./frameworks/framework-masterclass.md) |
| 5. Components | Where does it run? | [Bedrock and AgentCore](./cloud/amazon-bedrock/), [deploying an AI service](./production/deployment-and-cicd.md) |
| 5. Components | What changes at real scale? | [Production](./production/): [architecture in layers](./production/architecture-layers.md), [production concepts at scale](./production/concepts-at-scale.md) |
| 7. Failures | What goes wrong and how do I limit it? | [Safety and guardrails](./safety/), [adversarial evals and prompt injection](./evals/adversarial-testing.md), [productionization](./production/applied-ai-06-productionization-and-gotchas.md), [harness engineering](./agents/harness-engineering/) |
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

The tree above is a **map**: it shows which topics connect. It does not say what to read before what. This path does. Go down the layers in order. Layers 2 to 5 are broken down in [RAG in detail](#rag-in-detail), [Agents in detail](#agents-in-detail), [Frameworks in detail](#frameworks-in-detail) and [Production in detail](#production-in-detail). Inside a layer, read the notes in the order listed, and read the evals note beside it.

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
```

Each layer ends with a check and a small build. If you can answer the check and finish the build, move on.

| Layer | Read in this order | Evals beside it | Done when you can | Build to prove it |
| --- | --- | --- | --- | --- |
| Trunk | 1. [AI system design](./ai-system-design.md) | none | Name the steps and say which branch each sends you to | Sketch the steps for a system you know |
| 0 | 1. [Foundations](./foundations/) | none | Explain what an LLM is, the context window, context rot, and why RAG and agents exist | Explain it aloud in two minutes |
| 1 | 1. [Prompting](./prompting/) | [Evals](./evals/evals.md): metrics, golden sets, LLM judges | Write a prompt, version it, and say how you would test it | A prompt plus a 10-case golden set |
| 2 | [RAG](./rag/README.md#the-flow), stages 1 to 8. Steps are in [RAG in detail](#rag-in-detail) below | RAG half of [RAG and agent evals](./evals/rag-and-agent-evals.md) | Decide whether you need RAG, name each stage from chunking to retrieval at scale, and answer the 150 ms to 4 s question | A small index over your own notes |
| 3 | [Agents](./agents/README.md#the-flow), stages 1 to 6. Steps are in [Agents in detail](#agents-in-detail) below | Agent half of [RAG and agent evals](./evals/rag-and-agent-evals.md), after stage 4 | Explain the agent loop, pick a pattern, survive a crash, choose a memory strategy, and say when several agents are justified | Write the loop for one task and mark which steps must be idempotent |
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

After stage 6, the [ontologies branch](./ontologies/README.md#the-flow) goes deeper: graphs and logic from zero, RDF and OWL, SPARQL and SHACL, enterprise and healthcare ontologies, and how LLMs and agents use them. Read it before or alongside stage 7 (GraphRAG).

The [revision sheet](./rag/revision.md) is for revising, and the [cohort session](./rag/applied-ai-02-tool-use-and-rag.md) is a deep dive to read after stage 5.

### Agents in detail

The [agents folder](./agents/README.md#the-flow) has eight stages, one note each. Stages 1 to 6 are layer 3 above. Stage 8 comes after the frameworks (layer 4), and stage 7 is part of layer 5, because each needs something from another layer.

| Stage | Layer | Read | Done when you can | Build to prove it |
| --- | --- | --- | --- | --- |
| 1 | 3 | [What an agent is](./agents/what-is-an-agent.md#1-what-an-agent-is) | Name an agent's three parts, and say what AG-UI, A2A and MCP connect | Draw the three parts for one agent you know |
| 2 | 3 | [When to use an agent](./agents/when-to-use-an-agent.md) | Decide whether a use case needs an agent, and place it on the agency spectrum | Place one use case on the spectrum |
| 3 | 3 | [Agent loops](./agents/agent-loops.md): OTA, Ralph, ReAct, plan and execute | Choose a loop for a task and say what stops it | Write the loop for one task in plain steps |
| 4 | 3 | [Making agents robust](./agents/making-agents-robust.md): checkpoint, idempotency, human in the loop | Explain how an agent survives a crash, and name four ways to add a human | Mark which steps must be idempotent |
| 5 | 3 | [Agent memory](./agents/agent-memory.md): types, context window, eviction, summarization | Pick eviction, summarization or external storage for a case | Choose a memory type for a support agent |
| 6 | 3 | [Several agents](./agents/multi-agent-systems.md): orchestrator, critic, deadlock | Say when one agent is enough, and stop two agents deadlocking | Argue for one agent or many on one case |
| 7 | 5 | [Harness engineering](./agents/harness-engineering/) | Name the six areas of a harness and match a symptom to an area | Debug one failing agent by symptom |
| 8 | 4 | [Sales agent](./agents/applied-project-sales-agent.md), then [recovery agent](./agents/applied-project-recovery-agent.md) | Scope a small agent project, test each tool alone, and write a PRD with a definition of done | The test-each-tool-first exercise from the sales agent |

After stage 6 and [authorising agent actions](./safety/authorising-agent-actions.md), the [computer use branch](./computer-use/README.md#the-flow) shows how an agent operates a desktop, browser and terminal, and how NVIDIA's NOCA keeps it in scope. If vision models are new, read the [vision branch](./vision/README.md#the-flow) first (how an image becomes tokens, how a vision-language model is built, grounding a point on the screen, OCR versus vision models). Then three prerequisites from zero (how agents see and act, transactions, sandboxes), then NOCA's architecture, runtime, controllers, security model, results and FDE use.

### Frameworks in detail

Layer 4 has six steps. LangChain, LangGraph and MCP each have their own stages inside their folder.

| Step | Read | Done when you can | Build to prove it |
| --- | --- | --- | --- |
| 1 | [LangChain](./frameworks/langchain/README.md#the-flow), five stages: models and messages, tool calling, structured output, agents, production | Draw the tool calling message sequence, and get checked data out of text | A chat with one tool and a typed result |
| 2 | [LangGraph](./frameworks/langgraph/README.md#the-flow), seven stages: basics, state, routing, business workflows, agents, persistence, subgraphs | Say what a reducer does, write a router, and draw the agent and tool node loop | The same tool flow as a graph with a retry loop |
| 3 | [MCP](./tools-and-mcp/model-context-protocol/README.md#the-flow), five stages: why, architecture, primitives, build, enterprise | Explain M x N versus M + N, and choose tool, resource or prompt | Run a small server, inspect it and call it from a client |
| 4 | [Choosing a framework](./frameworks/choosing-a-framework.md), then the [masterclass](./frameworks/framework-masterclass.md) | Pick between LangGraph, CrewAI and Microsoft Agent Framework for a team, and say why | Argue the choice for one use case |
| 5 | [Sales agent](./agents/applied-project-sales-agent.md), then [recovery agent](./agents/applied-project-recovery-agent.md) (agents stage 8) | Scope a small agent project, and write a PRD with a definition of done | Test each tool alone before wiring it up |
| 6 | [Generative UI](./generative-ui/notes.md) | Say how a model can build a UI without writing code that runs | One tool result drawn as a card |

[Strands Agents SDK](./frameworks/strands-agents-sdk/) is extra reading, useful if you work on AWS.

### Production in detail

Layer 5 has seven steps. Read them in order.

| Step | Read | Done when you can | Build to prove it |
| --- | --- | --- | --- |
| 1 | [Harness engineering](./agents/harness-engineering/) (agents stage 7) | Name the six areas of a harness and match a symptom to an area | Debug one failing agent by symptom |
| 2 | [Productionization and gotchas](./production/applied-ai-06-productionization-and-gotchas.md) | Explain graceful degradation, prompt caching and cost attribution | Write what your agent does when the model or a tool is down |
| 3 | [Architecture in layers](./production/architecture-layers.md) | Say what to add to a proof of concept, in what order, and why | Draw the layers for your own project |
| 4 | [Concepts at scale](./production/concepts-at-scale.md) | Say what changes with a real database and real traffic: context size and routing by intent | List which requests of your app need no large model |
| 5 | [Observability](./observability/) | Follow one request through a trace and diagnose by layer | Add tracing to your agent |
| 6 | [Adversarial testing](./evals/adversarial-testing.md) | Name the attack types and put the guard where the model cannot talk past it | Add one injection test |
| 7 | [Cost estimation](./cost/) | Estimate tokens, monthly cost and self-hosting break-even by hand, and present it as a range | Price your own agent with the calculator, low, expected and high |

**Worked designs, for practice at any point after layer 3:** [worked designs](./evals/worked-designs.md) and the [Applied AI cohort index](./applied-ai-cohort.md).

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

The order is my suggestion. Change it to match what you are building.

---

[AI Engineering](./README.md) · [Home](../README.md)
