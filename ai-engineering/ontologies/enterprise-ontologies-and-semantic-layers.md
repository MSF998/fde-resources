# Enterprise ontologies and semantic layers: Palantir, Unity Ontology, Fabric IQ, dbt and the CMDB

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Read first:** [What an ontology is](./what-is-an-ontology.md), [Context at database scale](../production/concepts-at-scale.md#3-context-at-database-scale). [RDF, RDFS and Turtle](./rdf-rdfs-and-turtle.md) helps for section 6. Read the [Unity Ontology article note](../rag/unity-ontology-context-layer.md) alongside section 3.

*Question this note answers: what do companies actually sell and build under the name "ontology" or "semantic layer", how do the main products differ, and where does a ServiceNow CMDB fit?*

## Why it matters to me

The FDE role was invented at Palantir, and Palantir's product is built around its Ontology. In December 2026 Databricks open-sourced Unity Ontology, Microsoft is previewing an ontology in Fabric IQ, and Snowflake leads the Open Semantic Interchange. An FDE client will likely already own one of these, and I need to say quickly what each one does and does not do. My own ServiceNow background is an asset here: a CMDB with CSDM is a working enterprise ontology, and I can explain these products by mapping them onto something I already build agents against.

## 1. The two families

| | Semantic layer | Enterprise ontology |
| --- | --- | --- |
| Main question | "How do we compute this number?" | "What exists in the business, how is it connected, and what can be done to it?" |
| Core parts | Entities and join keys, dimensions, metrics | Object types, properties, links, rules, and in some products actions |
| Consumers | BI tools, text-to-SQL agents | Apps, operational agents, BI |
| Writes back to systems? | No, read-only | Palantir and Fabric: yes, through governed actions |
| Examples | dbt Semantic Layer (MetricFlow), Cube, Snowflake semantic views, Databricks metric views | Palantir Ontology, Databricks Unity Ontology, Microsoft Fabric IQ ontology |

Thoughtworks' framing: "a well-governed semantic layer may cover analytics and retrieval needs", and a full ontology is for complex reasoning and cross-domain integration. Fabric makes the layering explicit: Power BI semantic models give "business intelligence", the ontology gives "operational intelligence", and DAX measures become ontology metrics.

## 2. Palantir Ontology

Palantir describes the Ontology as "an operational layer for the organization" and "in many settings… a digital twin of the organization". It has two sides:

| Side | Parts | Definition (Palantir docs) |
| --- | --- | --- |
| Semantic | Object type | "The schema definition of a real-world entity or event" |
| | Property | "A characteristic of a real-world entity or event" |
| | Link type | "A relationship between two object types" |
| | Interface | The shape and capabilities shared by several object types (polymorphism) |
| Kinetic | Action type | "A set of changes or edits to objects, property values, and links that a user can take at once", with rules, submission criteria, side effects and permissions |
| | Function | Code that takes parameters (including objects) and returns an output |
| | Dynamic security | Permissions on objects and actions |

**How data becomes objects.** Palantir's own analogy: dataset ≈ object type, row ≈ object, column ≈ property, field ≈ property value, join ≈ link type. Funnel pipelines index datasets (batch or streaming) into Object Storage v2. Committed action edits land in a writeback dataset.

**How agents use it.** AIP Agent Studio gives agents typed tools: "Object query" (filter, aggregate and traverse links on chosen object types, with only chosen properties visible), "Action" (runs an ontology edit automatically or after user confirmation), and "Function". External agents connect through **Ontology MCP**: each object type is reachable through a SQL tool, each action type "becomes its own MCP tool", and calls run with the user's permissions. By default, actions an AI starts are staged and reviewed by a human.

**Why FDEs care.** Palantir created the FDE role, and around 2016, when Foundry launched, many FDEs moved into core engineering and turned field work into product. Mapping a customer's datasets into objects, links and actions once, and then reusing that for every app and agent, is what turns one-off integration into a product. That link between the Ontology and the FDE model is my inference: Palantir's docs do not state it.

## 3. Databricks Unity Ontology (December 2026)

| Date | Event |
| --- | --- |
| 16 Jun 2026 | Genie Ontology announced at Data + AI Summit as the context layer for Genie One. Ali Ghodsi: "that's not an AI problem, that's a context problem" |
| 11 Nov 2026 | Genie Ontology generally available |
| 16 Dec 2026 | Renamed and extended as **Unity Ontology**, "an open, governed context layer", inside Unity Catalog, with an initial open-source version |

What it holds:

| Part | What it is |
| --- | --- |
| Domains | Business areas that group assets |
| Pages | Curated, governed definitions, e.g. "Finance's approved definition of net revenue retention". In the open-source version, typed pages are Class (maps to a table), Property (maps to a column) and Relationship (with a cardinality such as `MANY_TO_ONE`) |
| Metric Views | Governed metric calculations |
| Snippets | Knowledge learned automatically from data, queries, dashboards and documents ("bronze" knowledge) that can be promoted to Pages |
| OntoRank | Ranks results so governed definitions win |
| Unity Search, Unity Gateway | Permission-aware search across content, and governed live MCP connections |

**For agents:** any MCP client can connect. Tools in the open-source version include `ontology_search`, `ontology_get_asset_info`, `ontology_list_domains`, `ontology_create_page` (drafts only) and `ontology_submit_feedback`. "MCP tools run as the caller. No tool publishes or modifies existing pages", and a snippet is shown only if the caller can read every table it links to.

**Open source:** the `ontology` branch of Unity Catalog OSS. Its usage docs say RDF and OWL import and export work today (Turtle, N-Triples, RDF/XML, JSON-LD), with Apache Ossie and OKF support planned; the Latent Space article described all of these formats as planned, so go by the docs. The licence of that branch was not stated in the sources I read. The article itself has its own note: [Context layers: Unity Ontology](../rag/unity-ontology-context-layer.md).

**Compared with Palantir:** Unity Ontology is mainly a definitions and context layer (glossary pages, learned snippets, metric views, typed classes). It has no action or writeback layer of its own; agents act elsewhere. Latent Space describes the contrast as Palantir's "digital twin" vs a "self-updating knowledge base".

**Claims to treat with care:** Databricks reports Genie answering 91% of business questions correctly on a Turing-built benchmark, against 45% and 58% for two frontier agents. That is a vendor benchmark.

## 4. Microsoft Fabric IQ ontology (preview)

Announced at Ignite on 18 Nov 2025 and still in preview in December 2026. Microsoft's docs: "Ontology is the business context and semantic modeling layer between enterprise data and the experiences that consume it", and it "isn't itself a general-purpose data-query engine".

- **Parts:** entity types, entity instances, properties, relationships, metrics (from DAX measures), rules ("natural-language statement of business logic"), namespaces and data bindings.
- **Bindings:** to lakehouses, warehouses, eventhouses, semantic models and more. "Source data remains in the system that owns it."
- **Graph** is an optional execution layer for multi-hop and shortest-path questions.
- **Agents:** Fabric data agents, Operations agents and Foundry agents use it. The built-in ontology agent works "proposal-first", and OneLake security plus source row, object and column security apply.

## 5. Semantic layers

| Product | Core constructs | Agent access |
| --- | --- | --- |
| dbt Semantic Layer (MetricFlow) | Semantic models (one per dbt model), entities (primary, unique, foreign, natural), dimensions (categorical, time), metrics (simple, ratio, cumulative, derived, conversion). Joins are built at query time by following shared entity names. MetricFlow became Apache 2.0 on 28 Oct 2025 | Semantic Layer APIs |
| Cube | Cubes (business entities with measures, dimensions, joins), views (curated datasets), pre-aggregations | SQL API with `MEASURE`, REST, GraphQL, an MCP server; access policies apply to agents too |
| Snowflake semantic views | Logical tables, relationships, facts, metrics, dimensions, created with `CREATE SEMANTIC VIEW` | Cortex Analyst and Cortex Agents generate SQL from them |
| Databricks metric views | Sources, dimensions, measures, filters, joins; window measures, materialisation, agent metadata such as synonyms | Genie agents, SQL, BI tools |

**Open Semantic Interchange (OSI):** launched by Snowflake and partners on 23 Sep 2025, spec v0.1 under Apache 2.0 on 27 Jan 2026 (datasets, metrics, dimensions, relationships, contexts), accepted into the Apache Incubator as **Apache Ossie** on 10 Jul 2026. Databricks, dbt Labs, Salesforce and others are members. The point: define a metric once and move it between tools instead of locking it into one vendor.

## 6. Industry and system ontologies you can reuse

| Ontology | Domain | Format and owner |
| --- | --- | --- |
| FIBO | Finance (business entities, securities, loans, derivatives and more) | OWL, EDM Council and OMG, MIT licence, quarterly releases |
| schema.org | Web entities (people, products, events, organisations) | Used as JSON-LD, RDFa or Microdata; "over 45 million web domains" as of 2024 |
| SNOMED CT, ICD, LOINC | Health | See [healthcare ontologies](./healthcare-ontologies.md) |
| ServiceNow CMDB with CSDM | IT services | Tables and relationships inside ServiceNow |

**The CMDB as an ontology.** ServiceNow's CMDB has:

- A class hierarchy by table extension: `cmdb` → `cmdb_ci` → `cmdb_ci_computer` → `cmdb_ci_server` → `cmdb_ci_unix_server`. "Each time a CI has a single different attribute from its parent, the classification hierarchy branches."
- Typed, directional relationships in `cmdb_rel_ci`, written as parent / child descriptors: Depends on / Used by, Runs on / Runs, Hosted on / Hosts, Contains / Contained by.
- Suggested relationships per class (`cmdb_rel_type_suggest`) and governance rules that block disallowed types.
- The Identification and Reconciliation Engine (IRE), which stops duplicate CIs.
- CSDM 5 on top, a prescriptive model in seven domains with classes such as business application (`cmdb_ci_business_app`), application service (`cmdb_ci_service_auto`) and service offering (`service_offering`).

| Ontology idea | CMDB equivalent |
| --- | --- |
| Class hierarchy | Table extension from `cmdb_ci` |
| Property | Column on the CI table |
| Object property with an inverse | `cmdb_rel_ci` row with a "Depends on / Used by" type |
| Allowed relations | Suggested relationships and governance rules |
| Entity resolution (`owl:sameAs` problems) | IRE identification rules |

## 7. Worked example: one question through three layers

Question from an operations manager: *"Which customer-facing services had a P1 incident last week, and what was their mean time to resolve?"*

1. **Ontology** answers "which services, and how are they linked": incident `affects` CI, CI `Used by` application service, service `offered as` customer-facing offering. An agent walks these links.
2. **Semantic layer** answers "how is mean time to resolve computed": one governed metric (resolved_at minus opened_at, averaged, excluding cancelled tickets), so every agent and dashboard gets the same number.
3. **Action layer** (Palantir style) answers "what can I do now": a typed action "Raise problem record for service", which the agent proposes and a human confirms.

Without (2), two agents compute MTTR two ways and disagree. Without (1), the agent has to guess joins across `incident`, `cmdb_ci` and `cmdb_rel_ci`. Without (3), the agent either cannot act or acts through an unrestricted API.

## 8. For and against, as of late 2026

**For:**
- "One definition feeding every agent means you stop getting three different answers to the same question" (Michael Leone, Moor Insights, in CIO.com).
- BCG: with a shared ontology, integrations grow linearly rather than point to point; "Don't outsource your ontology wholesale."
- Permissions and actions come built in: Palantir actions can require confirmation, Databricks MCP tools run as the caller, Fabric honours row and column security.

**Against:**
- "If your data and governance aren't already in order, this just speeds up your existing mess" (Leone).
- Without ownership, an ontology risks becoming "another stale metadata project with a more sophisticated name" (Stephanie Walter, HyperFRAME).
- Thoughtworks: "Construction is a one-time event, but reconciliation is continuous", and "Layered over ungoverned data, even a sophisticated model adds confidence without adding correctness." Their advice: start with one use case, treat the ontology as a product, let LLMs draft and experts review.
- I found no independent benchmark showing ontology-grounded agents beat RAG or text-to-SQL baselines; the published numbers are vendor-run.

**Interview line:** "A semantic layer standardises how metrics are computed; an enterprise ontology models the business objects, their links and, in Palantir's case, the actions you may take on them. Palantir is the operational digital twin with governed writeback; Databricks Unity Ontology is an open, permission-aware context layer agents reach over MCP; Fabric IQ binds an ontology to live OneLake data. For a client I start with the questions and actions their agents need, reuse what they already have, often a CMDB or a dbt project, and budget for continuous reconciliation, not a one-off build."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Semantic layer vs ontology in one line? | Semantic layer: how to compute metrics. Ontology: what exists, how it connects, what can be done |
| Palantir's two sides? | Semantic (objects, properties, links) and kinetic (actions, functions, security) |
| How does an external agent use Palantir's Ontology? | Ontology MCP: SQL reads on object types, one MCP tool per action type, user permissions |
| What is Unity Ontology? | Databricks' open, governed context layer in Unity Catalog (Dec 2026): domains, pages, metric views, learned snippets, MCP tools |
| What is Apache Ossie? | The Open Semantic Interchange spec for portable metric definitions, in the Apache Incubator since Jul 2026 |
| How is a CMDB an ontology? | Class hierarchy by table extension, typed directional relationships, allowed-relationship rules, entity resolution |
| Biggest risk of an enterprise ontology? | Maintenance: it goes stale without an owner and continuous reconciliation |

## Sources

- Palantir: [Core concepts](https://www.palantir.com/docs/foundry/ontology/core-concepts/), [Ontology overview](https://www.palantir.com/docs/foundry/ontology/overview/), [Ontology system](https://palantir.com/docs/foundry/architecture-center/ontology-system/), [Action types](https://palantir.com/docs/foundry/action-types/overview/), [Agent Studio tools](https://palantir.com/docs/foundry/agent-studio/tools), [Ontology MCP](https://palantir.com/docs/foundry/ontology-mcp/overview/), [OMCP sample architecture](https://palantir.com/docs/foundry/ontology-mcp/sample-architecture/), [Why create an Ontology](https://www.palantir.com/docs/foundry/ontology/why-ontology).
- Gergely Orosz, [Forward deployed engineers](https://newsletter.pragmaticengineer.com/p/forward-deployed-engineers), Pragmatic Engineer, 12 Aug 2025.
- Databricks: [Introducing Unity Ontology](https://databricks.com/blog/introducing-unity-ontology-open-governed-context-layer-enterprise-ai) (16 Dec 2026), [Genie One press release](https://www.databricks.com/company/newsroom/press-releases/databricks-launches-genie-one-all-new-agentic-coworker-every-team) (16 Jun 2026), [Unity Catalog OSS ontology docs](https://github.com/unitycatalog/unitycatalog/blob/ontology/docs/usage/ontology.md), [metric views](https://docs.databricks.com/aws/en/business-semantics/metric-views).
- [Latent Space: Why Databricks open-sourced Unity Ontology](https://latent.space/p/databricks-unity-ontology/) (18 Dec 2026).
- Microsoft: [Fabric IQ overview](https://learn.microsoft.com/en-us/fabric/iq/overview), [Fabric IQ ontology overview](https://learn.microsoft.com/en-us/fabric/iq/ontology/overview), [Fabric IQ announcement](https://community.fabric.microsoft.com/blog/fbc_fabricupdatesblogs/from-data-platform-to-intelligence-platform-introducing-microsoft-fabric-iq/5172484) (18 Nov 2025).
- [dbt semantic models](https://docs.getdbt.com/docs/build/semantic-models), [dbt metrics](https://docs.getdbt.com/docs/build/metrics-overview), [Cube docs](https://docs.cube.dev/docs/introduction), [Snowflake semantic views](https://docs.snowflake.com/en/user-guide/views-semantic/overview), [Apache Ossie updates](https://ossie.apache.org/updates/), [Snowflake OSI blog](https://www.snowflake.com/en/blog/open-semantic-interchanges-specs-finalized/).
- [FIBO](https://spec.edmcouncil.org/fibo/), [FIBO on GitHub](https://github.com/edmcouncil/fibo), [schema.org](https://schema.org/).
- ServiceNow: [CMDB schema model](https://www.servicenow.com/docs/r/zurich/servicenow-platform/configuration-management-database-cmdb/c_ConfigurationManagementDatabase.html), [CI relationships](https://www.servicenow.com/docs/r/zurich/servicenow-platform/configuration-management-database-cmdb/c_CIRelationships.html), [CSDM 5 community post](https://www.servicenow.com/community/common-service-data-model-forum/top-features-of-csdm-5-what-you-need-to-know/m-p/3294791) (no official release date found).
- Debate: [CIO.com, 17 Jun 2026](https://www.cio.com/article/4186154/from-rag-to-ontology-databricks-bets-on-context-as-the-key-to-trusted-ai-agents-2.html), [Thoughtworks, 17 Jun 2026](https://www.thoughtworks.com/insights/blog/data-strategy/why-ontologies-matter-fail-build-anyway), [BCG, May 2026](https://www.bcg.com/publications/2026/your-ai-wont-scale-without-a-shared-language).
- Added by me: the comparison tables, the CMDB mapping and the worked example.

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
