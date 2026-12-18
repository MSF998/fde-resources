# AI engineering tree: from system design to the branches

Start at [how to approach AI system design](./ai-system-design.md). It is the trunk. Each step of it raises a question, and each question sends you down one branch. Read the trunk first, then go down a branch only when a step needs it.

## The tree

```mermaid
flowchart LR
    ROOT[AI system design] --> S2[2. Define good]
    ROOT --> S3[3. Pick the shape]
    ROOT --> S4[4. Data and context]
    ROOT --> S5[5. Components]
    ROOT --> S7[7. Failures]
    ROOT --> S8[8. Evals and monitoring]

    S2 --> EV[Evaluation]
    S8 --> EV
    S8 --> OB[Observability]
    ROOT --> DL[Delivery to a client]

    S3 --> RAG[RAG]
    S3 --> AG[Agents]
    AG --> MEM[Memory]
    AG --> MA[Multi-agent]
    AG --> HE[Harness engineering]
    AG --> PAT[Agentic patterns]
    AG --> APP[Applied projects: sales and recovery agents]

    S4 --> RAG
    S4 --> MEM

    S5 --> PR[Prompting]
    S5 --> TOOL[Tools and MCP]
    S5 --> FW[Frameworks]
    FW --> LC[LangChain]
    FW --> LG[LangGraph]
    FW --> ST[Strands]
    FW --> CH[Choosing a framework and masterclass]
    S5 --> CL[Cloud]
    CL --> BR[Bedrock model selection]
    CL --> DEP[Deploying and CI/CD]
    S5 --> SC[Production layers and scale]
    CL --> AC[AgentCore]
    AC --> ACR[Runtime]
    AC --> ACM[Memory]
    AC --> ACG[Gateway]
    AC --> ACI[Identity]
    AC --> ACT[Tools]

    S7 --> SAFE[Safety and guardrails]
    S7 --> PR
```

## The branches in order

| Step in the trunk | Question it raises | Go to |
| --- | --- | --- |
| Before the trunk | What is a model, and what can it do? | [Foundations](./foundations/) |
| 2. Define good | How do I measure quality? | [Evaluation](./evals/) |
| 3. Pick the shape | Does it need documents? | [RAG](./rag/) |
| 3. Pick the shape | Does the model choose the steps? | [Agents](./agents/), [agentic patterns](./agents/agentic-patterns.md) |
| 3. Pick the shape | Do I need several agents? | [Several agents](./agents/applied-ai-04-memory-and-multi-agent.md#part-2-several-agents-stage-5) |
| 3. Pick the shape | How do I scope and build a real agent project? | [Sales agent](./agents/applied-project-sales-agent.md), [recovery agent with PRD.md and architecture.md](./agents/applied-project-recovery-agent.md) |
| 4. Data and context | What does the model see, and what is remembered? | [RAG](./rag/), [memory](./agents/applied-ai-04-memory-and-multi-agent.md#part-1-memory-stage-4) |
| 5. Components | How do I ask the model reliably? | [Prompting](./prompting/) |
| 5. Components | How do tools connect? | [MCP](./frameworks/model-context-protocol/), [tool use](./rag/applied-ai-02-tool-use-and-rag.md) |
| 5. Components | Which library runs the flow? | [LangChain](./frameworks/langchain/), [LangGraph](./frameworks/langgraph/), [Strands](./frameworks/strands-agents-sdk/), [choosing a framework](./frameworks/choosing-a-framework.md), [masterclass](./frameworks/framework-masterclass.md) |
| 5. Components | Where does it run? | [Bedrock and AgentCore](./cloud/amazon-bedrock/), [deploying an AI service](./cloud/deployment-and-cicd.md) |
| 5. Components | What changes at real scale? | [Production architecture in layers](./production-architecture-layers.md), [production concepts at scale](./production-concepts-at-scale.md) |
| 7. Failures | What goes wrong and how do I limit it? | [Adversarial evals and prompt injection](./evals/adversarial-testing.md), [productionization](./observability/applied-ai-06-productionization-and-gotchas.md), [harness engineering](./agents/harness-engineering/) |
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

The tree above is a **map**: it shows which topics connect. It does not say which note you must read before another. This path adds that. Go down the layers in order. Inside a layer, read the notes in the order listed.

Each layer ends with a check. If you can answer it, move on.

| Layer | Learn | Evals to read alongside | Done when you can |
| --- | --- | --- | --- |
| Trunk | [AI system design](./ai-system-design.md) | none | Name the steps and say which branch each step sends you to |
| 0 | [Foundations](./foundations/) | none | Explain what an LLM is, what the context window and context rot are, and why RAG and agents exist |
| 1 | [Prompting](./prompting/) | [Evals](./evals/evals.md): metrics, golden sets, LLM judges | Write a prompt, version it, and say how you would test it |
| 2 | [RAG](./rag/), stages 1 to 8 in the folder README | The RAG half of [RAG and agent evals](./evals/rag-and-agent-evals.md) | Decide whether you need RAG, name each stage from chunking to retrieval at scale, and answer the 150 ms to 4 s question |
| 3 | [Agents](./agents/), then [memory](./agents/applied-ai-04-memory-and-multi-agent.md#part-1-memory-stage-4) and [several agents](./agents/applied-ai-04-memory-and-multi-agent.md#part-2-several-agents-stage-5), then the applied projects: [sales agent](./agents/applied-project-sales-agent.md) and [recovery agent](./agents/applied-project-recovery-agent.md) | The agent half of [RAG and agent evals](./evals/rag-and-agent-evals.md) | Explain the agent loop, pick a pattern, say when memory or several agents are justified, and scope a small agent project with tools, memory and a PRD |
| 4 | Frameworks: [LangChain](./frameworks/langchain/), then [LangGraph](./frameworks/langgraph/), plus [MCP](./frameworks/model-context-protocol/), then [choosing a framework](./frameworks/choosing-a-framework.md) and the [masterclass](./frameworks/framework-masterclass.md) | [Evals in LangSmith](./evals/langsmith-evals.md) | Build a flow, make it stateful, connect a tool through MCP, and pick between LangGraph, CrewAI and AutoGen for a team |
| 5 | Production: [harness engineering](./agents/harness-engineering/), [productionization](./observability/applied-ai-06-productionization-and-gotchas.md), [architecture in layers](./production-architecture-layers.md), [concepts at scale](./production-concepts-at-scale.md), [observability](./observability/) | [Adversarial testing](./evals/adversarial-testing.md) | Name what fails (injection, loops, cost), test for it, and see it in traces |
| 6 | [Cloud: Bedrock and AgentCore](./cloud/amazon-bedrock/), [deploying an AI service](./cloud/deployment-and-cicd.md) | none | Say where it runs and how it ships: model choice, runtime, memory, gateway, identity, containers and CI/CD |
| 7 | [Project delivery in the agentic era](../consulting/delivery/notes.md) | Evals as the proof in the delivery sheet | Turn a plan into checkable deliverables with named owners and evidence |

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
