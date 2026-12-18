# AI Engineering

Designing a system? Start with [how to approach AI system design](./ai-system-design.md). It is the trunk. Each step raises a question, and each question sends you down one branch. The tree below shows every branch. [Learning tree](./learning-tree.md) has the same tree with the question for each step and the reading order.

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

## Where each branch lives

| Topic | Notes |
| --- | --- |
| Foundations | [foundations](./foundations/): machine learning, the layers of AI, LLM history and limits |
| Prompting | [prompting](./prompting/) |
| RAG | [rag](./rag/), [revision sheet](./rag/revision.md) |
| Agents | [agents](./agents/), [harness engineering](./agents/harness-engineering/), applied projects: [sales agent](./agents/applied-project-sales-agent.md), [recovery agent](./agents/applied-project-recovery-agent.md) |
| Frameworks | [all](./frameworks/): [LangChain](./frameworks/langchain/), [LangGraph](./frameworks/langgraph/), [choosing a framework](./frameworks/choosing-a-framework.md), [masterclass](./frameworks/framework-masterclass.md), [Strands](./frameworks/strands-agents-sdk/), [MCP](./frameworks/model-context-protocol/) |
| Evals | [evals](./evals/) |
| Observability | [observability](./observability/) |
| Cloud | [Amazon Bedrock and AgentCore](./cloud/amazon-bedrock/), [deploying an AI service](./cloud/deployment-and-cicd.md) |
| Production | [architecture in layers](./production-architecture-layers.md), [concepts at scale](./production-concepts-at-scale.md) |

Read in order with the [learning path](./learning-tree.md#the-learning-path) (layers 0 to 7, with agents split into 3.1 to 3.6). The [Applied AI cohort](./applied-ai-cohort.md) notes are spread across these topics; that page lists them in order.

---

[Home](../README.md)
