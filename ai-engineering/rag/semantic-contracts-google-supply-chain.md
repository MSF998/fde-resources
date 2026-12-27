# Semantic contracts: how Google built its data centre supply chain agent with ADK and MCP

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

My FDE Academy supply chain work (the SetuHaul build day with Sameer Dubey) has one rule at its centre: the LLM understands and explains, and a deterministic component decides capacity and commits nothing until a human confirms. This is the same rule at Google scale, with names I can use in an interview: concept-first routing, semantic contracts as versioned code, an AST check on every generated query, and math kept in Python and SQL. It also maps onto my ServiceNow ticket agents at Accenture, which answer questions from incidents, CMDB and knowledge tables where "open", "P1" and "resolved" mean something specific per client, and onto EricaAgent, which needs the same "one governed layer, two audiences" split between chat users and coding agents. For my hackathon, the Remote MCP server that reuses the agent's own tools for IDE agents is a pattern worth copying.

**Source:** [How Google builds a data center supply chain AI platform with ADK and MCP](https://developers.googleblog.com/how-google-builds-a-data-center-supply-chain-ai-platform-with-adk-and-mcp/), Nick Roan and Nestor Trejo Gimenez, Google Developers Blog, 22 December 2026. Text read in full from a stored copy dated 26 December 2026; the architecture diagram, the IAM access-tier table and two workflow diagrams are images that could not be viewed, so the tier details are missing here. Google is describing its own internal platform, so the results cannot be checked independently. Picked for the daily AI engineering reading list, 27 December 2026.

**Read first:** [Enterprise ontologies and semantic layers](../ontologies/enterprise-ontologies-and-semantic-layers.md#5-semantic-layers), [Context layers: Unity Ontology](./unity-ontology-context-layer.md), [Text-to-SQL table retrieval](./text-to-sql-table-retrieval.md), [MCP](../tools-and-mcp/model-context-protocol/notes.md)

*Question this note answers: when an agent must answer exact questions from a hundred tables with unwritten business rules, what keeps it from guessing joins, filters and sums?*

## The idea in one paragraph

Long-lead data centre equipment (chillers, generators, transformers) takes 9 to 12+ months to build, and planning it spans over 100 data sources across more than a dozen systems. Putting many wide schemas into one prompt, the article says, gives hallucinated joins, missed mandatory filters and brittle code. Google's answer is a single **governed semantic layer**: every question is first mapped to a named business **concept**, and each concept is a **semantic contract** kept as versioned code. The contract names the authoritative tables, the mandatory filters, the snapshot to pin and which source wins when sources disagree. The LLM picks the concept and handles unstructured extraction; validated SQL and Python do every sum, check and dedupe. The same layer is served to operations staff in chat and to coding agents in IDEs through a Remote MCP server.

## The architecture

```mermaid
flowchart LR
    U[Ops user in chat] --> G[SSO entry gate: sets IAM tier server-side]
    D[Engineer's IDE agent] --> M[Remote MCP server] --> G
    G --> O[ADK LlmAgent orchestrator]
    O --> R[Concept resolver: semantic contracts]
    R --> S[Generated SQL] --> V[sqlglot AST validator] --> DB[(Spanner / BigQuery)]
    O --> DS[Agent search over contracts] --> W[Parallel extract workers: JSON fields] --> P[Deterministic Python aggregates]
```

- **Stack:** Agent Development Kit (ADK), Gemini 4 Hydrogen, BigQuery, Spanner, agent search in Gemini, MCP.
- **Entry boundary:** every request passes a two-tier IAM guardrail before the orchestrator resolves any schema, concept or tool. The user's tier is set at the SSO gate on the server side; the model cannot choose it.
- **Orchestrator:** an ADK `LlmAgent` (the example is called `supply_chain_orchestrator`) whose instruction is to call the concept resolver first. Its tools are concept resolution and validated SQL execution.
- **Structured path:** generated SQL goes through a **sqlglot** abstract syntax tree (AST) validator before it runs. The checks named are column qualification, snapshot pinning, and automatic retry with repair on syntax or schema errors.
- **Document path:** for contract audits, agent search narrows the candidate documents, parallel workers over Cloud Storage extract structured JSON fields (trigger event, tranche percentage, net days, the verbatim clause), and deterministic Python adds them up.
- **Remote MCP server:** exposes the same semantic router, schema catalogue and guarded SQL tools to AI-assisted IDEs, behind corporate SSO and the same IAM tiers.

## What goes in a semantic contract

| Part | Example from the article | What it prevents |
| --- | --- | --- |
| Authoritative tables | Which table is the source of truth for a concept | The model joining a stale copy |
| Mandatory filters | Purchasing org codes, a latest-snapshot flag | Counting rows that should never be in the answer |
| Snapshot pinning | Query one dated snapshot | Mixing two days' data in one number |
| Source precedence | Which system wins when two disagree | The model choosing a source in prose |
| Server-side shape | A 4-channel `UNION ALL` with a distinct site count computed in SQL | The model deduplicating in its own words |

The principle in the instruction: "Never estimate math in prose when a deterministic tool is available."

## What it caught

In its first weeks in production the platform flagged a chiller shortfall nobody had projected. An upstream sync had dropped direct-to-site rows from a forward-looking view, so delivered units were counted again as available buffer. The agent reconciled ERP orders, supplier receipts, delivery tickets and planning records, and listed the direct-shipped units for a person to verify. Leadership amended the purchase order and moved buffer units months before the campus readiness date. Other uses named: a BOM-based pricing engine that applies contracted rates and flags missing BOM lines before a PO goes out, and regional dashboards that reconcile POs, supply plans and approvals under human confirmation. Operations users can audit live data but cannot overwrite plans on their own.

## The four lessons (the article's)

1. Treat semantic contracts as first-class, versioned code; don't ask the LLM to infer business rules.
2. Build the semantic layer once and serve operators and coding agents through ADK tools and Remote MCP.
3. Use the LLM for unstructured extraction; do exact math deterministically.
4. Design for audit from the start: show the source table, snapshot date and document clause with every insight.

## What the article doesn't tell you

- **No evaluation.** There is no accuracy figure, error rate or benchmark, and no eval section. "Significantly faster" engineering and "reduced" review time are not quantified.
- **The IAM tiers are only in an image.** I don't know what each tier can do.
- **Contract upkeep.** It says contracts are versioned code but not who owns them, how they are reviewed or how they are tested. That is the part a client will ask about.

## My mapping to the work I do

| Google's piece | SetuHaul (supply chain class) | ServiceNow ticket agent |
| --- | --- | --- |
| Concept resolver | "Feasible slot for this shipment" as a named concept | "Open P1 incidents for this service" |
| Mandatory filters | Active appointments only (`PENDING_CONFIRMATION`, `CONFIRMED`, `IN_PROGRESS`) | Client's state codes, assignment group, not-duplicate flag |
| Deterministic math | The scheduling engine decides capacity | SLA timers and counts in SQL, not the model |
| Human confirmation | No booking until the driver confirms | No ticket closed without the resolver's yes |
| Audit trail | Slot, snapshot time, rule used | Table, query time, KB article id |

This table is my own; the article covers only Google's platform.

## Interview line and question

**Line:** "I don't give the model the schema. I give it named concepts, each a versioned contract with its tables, required filters and pinned snapshot, then I check the generated SQL's syntax tree before it runs and keep every sum in code."

*A client's agent gives wrong totals on inventory questions about a third of the time. What do you look at first?*

Answer outline: log the generated SQL for the wrong answers; check for missing mandatory filters, wrong source tables, mixed snapshots and math done in prose; move the top concepts into contracts with required filters and a pinned snapshot; validate the query's AST (column qualification, allowed tables) before running it; return the source table and snapshot with each answer; then build an eval set of known questions with exact expected numbers, since the article itself gives none.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Why not put the schemas in the prompt? | Hallucinated joins, missed mandatory filters, brittle code |
| What is a semantic contract? | Versioned code per business concept: tables, mandatory filters, snapshot, source precedence |
| What does the orchestrator call first? | The concept resolver |
| What checks the SQL? | A sqlglot AST validator: column qualification, snapshot pinning, retry with repair |
| Who sets the user's permissions? | The SSO entry gate, server-side; never the model |
| Where does the LLM help on documents? | Extracting JSON fields from contracts; Python does the aggregation |
| How do coding agents reach it? | A Remote MCP server exposing the same tools behind SSO |
| What's missing? | Any evaluation numbers |

## Sources

- [How Google builds a data center supply chain AI platform with ADK and MCP](https://developers.googleblog.com/how-google-builds-a-data-center-supply-chain-ai-platform-with-adk-and-mcp/), Nick Roan and Nestor Trejo Gimenez, Google Developers Blog, 22 December 2026. All facts about the platform are from the article. The diagram is my redraw from the text, and the SetuHaul and ServiceNow mapping, the "what the article doesn't tell you" points, the interview line and question are my own.

---

[RAG](./README.md) · [Home](../../README.md)
