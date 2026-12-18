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

The tree above is a **map**: it shows which topics connect. It does not say what to read before what. This path does. Go down the layers in order. Inside a layer, read the notes in the order listed, and read the evals note beside it.

```mermaid
flowchart LR
    T[Trunk: system design] --> L0[0 Foundations]
    L0 --> L1[1 Prompting]
    L1 --> L2[2 RAG]
    L2 --> L3[3 Agents]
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
| 2 | 1. [RAG](./rag/), stages 1 to 8 in its README. 2. [RAG revision sheet](./rag/revision.md) | RAG half of [RAG and agent evals](./evals/rag-and-agent-evals.md) | Decide whether you need RAG, name each stage from chunking to retrieval at scale, and answer the 150 ms to 4 s question | A small index over your own notes |
| 3 | 1. [Agents](./agents/) stages 1 to 3. 2. [Memory](./agents/applied-ai-04-memory-and-multi-agent.md#part-1-memory-stage-4). 3. [Several agents](./agents/applied-ai-04-memory-and-multi-agent.md#part-2-several-agents-stage-5). 4. Applied projects: [sales agent](./agents/applied-project-sales-agent.md), [recovery agent](./agents/applied-project-recovery-agent.md) | Agent half of [RAG and agent evals](./evals/rag-and-agent-evals.md). [Split into six steps below](#layer-3-in-detail-agents) | Explain the agent loop, pick a pattern, say when memory or several agents are justified, and scope a small agent project | The test-each-tool-first exercise from the sales agent |
| 4 | 1. [LangChain](./frameworks/langchain/). 2. [LangGraph](./frameworks/langgraph/). 3. [MCP](./frameworks/model-context-protocol/). 4. [Choosing a framework](./frameworks/choosing-a-framework.md), then the [masterclass](./frameworks/framework-masterclass.md) | [Evals in LangSmith](./evals/langsmith-evals.md) | Build a flow, make it stateful, connect a tool through MCP, and pick between LangGraph, CrewAI and AutoGen for a team | The meeting-to-issues build in [production failure modes](./frameworks/langchain/production-failure-modes.md) |
| 5 | 1. [Harness engineering](./agents/harness-engineering/). 2. [Productionization](./observability/applied-ai-06-productionization-and-gotchas.md). 3. [Architecture in layers](./production-architecture-layers.md). 4. [Concepts at scale](./production-concepts-at-scale.md). 5. [Observability](./observability/) | [Adversarial testing](./evals/adversarial-testing.md) | Name what fails (injection, loops, cost), test for it, and see it in traces | Add tracing and one injection test to your agent |
| 6 | 1. [Bedrock and AgentCore](./cloud/amazon-bedrock/). 2. [Deploying an AI service](./cloud/deployment-and-cicd.md). 3. [Deploy an agent with AgentCore](./cloud/amazon-bedrock/deploy-an-agent-with-agentcore.md) | none | Say where it runs and how it ships: model choice, runtime, memory, gateway, identity, containers and CI/CD | Walk the eight deployment steps on paper |
| 7 | 1. [Project delivery in the agentic era](../consulting/delivery/notes.md) | Evals are the proof in the delivery sheet | Turn a plan into checkable deliverables with named owners and evidence | Rewrite "testing is complete" as evidence |

**Worked designs, for practice at any point after layer 3:** [worked designs](./evals/worked-designs.md) and the [Applied AI cohort index](./applied-ai-cohort.md).

### Layer 3 in detail: agents

Layer 3 is the biggest, so it is split into four steps. Do them in order. Each step has its own check, and the build at the end uses everything before it.

```mermaid
flowchart LR
    A[3.1 What an agent is] --> B[3.2 One agent runs]
    B --> C[3.3 Make it robust]
    C --> D[3.4 Memory]
    D --> E[3.5 Several agents]
    E --> F[3.6 Applied projects]
```

| Step | Read | Done when you can | Why it comes here |
| --- | --- | --- | --- |
| 3.1 What an agent is | [Agentic AI](./agents/notes.md#1-what-an-agent-is), then [agentic patterns](./agents/agentic-patterns.md) (spectrum, where my use case fits, work backwards) | Name an agent's three parts, say what AG-UI, A2A and MCP each connect, and decide whether a use case needs an agent at all | You must know if you need one before building one |
| 3.2 One agent runs | [Session 3, part 1](./agents/applied-ai-03-building-agents.md#part-1-how-one-agent-runs-stage-2): OTA, Ralph, ReAct, plan and execute | Choose a loop for a task and say what stops it | Every later topic assumes the loop |
| 3.3 Make it robust | [Session 3, part 2](./agents/applied-ai-03-building-agents.md#part-2-make-it-robust-stage-3): checkpoint and resume, idempotency, human in the loop | Explain how an agent survives a crash, and name four ways to add a human | Tool use has side effects, so recovery comes before memory |
| 3.4 Memory | [Session 4, part 1](./agents/applied-ai-04-memory-and-multi-agent.md#part-1-memory-stage-4): memory types, context window, eviction, summarization | Pick eviction, summarization or external storage for a given case | One agent first, then more context for it |
| 3.5 Several agents | [Session 4, part 2](./agents/applied-ai-04-memory-and-multi-agent.md#part-2-several-agents-stage-5): orchestrator, critic, deadlock | Say when one agent is enough, and stop two agents deadlocking | Needs a working single agent and memory |
| 3.6 Applied projects | 1. [Sales agent](./agents/applied-project-sales-agent.md): discovery, tools, Redis memory, tool loop. 2. [Recovery agent](./agents/applied-project-recovery-agent.md): PRD.md, architecture.md, phases | Scope a small agent project, test each tool alone, and write a PRD with a definition of done | Puts 3.1 to 3.5 into one build. Read the sales agent first, since it is plain tool calling |

Read the agent half of [RAG and agent evals](./evals/rag-and-agent-evals.md) after 3.3, and again after 3.6. Harness engineering is the next layer, not this one, because it needs a working agent to debug.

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
