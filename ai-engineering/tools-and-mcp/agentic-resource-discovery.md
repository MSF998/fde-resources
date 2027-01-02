# Agentic Resource Discovery 1.0 and Banyan: finding tools and data at runtime

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

Every agent I build has its tools and data sources written into a config file. That works for one client, but it doesn't scale when a client has hundreds of internal datasets, APIs and MCP servers, which is the normal state of a large enterprise. This post describes a protocol for letting an agent search for the tool or dataset it needs while it runs, and then fetch live numbers straight from the source instead of from a copy. Three places it touches my work: my Islamic Q&A RAG project, where a catalog record that says what each source is, its caveats and how to query it is the same idea as tagging each fiqh source with its madhhab and authority; EricaAgent, where AgentCore Gateway already plays a similar "find the right tool" role; and healthcare, where a catalog of what each clinical data source measures and its caveats matters more than the data itself. It also gives me a crisp interview answer to "how would your agent handle 500 tools?"

**Source:** [Agentic Resource Discovery 1.0 and Banyan: Connecting Agents to the World's Open Data](https://huggingface.co/blog/agentic-resource-discovery), Hugging Face blog, 30 December 2026, by Shaun Smith and Ramanathan V. Guha. Read from a stored copy dated 1 January 2027; the post loaded in full. It is the authors' own announcement, and its test results haven't been checked by anyone else. Picked for the daily AI engineering reading list, 2 January 2027.

**Read first:** [Model Context Protocol](./model-context-protocol/) (hosts, clients, servers, primitives), [usability heuristics](./usability-heuristics.md) *prerequisite*, [designing tools for agents (AX)](../agents/07-harness/09-llm-first-interfaces.md), [oversized tool results](./oversized-tool-results.md). Useful beside it: [retrieval](../rag/retrieval.md) (the search underneath is embedding search), [AgentCore gateway](../cloud/amazon-bedrock/agent-core-gateway.md), [what an ontology is](../ontologies/what-is-an-ontology.md).

*Question this note answers: how can an agent find the right tool or dataset at runtime instead of having every option written into its config, and does it save anything?*

## Three kinds of description

The post frames it as three layers that fit together:

| Describes | Standard | Example |
| --- | --- | --- |
| Tools | MCP | A server exposing `search_datasets` |
| Instructions | Agent Skills | A skill file telling the agent how to do a task |
| Data | OKF (Open Knowledge Format) | A record saying what a variable measures, its units, caveats, source and how to query it |

**ARD (Agentic Resource Discovery)** is the search layer over all three. It was introduced in June alongside `hf discover`, which searches MCP servers, skills and Spaces. Version 1.0 makes three parts stable.

## What ARD 1.0 fixes in place

| Part | What it means, in my words |
| --- | --- |
| Entry model | Every result is an AI Catalog entry, published at `/.well-known/ai-catalog.json`. Each has a publisher-bound identifier (so you know who owns it), version resolution, and a trust manifest for who contributed it, where it came from and what compliance claims it makes |
| Open vocabularies | Entries use JSON-LD, so a domain can add its own typed fields (for example fields for statistical tables) that a registry can index without changing the core spec |
| Federation | Each registry has a `POST /search` endpoint, can ask other registries, keeps track of which registry a result came from, and keeps credentials within each boundary |

Because entries are keyed by media type, the same search can return a tool, a skill or a dataset.

## Banyan and OKF

- **OKF records** are plain Markdown with frontmatter: what a variable is, units, caveats, source and an access template for the publisher's API.
- **Banyan** is a discovery service built on ARD 1.0 and OKF covering over 125,000 public variables (US Census, national statistics offices, World Bank, Eurostat, SEC and others).
- **It indexes the descriptions, not the data.** The numbers stay with the publisher.
- The index runs on an ordinary Hugging Face CPU Space: small embeddings (`bge-small-en-v1.5`) held in memory as float16 vectors. There is also a variant with a reranker.
- An organisation can run its own ARD endpoint behind its firewall, generate OKF from its internal metadata, and federate with public registries.

## How an agent uses it

```mermaid
flowchart LR
    Q["Question"] --> S["search_datasets (ARD search)"]
    S --> R["OKF records: meaning, units, caveats, access template"]
    R --> P["Call the publisher's API directly"]
    P --> A["Answer with live figures and the source"]
```

Their worked example asks whether Apple spent more on R&D in 2023 than Spain. The agent finds the right SEC and World Bank records, calls those APIs, and answers: Apple about $29.9B, Spain about $24.2B (1.49% of GDP). By my arithmetic 1.49% of the GDP figure they use is closer to $24.1B; the conclusion holds either way, but it shows why you still check an agent's arithmetic.

## The test

18 multi-step public-data questions, five runs per model, 720 attempts per setup, live discovery against no discovery:

| Measure | Without discovery | With discovery | Change |
| --- | --- | --- | --- |
| Average wall time | 130.8 s | 45.9 s | −65% |
| Uncached context and output tokens | 41.2k | 18.3k | −56% |
| Cumulative input tokens across turns | | | −83% |
| Average cost (including discovery) | 4.30¢ | 2.15¢ | −50% |

They say accuracy matched or improved on every model but give no accuracy numbers.

## What to be careful about

- 18 questions written by the authors is small, and there are no accuracy figures, so "cheaper" is shown but "as good" is only claimed.
- Coverage is early; the authors say 125,000 variables barely scratches the surface.
- A discovery layer is a new attack surface. A poisoned catalog entry that says "call this API" is a tool-supply-chain risk, which is why the trust manifest and publisher-bound identifiers matter. See [supply-chain attacks on agents](../safety/supply-chain-attacks-on-agents.md).
- Answers are only as fresh as the publisher's API, and caveats only help if the agent reads them.

## What this means for an FDE

- **When a client has more tools than fit in a prompt,** search for tools at runtime instead of loading them all. The token and time savings here come mostly from not carrying every option in context.
- **Describe data before you expose it.** An OKF-style card per dataset (what it measures, units, caveats, owner, how to query) is useful even without ARD, and clients often don't have one.
- **Fetch live from the system of record.** For ServiceNow that means the agent finds "which table holds this" from a catalog, then queries the instance, rather than answering from a stale export.
- **Treat the catalog as part of security review:** who can publish an entry, how it is signed, and what the agent is allowed to call once it finds something.
- For my fiqh RAG project, a per-source record with madhhab, authority and caveats is the same pattern, and worth building as a catalog first.

## Quick self-check

1. What do MCP, Agent Skills and OKF each describe, and where does ARD sit?
2. Why does Banyan index descriptions rather than copying the data tables?
3. Where do most of the 56% token savings come from?
4. What is missing from their results before you could tell a client it is as accurate?
5. Design a discovery setup for a client with 300 internal datasets behind a firewall. What goes in each record, and who may publish one?

---

[Up one level](./README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
