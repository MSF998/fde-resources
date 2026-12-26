# Production

What changes when a prototype meets real users, real traffic and real money, and how you ship it.

**Read first:** [How to approach AI system design](../ai-system-design.md). See the [learning path](../learning-tree.md#the-learning-path).

## Index

Read in this order.

| Open | What it covers |
| --- | --- |
| 1. [Architecture in layers](./architecture-layers.md) | Starting from a user and a model: auth, limits, router, guardrails, ingestion, tools, memory and observability, added one layer at a time |
| 2. [Concepts at scale](./concepts-at-scale.md) | Agentic RAG, context at database scale, keeping context small, routing by intent |
| 3. [Cohort session 6: productionization and gotchas](./applied-ai-06-productionization-and-gotchas.md) | Graceful degradation, prompt caching, cost attribution, Agent Studio design, production gotchas |
| 4. [Deploying an AI service](./deployment-and-cicd.md) | Docker image rules, Cloud Run, image tags, CI vs CD, three deployment patterns |
| 5. [Sessions and memory at scale](./sessions-and-memory-at-scale.md) | Worked design for 1 million users: numbers, architecture, schema, sticky sessions, partitioning, prompt caching, idempotency, interview questions |
| 6. [Distributed AI system on AWS](./distributed-ai-system-on-aws.md) | Classic and AI system design together on AWS: the planes, the chat and ingestion flows, a classic-to-AI mapping table, a sample monorepo layout and CI/CD with an eval gate |
| [Git and GitHub beyond the basics](./git-and-github-beyond-basics.md) | How changes get recorded, hidden, guarded and stolen |
| [Testing beyond unit tests](./testing-beyond-unit-tests.md) | The kinds of test and gate that catch an agent's "looks done" code |

## Jump to

- [Router and guardrails](./architecture-layers.md#3-router-and-guardrails), [what is still missing](./architecture-layers.md#8-what-is-still-missing)
- [Route by intent](./concepts-at-scale.md#5-route-by-intent), [keep context small over time](./concepts-at-scale.md#4-keep-context-small-over-time)
- [Graceful degradation](./applied-ai-06-productionization-and-gotchas.md#graceful-degradation), [prompt caching](./applied-ai-06-productionization-and-gotchas.md#prompt-caching), [cost attribution](./applied-ai-06-productionization-and-gotchas.md#observability-and-cost-attribution)
- [Rules for a good image](./deployment-and-cicd.md#rules-for-a-good-image), [three deployment patterns](./deployment-and-cicd.md#three-deployment-patterns)

## Related

- [Observability](../observability/) for traces, spans and monitoring once it runs
- [Cloud](../cloud/) for Bedrock and AgentCore, including [deploying an agent with AgentCore](../cloud/amazon-bedrock/deploy-an-agent-with-agentcore.md)
- [Safety](../safety/) for guardrails and attacks

---

[Up one level](../README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
