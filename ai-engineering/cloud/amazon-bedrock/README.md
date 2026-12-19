# Amazon Bedrock and AgentCore

AWS services for choosing models and running agents.

## Index

| Open | What it covers |
| --- | --- |
| [AgentCore overview](./agent-core.md) | All the components in one place (start here) |
| [Model selection](./model-selection.md) | Identify, evaluate and optimize models |
| [Knowledge bases](./knowledge-bases.md) | Managed RAG on AWS: S3, sync, chunking, retrieve APIs, DIY vs managed, cost |
| [Runtime](./agent-core-runtime.md) | Deploying agents, session isolation, lifecycle |
| [Gateway](./agent-core-gateway.md) | Exposing tools to agents, interceptors |
| [Identity](./agent-core-identity.md) | OAuth flows, inbound and outbound auth |
| [Memory](./agent-core-memory.md) | Short and long term memory |
| [Tools](./agent-core-tools.md) | Browser tool |
| [Deploy an agent](./deploy-an-agent-with-agentcore.md) | Hands-on path from a local agent to a running runtime, setup traps, and the OpenTelemetry vocabulary |

## Check yourself

Answer from memory, then open the notes.

1. Name the AgentCore components.
2. How do 2-legged and 3-legged OAuth differ?
3. What is the difference between inbound and outbound auth?
4. How is short term memory different from long term memory?
5. What do you filter on first when choosing a model?
6. How does a Bedrock knowledge base stay fresh, and when would you build RAG yourself instead?

## Related

- [AgentCore Observability](../../observability/agent-core-observability.md)
- [Deploying an AI service on Cloud Run](../../production/deployment-and-cicd.md)

---

[Up one level](../README.md) · [Home](../../../README.md) · [Tree](../../learning-tree.md)
