# Context layers: why Databricks open-sourced Unity Ontology

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

At Accenture my agents answer ServiceNow tickets from data spread over incidents, knowledge articles, CMDB records and team chat, and the hard part is never the model: it is knowing what "P1", "the payments service" or "resolved" means in that client's data. A context layer is the product name for that mapping, and every big data vendor now sells one that agents reach over MCP. As an FDE in healthcare I will meet the same question on day one (which "patient", which "encounter"), so I should be able to say what a context layer is, how it differs from RAG over documents, and when an open one beats a vendor's.

**Source:** [The Battle for the Context Layer: Why Databricks Open-Sourced Unity Ontology](https://latent.space/p/databricks-unity-ontology/), Richard MacManus with Ken Wong, Genie product lead at Databricks (Latent Space), 18 December (the page shows no year; read 21 December 2026). Picked for the daily AI engineering reading list, 21 December 2026.

**Read first:** [Taxonomy vs ontology vs knowledge graph](./taxonomy.md#5-taxonomy-vs-related-ideas), [Context at database scale (semantic layer)](../production/concepts-at-scale.md#3-context-at-database-scale), [MCP](../tools-and-mcp/model-context-protocol/notes.md), [GraphRAG](./graphrag.md)

## Terms in one line each

| Term | Meaning |
| --- | --- |
| **Context layer** | Shared, governed knowledge about a business (its entities, terms, relationships and who may see what) that any agent can query before it acts |
| **Ontology** | The types of things, how they relate and the rules between them (see [taxonomy note](./taxonomy.md#5-taxonomy-vs-related-ideas)) |
| **Unity Catalog** | Databricks' governance layer for tables, files and models: permissions, lineage, audit |
| **RDF and OWL** | W3C standard formats for describing ontologies and linked facts, so they can move between tools |
| **PageRank** | Google's original ranking: a page matters if many pages that matter link to it |

## What Unity Ontology is

- Databricks calls it "an open, governed context layer that every business can own". It was called **Genie Ontology** until it started serving agents from other vendors, not only Databricks' own agent, Genie.
- The first open-source version sits on a branch of **Unity Catalog OSS**. It ships with **Ontology Manager** (the control plane), the **Unity Ontology MCP** server and APIs. Import and export in RDF, OWL, OKF and Apache Ossie formats is planned.
- **OntoRank** ranks knowledge the way PageRank ranks pages: by how often it is referenced and used. It also weighs the organisation chart, so a senior person's content can carry more authority. People can still curate "domains" and "pages" by hand.
- It respects existing governance: an agent only sees what the asking user is allowed to see.

## Why open-source it

| Argument | From |
| --- | --- |
| Context layers are becoming "the bottleneck for enterprise AI", so they should be open and extensible | CTO Matei Zaharia, as quoted |
| As frontier models become interchangeable, companies will customise the context layer and the agent harness, because their own data is what sets them apart | The author |
| Databricks wants to be the company's AI data hub even if it does not win the agent market, where it competes with Anthropic and OpenAI | The author |
| Customers asked for it after the June launches of Genie One and Genie Ontology | The article |

Competitors named: Snowflake, Palantir, Microsoft and NVIDIA (only NVIDIA's is open source); Atlassian's Teamwork Graph is the cross-app example. Palantir builds a "digital twin" of how a business runs; Unity Ontology is described as a self-updating knowledge base that Genie and outside agents can both use.

## Context layer vs plain RAG

| | RAG over documents | Context layer |
| --- | --- | --- |
| Holds | Chunks of text | Entities, relationships, business terms, rankings |
| Answers | "What does the policy say?" | "Which table is 'active customer', and who owns it?" |
| Governance | Usually a filter added at retrieval | Built in, from the catalog's permissions |
| Reused by | One app | Any agent, over MCP |

The two work together: the context layer tells the agent which data and terms to use, and retrieval or SQL fetches the content.

**Interview line:** "Models are becoming interchangeable, so the lasting asset is the context layer: a governed map from the business's words to its data, with permissions built in. I'd keep it open or at least exportable, expose it over MCP so any agent can use it, and rank knowledge by real use rather than by whoever wrote the most documents."

## Interview question

*A hospital client wants three vendors' agents to answer questions about patients and wards. Why put a shared context layer under them instead of giving each agent its own RAG index, and what are the risks of ranking knowledge by seniority, as OntoRank can?*

Answer outline: one place to define "patient", "admission" and "ward" and to enforce who may see what, so answers agree and permissions are not copied three times; exportable formats avoid lock-in. Risk: seniority is not accuracy, so an outdated note from a senior clinician can outrank a correct current protocol; pair ranking with freshness, ownership and evals.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is a context layer? | Governed shared knowledge about a business's entities and terms that agents query |
| What was Unity Ontology called before? | Genie Ontology |
| How do outside agents reach it? | The Unity Ontology MCP server |
| What does OntoRank rank by? | How often knowledge is referenced and used, plus the org hierarchy |
| Which competitor's context layer is also open source? | NVIDIA's |

## Go deeper

The [ontologies branch](../ontologies/README.md#the-flow) explains ontologies from zero and compares Unity Ontology with Palantir, Fabric IQ and semantic layers in [enterprise ontologies](../ontologies/enterprise-ontologies-and-semantic-layers.md#3-databricks-unity-ontology-december-2026).

## Sources and changes

- **From the article:** the product description, OntoRank, formats, competitors and the reasons given. Funding and revenue figures are left out.
- **Added by me:** the terms table, the RAG comparison, the healthcare framing, the interview line and question.

---

[RAG](./README.md) · [Home](../../README.md)
