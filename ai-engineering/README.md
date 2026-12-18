# AI Engineering

Designing a system? Start with [how to approach AI system design](./ai-system-design.md). It is the trunk. Each step raises a question, and each question sends you down one branch. For the order to read things in, use the [learning path](./learning-tree.md#the-learning-path) (layers 0 to 7, with agents split into 3.1 to 3.6).

## The tree

Blue boxes are concepts to learn, green are things to build, orange are things that run and are checked in production. Each box names the trunk step it answers.

```mermaid
flowchart LR
    ROOT([AI system design: the trunk])
    ROOT --> F
    ROOT --> E
    ROOT --> R
    ROOT --> A
    ROOT --> P
    ROOT --> FW
    ROOT --> C
    ROOT --> PR
    ROOT --> O
    ROOT --> D

    subgraph F["Foundations (before the trunk)"]
        F1[LLMs and limits]
        F2[Transformers]
    end
    subgraph P["Prompting (step 5)"]
        P1[Writing prompts]
        P2[Managing prompts]
    end
    subgraph R["RAG (steps 3 and 4)"]
        R1[When to use RAG] --> R2[Chunking and ingestion] --> R3[Retrieval] --> R4[Retrieval at scale]
        R3 --> R5[GraphRAG]
    end
    subgraph A["Agents (step 3)"]
        A1[What an agent is] --> A2[Loops] --> A3[Robust] --> A4[Memory] --> A5[Several agents] --> A6[Applied projects]
        A3 --> A7[Harness engineering]
    end
    subgraph FW["Frameworks (step 5)"]
        FW1[LangChain] --> FW2[LangGraph]
        FW3[MCP]
        FW4[Strands]
        FW5[Choosing and masterclass]
    end
    subgraph C["Cloud (step 5)"]
        C1[Bedrock and AgentCore] --> C2[Deploy and CI/CD]
    end
    subgraph PR["Production at scale (step 5)"]
        PR1[Architecture in layers] --> PR2[Concepts at scale]
    end
    subgraph E["Evals and safety (steps 2, 7, 8)"]
        E1[Evals] --> E2[RAG and agent evals] --> E3[LangSmith evals]
        E1 --> E4[Adversarial testing]
        E5[Worked designs]
    end
    subgraph O["Observability (step 8)"]
        O1[Traces and metrics] --> O2[AgentCore observability]
    end
    subgraph D["Delivery (after the build)"]
        D1[Project delivery]
    end

    classDef learn fill:#e8f1fb,stroke:#3b7dd8
    classDef build fill:#e9f7ec,stroke:#2e9e4f
    classDef run fill:#fdf2e3,stroke:#d98a1f
    class F1,F2,P1,P2,R1,R2,R3,R4,R5,A1,A2,A3,A4,A5 learn
    class A6,A7,FW1,FW2,FW3,FW4,FW5,E5 build
    class C1,C2,PR1,PR2,E1,E2,E3,E4,O1,O2,D1 run
```

## I have this question

| My question | Go to |
| --- | --- |
| Where do I start on a new system? | [AI system design](./ai-system-design.md) |
| Do I need RAG, or an agent, or neither? | [When to use RAG](./rag/when-to-use-rag.md), [agentic patterns](./agents/agentic-patterns.md#2-where-does-my-use-case-fit) |
| The answers are wrong or made up | [Evals](./evals/evals.md), [RAG and agent evals](./evals/rag-and-agent-evals.md) |
| Retrieval returns the wrong chunks | [Chunking](./rag/chunking-and-ingestion.md), [retrieval](./rag/retrieval.md) |
| My agent loops, forgets, or fails halfway | [Loops and robustness](./agents/applied-ai-03-building-agents.md), [memory](./agents/applied-ai-04-memory-and-multi-agent.md#part-1-memory-stage-4), [harness: debug by symptom](./agents/harness-engineering/notes.md#4-debug-by-symptom) |
| Which framework should we use? | [Choosing a framework](./frameworks/choosing-a-framework.md) |
| A tool call goes wrong | [Tool calling](./frameworks/langchain/tool-calling.md), [production failure modes](./frameworks/langchain/production-failure-modes.md) |
| It works in a demo, what breaks at scale? | [Concepts at scale](./production-concepts-at-scale.md), [architecture in layers](./production-architecture-layers.md) |
| How do I ship it? | [Deploying an AI service](./cloud/deployment-and-cicd.md), [deploy with AgentCore](./cloud/amazon-bedrock/deploy-an-agent-with-agentcore.md) |
| How do I see what it did? | [Observability](./observability/) |
| How do I attack or protect it? | [Adversarial testing](./evals/adversarial-testing.md) |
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
  - 4. [Retrieval at scale](./rag/retrieval-at-scale.md), [GraphRAG](./rag/graphrag.md)
  - [Session 2: tool use and RAG](./rag/applied-ai-02-tool-use-and-rag.md), [revision sheet](./rag/revision.md)
- **Agents** ([folder](./agents/))
  - 1. [Agentic AI](./agents/notes.md), [agentic patterns](./agents/agentic-patterns.md)
  - 2 and 3. [Session 3: loops and robustness](./agents/applied-ai-03-building-agents.md)
  - 4 and 5. [Session 4: memory and several agents](./agents/applied-ai-04-memory-and-multi-agent.md)
  - 6. Harness: [overview](./agents/harness-engineering/notes.md), [Claude Code](./agents/harness-engineering/claude-code.md), [build an agent loop](./agents/harness-engineering/build-an-agent-loop.md), [resources](./agents/harness-engineering/resources.md)
  - Applied projects: [sales agent](./agents/applied-project-sales-agent.md), [recovery agent](./agents/applied-project-recovery-agent.md)
- **Frameworks** ([folder](./frameworks/))
  - LangChain ([folder](./frameworks/langchain/)): 1. [core abstractions](./frameworks/langchain/core-abstractions.md), 2. [tool calling](./frameworks/langchain/tool-calling.md), 3. [Pydantic and structured output](./frameworks/langchain/pydantic-and-structured-output.md), 4. [production failure modes](./frameworks/langchain/production-failure-modes.md). Code reference: [tools](./frameworks/langchain/tools.md), [notes](./frameworks/langchain/notes.md)
  - LangGraph ([folder](./frameworks/langgraph/)): [graph, state and routing](./frameworks/langgraph/notes.md), [building an agent](./frameworks/langgraph/agents-with-langgraph.md), [business workflows](./frameworks/langgraph/business-workflows.md), [subgraphs and project layout](./frameworks/langgraph/subgraphs-and-project-layout.md)
  - MCP ([folder](./frameworks/model-context-protocol/)): [why and architecture](./frameworks/model-context-protocol/notes.md), [building a server](./frameworks/model-context-protocol/building-servers.md), [enterprise server](./frameworks/model-context-protocol/enterprise-servers.md)
  - Strands ([folder](./frameworks/strands-agents-sdk/)): [notes](./frameworks/strands-agents-sdk/notes.md), [resources](./frameworks/strands-agents-sdk/resources.md)
  - Choosing: [choosing a framework](./frameworks/choosing-a-framework.md), [masterclass](./frameworks/framework-masterclass.md)
- **Evals and safety** ([folder](./evals/))
  - [Evals](./evals/evals.md), [RAG and agent evals](./evals/rag-and-agent-evals.md), [adversarial testing](./evals/adversarial-testing.md), [evals in LangSmith](./evals/langsmith-evals.md), [worked designs](./evals/worked-designs.md)
- **Production**
  - [Architecture in layers](./production-architecture-layers.md), [concepts at scale](./production-concepts-at-scale.md), [Session 6: productionization](./observability/applied-ai-06-productionization-and-gotchas.md)
- **Observability** ([folder](./observability/)): [notes](./observability/notes.md), [AgentCore observability](./observability/agent-core-observability.md)
- **Cloud** ([folder](./cloud/))
  - [Deploying an AI service](./cloud/deployment-and-cicd.md)
  - Bedrock and AgentCore ([folder](./cloud/amazon-bedrock/)): [model selection](./cloud/amazon-bedrock/model-selection.md), [knowledge bases](./cloud/amazon-bedrock/knowledge-bases.md), [AgentCore](./cloud/amazon-bedrock/agent-core.md), [runtime](./cloud/amazon-bedrock/agent-core-runtime.md), [memory](./cloud/amazon-bedrock/agent-core-memory.md), [gateway](./cloud/amazon-bedrock/agent-core-gateway.md), [identity](./cloud/amazon-bedrock/agent-core-identity.md), [tools](./cloud/amazon-bedrock/agent-core-tools.md), [deploy an agent](./cloud/amazon-bedrock/deploy-an-agent-with-agentcore.md)
- **Delivery:** [project delivery in the agentic era](../consulting/delivery/notes.md)
- **Cohort index:** [Applied AI cohort](./applied-ai-cohort.md) lists the six sessions in order.

## Branch index

| Branch | Folder |
| --- | --- |
| Foundations | [foundations](./foundations/) |
| Prompting | [prompting](./prompting/) |
| RAG | [rag](./rag/) |
| Agents | [agents](./agents/), [harness engineering](./agents/harness-engineering/) |
| Frameworks | [frameworks](./frameworks/) |
| Evals | [evals](./evals/) |
| Observability | [observability](./observability/) |
| Cloud | [cloud](./cloud/) |

---

[Home](../README.md)
