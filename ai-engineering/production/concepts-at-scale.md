# Production concepts at scale

What changes when a prototype meets a real database, real traffic and real money. A guest session from a practitioner who builds multi-agent systems for large travel and enterprise customers.

**You are here:** a stand-alone reading note. Best after [Production architecture layers](./architecture-layers.md) and before [AI system design](../ai-system-design.md).

**Read first:** [Production architecture layers](./architecture-layers.md), [Agentic patterns](../agents/02-decide/01-when-to-use-an-agent.md). See the [learning path](../learning-tree.md#the-learning-path).

**Source:** FDE course guest session, 2026-07-20. The speaker's figures (user counts, timings, team sizes) are their own experience and are not checked.

```mermaid
flowchart TD
    Q["User question"] --> G["Input guardrails"]
    G --> C{"Semantic cache hit?"}
    C -- yes --> A["Answer"]
    C -- no --> R["Intent / router agent"]
    R -- FAQ --> K["Agentic RAG + citations"]
    R -- analytical --> S["Schema retrieval (table cards)"]
    S --> SQL["Write SQL, aggregate in the database"]
    SQL --> V["Validate"]
    V -- bad --> S
    V -- good --> A
    R -- transactional --> T["Tools (MCP) + human approval + audit"]
    K --> A
    T --> A
```

## 1. The thesis

- A prototype that works on a demo usually fails in production. Getting a design like the one above right takes many failed experiments. The speaker's rough number is ten or more, not a single shot.
- Two things decide quality: **context engineering** (what the model sees, when) and **architecture** (which parts exist and who does what). It is not mainly about picking a model.
- Real systems push toward **determinism**. Use a model only where you need judgement, and use rules or a small classifier elsewhere.

**Interview line:** "Production AI is context management plus architecture. I remove the LLM wherever a rule or a classifier does the job."

## 2. Agentic RAG

| | Traditional RAG | Agentic RAG |
| --- | --- | --- |
| Retrieval | One fixed step, top-K from a vector store | A bounded loop the agent controls |
| Quality check | None | The agent grades what came back and can retry |
| Query | Used as typed | Can be rewritten first |
| Sources | One knowledge base | Picks a source, or falls back to a tool such as an SQL query |
| One-word difference | | **Tools** |

An agent has three traits: it **reasons**, it **acts** (it has tools), and it decides on its own. Put it in the middle of retrieval and the pipeline becomes "decide how much to fetch, from where, whether it was enough". Bound the loop with a maximum number of retrievals and rewrites. The speaker says most traditional RAG in enterprise has been replaced by this, and that most interview candidates cannot state the difference.

Example: a policy-claims co-pilot rewrites a vague question, retrieves, finds the policy text insufficient, and falls back to an SQL query on the policy database.

## 3. Context at database scale

You cannot put a million rows or 40,000 columns in a context window, and a bigger window does not fix it. Send **descriptions of the data**, not the data.

| Technique | What it is | Why |
| --- | --- | --- |
| **Table card** | A short metadata record per table: name, **grain** (what one row means, for example one row per order line item), columns, sample values, joins. Embed the cards and retrieve the top K for each question | The model learns which tables and joins to use without reading rows |
| **Semantic layer** | Logic between raw tables and the model that defines business terms. "Profit" is revenue from one table minus costs from three others | The model composes metrics instead of guessing. It can be a knowledge graph, a system prompt, a skill, a schema or a vector store. It is a layer, not just a prompt |
| **Aggregate first** | A small model writes SQL that filters and aggregates in the database. Only the summary reaches the main model | Raw rows never enter the context. A prototype instead connects the whole database and lets the model pull rows |
| **Decompose** | Split a multi-table question into single-table sub-queries, one per table agent, then merge | Hard questions become small ones. Use your strongest model for the splitting and cheaper ones to write each SQL |
| **Pre-aggregated marts** | Store the answers or data for the top recurring questions | Sub-second answers for the common cases |

Worked example: a shopper asks the cancellation fee on a green chair among 200 orders over five years. Retrieve the order table card, join to the customer table, filter to that item, aggregate, and answer from the small result.

Validating generated SQL: a golden question set with expected results, and an LLM as a judge. For hard questions the speaker suggests a **multi-agent judge**: a supervisor splits the question, each table agent writes its part, the merged query is compared. A judge that is just another model is only a cheaper copy of the first.

## 4. Keep context small over time

| Technique | Idea |
| --- | --- |
| **Compaction and a scratchpad** | In a long chat, keep a working notebook you add to and prune, so the agent keeps what matters and stays fast. A local cache gives sub-second replies |
| **Prompt and answer caching** | In enterprise, about 20 questions cover about 80 percent of use. Perfect those and cache them. Refresh on a schedule (for example every morning) because answers go stale. Where to store the cache is its own cost decision |
| **Semantic cache** | Match a new question to a cached one by meaning, not exact text. The idea works for a shared shop or a small warehouse team, but the logic differs because question patterns differ |

## 5. Route by intent

Put a small, fast **intent or router agent** first, even for two or three intents. It can be a classical classifier such as a BERT model, which is more deterministic and cheaper than a general model.

| Intent (banking example) | Path |
| --- | --- |
| FAQ | Semantic cache, then agentic RAG with citations |
| Analytical | Schema retrieval, SQL, validate |
| Transactional | Tools, **human in the loop**, execute, audit log |

Transactions move real money, so a human approves them. A story from the session: a team at a large bank moves millions through AI and keeps people in the loop, and even partial automation of that volume is a large win.

A student example fits: for loyalty tiers in a hotel product, use a recommendation model and a propensity score computed deterministically, then give the score to the LLM to phrase. The LLM hallucinates when information is missing, so keep it out of the calculation.

## 6. Two case sketches

**Support triage.** Chat comes in, input guardrails (strip personal data, check for injection) run, the intent agent routes. FAQ goes to the semantic cache, then agentic RAG with citations. Actions use MCP tools. A human approves risky writes, then execute and audit. A draft reply is attached so the person only presses send. Output guardrails check schema, groundedness and faithfulness. Save the full trace.

**Warehouse analytics agent.** Question, semantic cache, intent agent, retrieve table cards, write SQL, run it, validate, then answer, with a chart if needed. If the result is bad, replan from schema retrieval. Cost is logged throughout. The speaker suggests AWS Bedrock with Bedrock guardrails, LangGraph or n8n for the flow, and a chart library such as CopilotKit for in-chat charts.

## 7. The build challenge

Design a **co-pilot for a SaaS platform** (examples named: Atlassian's Rovo, Datadog's Bits AI, Databricks' Genie). Deliver only an architecture diagram or a one-page note, not code. Include intent routing, agentic RAG over logs and metrics, many tables or databases, guardrails, caching, a golden set and evals, and observe the production constraints (scale, latency, cost). Use synthetic data if you build anything.

## Quick Q&A

| Question | Answer |
| --- | --- |
| One-word difference between RAG and agentic RAG? | Tools |
| What goes in a table card? | Name, grain, columns, sample values, joins |
| Why aggregate before the LLM? | Raw rows never reach the context, so it is cheaper and safer |
| Why a router agent? | Different intents need different paths, and a classifier is cheap and deterministic |
| Why cache the top 20 questions? | They cover most traffic, so answers are fast and cheap |
| Is faithfulness a retrieval or a generation metric? | See Notes |

## Notes

- **Corrected:** none found. The speaker's "context engineering and architecture" claim is a view, not a fact.
- **Added by me:** the diagram, the chooser tables and the answer to the faithfulness question: **faithfulness** is mostly a generation metric (does the answer stay true to the retrieved text). It depends on retrieval, and retrieval itself is judged by context precision, context recall or hit rate. Check [RAG and agent evals](../evals/rag-and-agent-evals.md).
- **Not verified:** the user and customer counts, "about ten failed experiments", the 80/20 figure, the claim that 9 of 10 interviewees fail the RAG question, the bank story, and the model names suggested for decomposition (as spoken, they may be out of date).
- **Left out:** the speaker's professional background and contact details.
- **Gap:** no worked code. The sources describe patterns, not an implementation.

---

[Production](./README.md) · [AI Engineering](../README.md) · [Home](../../README.md)
