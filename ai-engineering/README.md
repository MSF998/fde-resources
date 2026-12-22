# AI Engineering

Designing a system? Start with [how to approach AI system design](./ai-system-design.md). It is the trunk. Each step raises a question, and each question sends you down one branch. For the order to read things in, use the [learning path](./learning-tree.md#the-learning-path) (core layers 0 to 7, then a deep track of six phases and four branches in the same order as the learning progress checklist).

## The tree

Each arrow from the trunk is a step that sends you to a branch. Foundations comes before the trunk. The [prerequisites tree](./learning-tree.md#the-prerequisites-tree-note-by-note) gives the order for the notes added in December 2026, and the [branch index](#branch-index) links every folder.

```mermaid
flowchart LR
    FD[Foundations] --> ROOT[AI system design]
    FD --> TRN[How models are trained]
    TRN --> FT[Fine-tuning and LoRA]
    TRN --> RL[Reinforcement learning and reward hacking]
    RL --> GRPO[GRPO]
    GRPO --> QLA[One LoRA adapter for every reasoning level]
    FT --> QLA
    FD --> TOK[Tokens and decoding]
    FD --> S1M[System One models: Jev]
    ROOT --> S2[2. Define good]
    ROOT --> S3[3. Pick the shape]
    ROOT --> S4[4. Data and context]
    ROOT --> S5[5. Components]
    ROOT --> S7[7. Failures]
    ROOT --> S8[8. Evals and monitoring]

    S2 --> EV[Evaluation]
    S8 --> EV
    S8 --> OB[Observability]
    EV --> STAT[Statistics and classifier metrics]
    STAT --> CAL[Calibrated probabilities]
    CAL --> S1M
    EV --> BEN[Benchmarks and contamination]
    EV --> AGE[Agent reliability and concealed mistakes]
    EV --> MON[Interpretability and monitors]
    OB --> SHO[Self-hosted observability and Langfuse]
    ROOT --> DL[Delivery to a client]
    ROOT --> COST[Cost estimation]
    COST --> SHB[Self-hosting break-even]
    SHB --> INF

    S3 --> RAG[RAG]
    S3 --> AG[Agents]
    AG --> MEM[Memory]
    AG --> MA[Multi-agent]
    AG --> GD[Goal drift]
    AG --> PER[Persistent agent patterns]
    MA --> GOV[Governing groups of agents]
    AG --> HE[Harness engineering]
    AG --> PAT[Agentic patterns]
    AG --> APP[Applied projects: sales and recovery agents]
    AG --> CU[Computer use and NVIDIA NOCA]
    FD --> VIS[Vision models, applied]
    VIS --> CU

    S4 --> RAG
    S4 --> MEM
    S4 --> CTXL[Context layers: Unity Ontology]
    S4 --> ONT[Ontologies]
    ONT --> ONTL[Ontologies with LLMs]
    ONT --> ONTA[Ontologies as agent context]
    ONT --> ONTH[Healthcare ontologies]
    CTXL --> ONTA

    S5 --> PR[Prompting]
    PR --> OPT[Prompt optimisation]
    S5 --> TOOL[Tools and MCP]
    TOOL --> MCP[MCP]
    TOOL --> AX[Designing tools for agents]
    TOOL --> CG[Code graphs]
    S5 --> FW[Frameworks]
    FW --> LC[LangChain]
    FW --> LG[LangGraph]
    FW --> ST[Strands]
    FW --> CH[Choosing a framework and masterclass]
    S5 --> CL[Cloud]
    CL --> BR[Bedrock model selection]
    CL --> SHA[Self-hosted agent platforms]
    S5 --> PROD[Production]
    PROD --> SC[Layers and scale]
    PROD --> DEP[Deploying and CI/CD]
    PROD --> GIT[Git, GitHub and testing]
    S5 --> INF[Inference]
    INF --> GPU[GPU memory and precision]
    INF --> ATT[Attention variants and MoE]
    INF --> SPD[Speedups and multi-GPU serving]
    INF --> CT[Chat templates and prompt caching]
    INF --> QNT[Quantisation]
    INF --> SRV[Serving fine-tuned and quantised models]
    FT --> SRV
    TOK --> CT
    S5 --> GUI[Generative UI]
    CL --> AC[AgentCore]
    AC --> ACR[Runtime]
    AC --> ACM[Memory]
    AC --> ACG[Gateway]
    AC --> ACI[Identity]
    AC --> ACT[Tools]

    S7 --> SAFE[Safety and guardrails]
    SAFE --> NET[Network basics and SSRF]
    SAFE --> OA[OAuth and MCP auth]
    SAFE --> AUTHZ[Authorising agent actions]
    SAFE --> SUP[Supply-chain attacks and gateway keys]
    SAFE --> VUL[Incidents and vulnerability IDs]
    S7 --> PR
```

## I have this question

| My question | Go to |
| --- | --- |
| Where do I start on a new system? | [AI system design](./ai-system-design.md) |
| Do I need RAG, or an agent, or neither? | [When to use RAG](./rag/when-to-use-rag.md), [when to use an agent](./agents/02-decide/01-when-to-use-an-agent.md#2-where-does-my-use-case-fit) |
| The answers are wrong or made up | [Evals](./evals/evals.md), [RAG and agent evals](./evals/rag-and-agent-evals.md) |
| Retrieval returns the wrong chunks | [Chunking](./rag/chunking-and-ingestion.md), [retrieval](./rag/retrieval.md) |
| My agent loops, forgets, or fails halfway | [Loops](./agents/03-loops/01-agent-loops.md), [robustness](./agents/04-keep-it-alive/01-making-agents-robust.md), [memory](./agents/05-memory/01-agent-memory.md), [harness: debug by symptom](./agents/07-harness/01-what-a-harness-is.md#4-debug-by-symptom) |
| Which framework should we use? | [Choosing a framework](./frameworks/choosing-a-framework.md) |
| How do tools connect? | [Tools and MCP](./tools-and-mcp/) |
| A tool call goes wrong | [Tool calling](./frameworks/langchain/tool-calling.md), [production failure modes](./frameworks/langchain/production-failure-modes.md) |
| It works in a demo, what breaks at scale? | [Concepts at scale](./production/concepts-at-scale.md), [architecture in layers](./production/architecture-layers.md) |
| How do I ship it? | [Deploying an AI service](./production/deployment-and-cicd.md), [deploy with AgentCore](./cloud/amazon-bedrock/deploy-an-agent-with-agentcore.md) |
| How do I see what it did? | [Observability](./observability/) |
| How do I attack or protect it? | [Safety and guardrails](./safety/), [adversarial testing](./evals/adversarial-testing.md) |
| I only need a decision, not text: is there something cheaper than an LLM? | [System One models and Jev](./foundations/system-one-models-jev.md), [calibrated probabilities](./evals/calibrated-probabilities.md) |
| What is an ontology, and how do I use one with RAG or agents? | [Ontologies](./ontologies/README.md#the-flow), [what an ontology is](./ontologies/what-is-an-ontology.md), [ontologies as agent context](./ontologies/ontologies-as-agent-context.md) |
| How does a model read a screenshot or a scanned form, and should I use OCR instead? | [Vision models, applied](./vision/README.md#the-flow), [OCR versus vision models](./vision/04-ocr-vs-vision-models-and-image-costs.md) |
| How does an agent operate a desktop app with no API, safely? | [Computer use](./computer-use/README.md#the-flow), [NOCA architecture](./computer-use/04-noca-architecture.md), [NOCA's security model](./computer-use/07-noca-security-model.md) |
| How do I show answers as a UI, not text? | [Generative UI](./generative-ui/notes.md) |
| How do I prove it is done to a client? | [Project delivery](../consulting/delivery/notes.md) |
| What will it cost to run, and is self-hosting cheaper? | [Cost estimation](./cost/), [self-hosting break-even](./cost/05-self-hosting-vs-api.md) |

## Branch index

| Branch | Folder |
| --- | --- |
| Foundations | [foundations](./foundations/) |
| Prompting | [prompting](./prompting/) |
| RAG | [rag](./rag/) |
| Ontologies | [ontologies](./ontologies/) |
| Agents | [agents](./agents/), [harness engineering](./agents/07-harness/) |
| Vision models | [vision](./vision/) |
| Computer use | [computer-use](./computer-use/) |
| Frameworks | [frameworks](./frameworks/) |
| Tools and MCP | [tools-and-mcp](./tools-and-mcp/) |
| Generative UI | [generative-ui](./generative-ui/) |
| Evals | [evals](./evals/) |
| Production | [production](./production/) |
| Safety and guardrails | [safety](./safety/) |
| Inference | [inference](./inference/) |
| Observability | [observability](./observability/) |
| Cloud | [cloud](./cloud/) |
| Cost estimation | [cost](./cost/) |

---

[Home](../README.md)
