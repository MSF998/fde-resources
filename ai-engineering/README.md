# AI Engineering

Designing a system? Start with [how to approach AI system design](./ai-system-design.md). It is the trunk. Each step raises a question, and each question sends you down one branch. For the order to read things in, use the [learning path](./learning-tree.md#the-learning-path) (layers 0 to 7, with agents split into 3.1 to 3.6).

## The tree

Each arrow from the trunk is a step that sends you to a branch.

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
    TOOL --> MCP[MCP]
    S5 --> FW[Frameworks]
    FW --> LC[LangChain]
    FW --> LG[LangGraph]
    FW --> ST[Strands]
    FW --> CH[Choosing a framework and masterclass]
    S5 --> CL[Cloud]
    CL --> BR[Bedrock model selection]
    S5 --> PROD[Production]
    PROD --> SC[Layers and scale]
    PROD --> DEP[Deploying and CI/CD]
    S5 --> GUI[Generative UI]
    CL --> AC[AgentCore]
    AC --> ACR[Runtime]
    AC --> ACM[Memory]
    AC --> ACG[Gateway]
    AC --> ACI[Identity]
    AC --> ACT[Tools]

    S7 --> SAFE[Safety and guardrails]
    S7 --> PR
```

## I have this question

| My question | Go to |
| --- | --- |
| Where do I start on a new system? | [AI system design](./ai-system-design.md) |
| Do I need RAG, or an agent, or neither? | [When to use RAG](./rag/when-to-use-rag.md), [when to use an agent](./agents/when-to-use-an-agent.md#2-where-does-my-use-case-fit) |
| The answers are wrong or made up | [Evals](./evals/evals.md), [RAG and agent evals](./evals/rag-and-agent-evals.md) |
| Retrieval returns the wrong chunks | [Chunking](./rag/chunking-and-ingestion.md), [retrieval](./rag/retrieval.md) |
| My agent loops, forgets, or fails halfway | [Loops](./agents/agent-loops.md), [robustness](./agents/making-agents-robust.md), [memory](./agents/agent-memory.md), [harness: debug by symptom](./agents/harness-engineering/notes.md#4-debug-by-symptom) |
| Which framework should we use? | [Choosing a framework](./frameworks/choosing-a-framework.md) |
| How do tools connect? | [Tools and MCP](./tools-and-mcp/) |
| A tool call goes wrong | [Tool calling](./frameworks/langchain/tool-calling.md), [production failure modes](./frameworks/langchain/production-failure-modes.md) |
| It works in a demo, what breaks at scale? | [Concepts at scale](./production/concepts-at-scale.md), [architecture in layers](./production/architecture-layers.md) |
| How do I ship it? | [Deploying an AI service](./production/deployment-and-cicd.md), [deploy with AgentCore](./cloud/amazon-bedrock/deploy-an-agent-with-agentcore.md) |
| How do I see what it did? | [Observability](./observability/) |
| How do I attack or protect it? | [Safety and guardrails](./safety/), [adversarial testing](./evals/adversarial-testing.md) |
| How do I show answers as a UI, not text? | [Generative UI](./generative-ui/notes.md) |
| How do I prove it is done to a client? | [Project delivery](../consulting/delivery/notes.md) |

## Trace every note

Open any branch. Notes are in reading order. Numbers are the stage inside that branch.

- **Trunk:** [How to approach AI system design](./ai-system-design.md)
- **Foundations** ([folder](./foundations/))
  - [Foundations](./foundations/notes.md): machine learning, the layers of AI, LLM history and limits
  - [Transformers](./foundations/transformers.md)
- **Prompting** ([folder](./prompting/))
  - [Writing prompts](./prompting/writing-prompts.md)
  - [Managing prompts](./prompting/managing-prompts.md)
  - [Session 1: prompting reliably](./prompting/applied-ai-01-prompting-llms-reliably.md)
- **RAG** ([folder](./rag/))
  - 1. [When to use RAG](./rag/when-to-use-rag.md), [RAG foundations](./rag/notes.md)
  - 2. [Chunking and ingestion](./rag/chunking-and-ingestion.md)
  - 3. [Retrieval](./rag/retrieval.md)
  - 4. [Retrieval at scale](./rag/retrieval-at-scale.md), [taxonomy](./rag/taxonomy.md), [GraphRAG](./rag/graphrag.md)
  - [Session 2: tool use and RAG](./rag/applied-ai-02-tool-use-and-rag.md), [revision sheet](./rag/revision.md)
- **Agents** ([folder](./agents/))
  - 1. [What an agent is](./agents/what-is-an-agent.md), 2. [when to use an agent](./agents/when-to-use-an-agent.md)
  - 3. [Agent loops](./agents/agent-loops.md), 4. [making agents robust](./agents/making-agents-robust.md)
  - 5. [Agent memory](./agents/agent-memory.md), 6. [several agents](./agents/multi-agent-systems.md)
  - 7. Harness: [overview](./agents/harness-engineering/notes.md), [Claude Code](./agents/harness-engineering/claude-code.md), [running Claude Code unsupervised](./agents/harness-engineering/claude-code-best-practices.md), [build an agent loop](./agents/harness-engineering/build-an-agent-loop.md), [resources](./agents/harness-engineering/resources.md)
  - 8. Applied projects: [sales agent](./agents/applied-project-sales-agent.md), [recovery agent](./agents/applied-project-recovery-agent.md)
- **Frameworks** ([folder](./frameworks/))
  - LangChain ([folder](./frameworks/langchain/)): 1. [models and messages](./frameworks/langchain/core-abstractions.md), 2. [tool calling](./frameworks/langchain/tool-calling.md), 3. [structured output](./frameworks/langchain/pydantic-and-structured-output.md), 4. [agents](./frameworks/langchain/create-agent.md), 5. [production failure modes](./frameworks/langchain/production-failure-modes.md)
  - LangGraph ([folder](./frameworks/langgraph/)): 1. [graph basics](./frameworks/langgraph/graph-basics.md), 2. [state and reducers](./frameworks/langgraph/state-and-reducers.md), 3. [routing and loops](./frameworks/langgraph/routing-and-loops.md), 4. [business workflows](./frameworks/langgraph/business-workflows.md), 5. [agents](./frameworks/langgraph/agents-with-langgraph.md), 6. [persistence and recovery](./frameworks/langgraph/persistence-and-recovery.md), 7. [subgraphs and project layout](./frameworks/langgraph/subgraphs-and-project-layout.md)
  - Strands ([folder](./frameworks/strands-agents-sdk/)): [notes](./frameworks/strands-agents-sdk/notes.md), [resources](./frameworks/strands-agents-sdk/resources.md)
  - Choosing: [choosing a framework](./frameworks/choosing-a-framework.md), [masterclass](./frameworks/framework-masterclass.md)
- **Generative UI** ([folder](./generative-ui/)): [building the UI at runtime from model output](./generative-ui/notes.md)
- **Evals and safety** ([folder](./evals/))
  - [Evals](./evals/evals.md), [RAG and agent evals](./evals/rag-and-agent-evals.md), [adversarial testing](./evals/adversarial-testing.md), [human oversight of agents](./evals/human-oversight-of-agents.md), [evals in LangSmith](./evals/langsmith-evals.md), [worked designs](./evals/worked-designs.md)
- **Tools and MCP** ([folder](./tools-and-mcp/))
  - Model Context Protocol ([folder](./tools-and-mcp/model-context-protocol/)): [why and architecture](./tools-and-mcp/model-context-protocol/notes.md), [building a server](./tools-and-mcp/model-context-protocol/building-servers.md), [enterprise server](./tools-and-mcp/model-context-protocol/enterprise-servers.md)
- **Production** ([folder](./production/))
  - 1. [Architecture in layers](./production/architecture-layers.md), 2. [concepts at scale](./production/concepts-at-scale.md), 3. [Session 6: productionization](./production/applied-ai-06-productionization-and-gotchas.md), 4. [deploying an AI service](./production/deployment-and-cicd.md)
- **Observability** ([folder](./observability/)): [notes](./observability/notes.md), [AgentCore observability](./observability/agent-core-observability.md), [self-hosting observability](./observability/self-hosting-observability.md), [self-hosted Langfuse](./observability/self-hosted-langfuse.md)
- **Inference** ([folder](./inference/)): how a model is served, GPU memory, quantisation, chat templates, serving fine-tuned models
- **Safety and guardrails** ([folder](./safety/)): one index of the attack, guardrail, approval and permission notes across branches, plus the security notes (OAuth, SSRF, agent permissions, supply-chain attacks)
- **Cloud** ([folder](./cloud/))
  - Bedrock and AgentCore ([folder](./cloud/amazon-bedrock/)): [model selection](./cloud/amazon-bedrock/model-selection.md), [knowledge bases](./cloud/amazon-bedrock/knowledge-bases.md), [AgentCore](./cloud/amazon-bedrock/agent-core.md), [runtime](./cloud/amazon-bedrock/agent-core-runtime.md), [memory](./cloud/amazon-bedrock/agent-core-memory.md), [gateway](./cloud/amazon-bedrock/agent-core-gateway.md), [identity](./cloud/amazon-bedrock/agent-core-identity.md), [tools](./cloud/amazon-bedrock/agent-core-tools.md), [deploy an agent](./cloud/amazon-bedrock/deploy-an-agent-with-agentcore.md)
- **Delivery:** [project delivery in the agentic era](../consulting/delivery/notes.md)
- **Cohort index:** [Applied AI cohort](./applied-ai-cohort.md) lists the six sessions in order.
- **Prerequisites tree:** [what to learn before each new note](./prerequisites-tree.md), in six phases.

## Branch index

| Branch | Folder |
| --- | --- |
| Foundations | [foundations](./foundations/) |
| Prompting | [prompting](./prompting/) |
| RAG | [rag](./rag/) |
| Agents | [agents](./agents/), [harness engineering](./agents/harness-engineering/) |
| Frameworks | [frameworks](./frameworks/) |
| Tools and MCP | [tools-and-mcp](./tools-and-mcp/) |
| Generative UI | [generative-ui](./generative-ui/) |
| Evals | [evals](./evals/) |
| Production | [production](./production/) |
| Safety and guardrails | [safety](./safety/) |
| Inference | [inference](./inference/) |
| Observability | [observability](./observability/) |
| Cloud | [cloud](./cloud/) |

---

[Home](../README.md)
