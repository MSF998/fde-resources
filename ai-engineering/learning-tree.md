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

    S3 --> RAG[RAG]
    S3 --> AG[Agents]
    AG --> MEM[Memory]
    AG --> MA[Multi-agent]
    AG --> HE[Harness engineering]
    AG --> PAT[Agentic patterns]

    S4 --> RAG
    S4 --> MEM

    S5 --> PR[Prompting]
    S5 --> TOOL[Tools and MCP]
    S5 --> FW[Frameworks]
    FW --> LC[LangChain]
    FW --> LG[LangGraph]
    FW --> ST[Strands]
    S5 --> CL[Cloud]
    CL --> BR[Bedrock model selection]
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
| 3. Pick the shape | Do I need several agents? | [Memory and multi-agent](./agents/applied-ai-04-memory-and-multi-agent.md) |
| 4. Data and context | What does the model see, and what is remembered? | [RAG](./rag/), [memory](./agents/applied-ai-04-memory-and-multi-agent.md) |
| 5. Components | How do I ask the model reliably? | [Prompting](./prompting/) |
| 5. Components | How do tools connect? | [MCP](./frameworks/model-context-protocol/), [tool use](./rag/applied-ai-02-tool-use-and-rag.md) |
| 5. Components | Which library runs the flow? | [LangChain](./frameworks/langchain/), [LangGraph](./frameworks/langgraph/), [Strands](./frameworks/strands-agents-sdk/) |
| 5. Components | Where does it run? | [Bedrock and AgentCore](./cloud/amazon-bedrock/) |
| 7. Failures | What goes wrong and how do I limit it? | [Adversarial evals and prompt injection](./evals/applied-ai-05-evals-safety-and-agentic-systems.md#adversarial-evals-and-prompt-injection), [productionization](./observability/applied-ai-06-productionization-and-gotchas.md), [harness engineering](./agents/harness-engineering/) |
| 8. Evals and monitoring | How do I know a change did not break it before release? | [Regression harness](./evals/applied-ai-05-evals-safety-and-agentic-systems.md#regression-harness) |
| 8. Evals and monitoring | How do I see it in production? | [Observability](./observability/) |

## AgentCore branch

| Piece | Note |
| --- | --- |
| Overview | [AgentCore](./cloud/amazon-bedrock/agent-core.md) |
| Runtime | [Runtime](./cloud/amazon-bedrock/agent-core-runtime.md) |
| Memory | [Memory](./cloud/amazon-bedrock/agent-core-memory.md) |
| Gateway | [Gateway](./cloud/amazon-bedrock/agent-core-gateway.md) |
| Identity | [Identity](./cloud/amazon-bedrock/agent-core-identity.md) |
| Tools | [Tools](./cloud/amazon-bedrock/agent-core-tools.md) |
| Observability | [AgentCore observability](./observability/agent-core-observability.md) |
| Choosing a model | [Model selection](./cloud/amazon-bedrock/model-selection.md) |

## Suggested order

1. Trunk: [AI system design](./ai-system-design.md).
2. [Prompting](./prompting/), then [RAG](./rag/), because most designs start there.
3. [Agents](./agents/), then [memory and multi-agent](./agents/applied-ai-04-memory-and-multi-agent.md).
4. A framework: [LangChain](./frameworks/langchain/), then [LangGraph](./frameworks/langgraph/) for stateful flows.
5. [Evaluation](./evals/) and [observability](./observability/), which you should already be doing alongside the steps above.
6. [Cloud: Bedrock and AgentCore](./cloud/amazon-bedrock/) to run it for real.

The order is my suggestion. Change it to match what you are building.

---

[AI Engineering](./README.md) · [Home](../README.md)
