# Ontologies as agent context: typed tools, actions and MCP context layers

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Read first:** [Enterprise ontologies and semantic layers](./enterprise-ontologies-and-semantic-layers.md), [Ontologies with LLMs](./ontologies-with-llms.md), [MCP](../tools-and-mcp/model-context-protocol/README.md), [Authorising agent actions](../safety/authorising-agent-actions.md)

*Question this note answers: how do I give an agent an ontology as its context and toolset, so it reads the business through governed definitions and acts only through typed, permissioned actions?*

## Why it matters to me

My ServiceNow agents today call generic tools such as "run this query" or "update this record", and the guardrails live in prompts. The 2026 pattern from Palantir, Databricks and Microsoft is different: the ontology generates the agent's tools, reads go through governed definitions, and every write is a named action with typed parameters, permissions and, by default, a human review. I can build the same shape with LangGraph, MCP and Bedrock, and it answers the question FDE clients ask first: "how do you stop the agent doing something it shouldn't?"

## 1. Nouns, verbs and rules

Palantir's own framing: objects, properties and links are the business's **nouns**; actions are the **verbs**, the "kinetic, real-world execution". An agent needs three things from an ontology:

| Agent need | Ontology part | Tool shape |
| --- | --- | --- |
| Know what words mean | Classes, definitions, synonyms, governed metrics | `search_definitions("net revenue retention")` |
| Read the current state | Object types and links over live data | `query_objects(type, filter, follow_links)` |
| Change something | Action types with typed parameters, rules and permissions | One tool per action: `raise_problem_record(service_id, reason)` |

## 2. How the vendors expose it

| | Palantir Ontology MCP | Databricks Unity Ontology MCP | Neo4j MCP server | Fabric IQ |
| --- | --- | --- | --- | --- |
| Reads | Each object type through a SQL tool | `ontology_search`, `ontology_get_asset_info`, `ontology_list_domains` | `get-schema`, `read-cypher` (rejects writes) | Data agents over the ontology |
| Writes | "Each action type… becomes its own MCP tool" | Drafts only: `ontology_create_page`, feedback | `write-cypher`, documented as "Use only in development environments" | Operations agents, proposal-first |
| Permissions | The user's permissions plus app restrictions; AI actions staged for human review by default | "MCP tools run as the caller"; snippets shown only if the caller can read every linked table | Read-only mode hides write tools | OneLake security and source row, object and column rules |

The common rule across all four: **the agent never gets a generic write path.** It either writes through a named action whose checks run on the server, or it only proposes.

## 3. Why typed actions constrain an agent

A typed action is a closed vocabulary. The agent cannot invent an operation; it can only pick one and fill in parameters, and the server checks them.

| Free-form tool | Ontology action |
| --- | --- |
| `update_record(table, sys_id, fields: dict)` | `reassign_incident(incident_id, assignment_group)` |
| The agent can write any field on any table | Only two parameters, both typed |
| Validation lives in the prompt | Submission criteria run on the server: incident must be open, group must exist and be active |
| Permissions: whatever the service account has | The calling user's permissions on that action |
| Audit says "record updated" | Audit says "reassign_incident by agent for user X, reason Y" |

This is the same idea as Pydantic-typed tools in LangGraph. The ontology makes the tool catalogue **derive from the business model**, so a new action type means a new tool with no prompt changes.

## 4. Worked example: an ontology-backed ITSM agent in LangGraph

Ontology (from earlier notes): Incident, ConfigurationItem, Application, Server, CriticalService, KnowledgeArticle; `affects`, `dependsOn` (transitive), `supports`, `resolvedBy`; MajorIncident is an incident that affects a critical service.

**Tools generated from it** (illustrative design, not run):

```python
from pydantic import BaseModel, Field
from typing import Literal

class ImpactQuery(BaseModel):
    """Read: which CIs and open incidents are affected if this CI fails."""
    ci_id: str = Field(description="Canonical CI ID, e.g. srv9")
    max_hops: int = Field(default=5, le=10)

class ReassignIncident(BaseModel):
    """Action: move an open incident to another assignment group."""
    incident_id: str
    assignment_group: str
    reason: str = Field(min_length=10)

class LinkKnowledgeArticle(BaseModel):
    """Action: record that a knowledge article resolved an incident."""
    incident_id: str
    article_id: str

ALLOWED_ACTIONS = {"ReassignIncident": "user_confirm", "LinkKnowledgeArticle": "auto"}
```

**Behaviour:**

1. `ImpactQuery("srv9")` runs a fixed, parameterised SPARQL or Cypher template (`dependsOn+` backwards, capped at `max_hops`) on a read-only connection. The agent never writes free-form queries for this common question.
2. For questions outside the templates, a text-to-SPARQL tool sees only the relevant part of the ontology and goes through the domain and range check from [ontologies with LLMs](./ontologies-with-llms.md#4-text-to-sparql-the-strongest-evidence-for-a-semantic-layer), answering "unknown" if it fails.
3. `ReassignIncident` goes to a LangGraph `interrupt` for the user to confirm, mirroring Palantir's "staged by AI, reviewed by a human" default. `LinkKnowledgeArticle` is low risk and runs straight away.
4. The action handler re-checks the rules on the server (incident open, group active, user allowed), then calls ServiceNow.

```mermaid
flowchart LR
    U[User question] --> AG[Agent]
    AG -- read --> IQ[ImpactQuery template]
    AG -- read --> TQ[Checked text-to-SPARQL]
    IQ --> KG[(Ontology-backed graph, read-only role)]
    TQ --> KG
    AG -- write --> ACT{Action type}
    ACT -- low risk --> SRV[Server-side checks, then ServiceNow API]
    ACT -- high risk --> HUM[Human confirms] --> SRV
```

## 5. MCP as the delivery format

MCP is how the same ontology tools reach any agent: Claude, ChatGPT, Copilot, Bedrock AgentCore or a LangGraph app. Design rules taken from the products above:

- **Run as the caller.** Pass the user's identity through, never one powerful service account (see [OAuth in depth](../safety/oauth-in-depth.md) and [authorising agent actions](../safety/authorising-agent-actions.md)).
- **Separate read and write servers**, or a read-only mode that hides write tools, as Neo4j's server does.
- **One tool per action type**, with typed parameters, not a generic "execute".
- **Schema on demand.** A `get_schema` or `search_definitions` tool lets the agent pull only the relevant part of the ontology instead of stuffing it all into the prompt.
- **Writes return a proposal or an ID to confirm**, not an immediate change, unless the action is low risk.

## 6. What the evidence does and does not show

- **Shown:** ontology context improves query generation (16.7% to 54.2% in the data.world benchmark, 72.55% with checks) and grounded question answering (OG-RAG's +40% correctness). See [ontologies with LLMs](./ontologies-with-llms.md).
- **Vendor-reported:** Databricks' 91% vs 45% and 58% on a Turing-built benchmark.
- **Not shown:** I found no controlled study measuring **agent** hallucination or task success with ontology-typed MCP tools against free-form tools. Say "it constrains what the agent can do and improves query accuracy", not "it eliminates hallucination".

**Interview line:** "I treat the ontology as the agent's tool catalogue. Definitions and governed metrics come through a search tool, reads go through fixed query templates or checked text-to-SPARQL on a read-only role, and every write is a typed action with server-side checks, the caller's permissions and human confirmation for risky ones. That is the pattern Palantir's Ontology MCP and Databricks' Unity Ontology use, and I can build it with LangGraph interrupts and MCP. The evidence is strong for query accuracy and weaker for agent behaviour, so I measure it with evals on the client's own tasks."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Nouns and verbs in Palantir terms? | Objects, properties and links are nouns; action types are verbs |
| How does Palantir expose actions to external agents? | Ontology MCP: each action type becomes its own MCP tool |
| What can Databricks' MCP tools write? | Only draft pages and feedback; nothing published is changed |
| Why one tool per action instead of a generic update tool? | Closed vocabulary, typed parameters, server-side rules, per-action permissions and a clear audit trail |
| Whose permissions should an ontology tool use? | The calling user's |
| How do you keep a human in the loop in LangGraph? | Route high-risk actions to an interrupt that waits for confirmation |
| Is there proof ontology tools reduce agent hallucination? | Not directly; the evidence is for query accuracy and grounded QA |

## Sources

- Palantir: [Why create an Ontology](https://www.palantir.com/docs/foundry/ontology/why-ontology), [Ontology MCP overview](https://palantir.com/docs/foundry/ontology-mcp/overview/), [OMCP sample architecture](https://palantir.com/docs/foundry/ontology-mcp/sample-architecture/), [Agent Studio tools](https://palantir.com/docs/foundry/agent-studio/tools), [Ontology system](https://palantir.com/docs/foundry/architecture-center/ontology-system/).
- Databricks: [Introducing Unity Ontology](https://databricks.com/blog/introducing-unity-ontology-open-governed-context-layer-enterprise-ai), [Unity Catalog OSS ontology docs](https://github.com/unitycatalog/unitycatalog/blob/ontology/docs/usage/ontology.md).
- [Neo4j MCP server tools](https://neo4j.com/docs/mcp/current/tools/).
- Microsoft: [Fabric IQ ontology overview](https://learn.microsoft.com/en-us/fabric/iq/ontology/overview).
- Evidence: [data.world benchmark](https://ar5iv.labs.arxiv.org/html/2311.07509), [Ontologies to the Rescue](https://arxiv.org/html/2405.11706v1), [OG-RAG](https://arxiv.org/html/2412.15235v1).
- Added by me: the tool design, the LangGraph flow and the comparison tables.

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
