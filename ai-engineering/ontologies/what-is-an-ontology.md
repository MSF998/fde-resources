# What an ontology is, and how it differs from a taxonomy, a schema and a knowledge graph

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Read first:** [Graphs and triples](./graphs-and-triples.md), [Sets and logic for ontologies](./sets-and-logic-for-ontologies.md), [Taxonomy and hierarchical retrieval](../rag/taxonomy.md)

*Question this note answers: what exactly is an ontology, what is it made of, and where does it sit next to a vocabulary, a taxonomy, a database schema, a semantic layer and a knowledge graph?*

## Why it matters to me

"Ontology" is now a product word: Palantir sells one, Databricks open-sourced Unity Ontology in December 2026, Microsoft ships one in Fabric IQ. In FDE interviews and client meetings it will be used loosely, often to mean "a glossary" or "our data model". I need a precise definition so I can tell a client which of the six things on the ladder below they actually need. For my ServiceNow work, the CMDB class tree plus typed CI relationships is already most of an ontology, and naming it that way makes the knowledge-gap detector and ticket agents easier to explain.

## 1. The definition

The most quoted definition is Studer, Benjamins and Fensel (1998), building on Gruber (1993) and Borst (1997):

> An ontology is "a formal, explicit specification of a shared conceptualization".

Read it word by word (a common teaching paraphrase, not Studer's own wording):

| Word | Meaning | ITSM example |
| --- | --- | --- |
| Conceptualization | A model of which kinds of things exist in a domain and how they relate | Tickets affect configuration items, which depend on other CIs |
| Specification | It is written down | A file, not a whiteboard |
| Explicit | The concepts and their constraints are stated, not left to the reader | "An incident is a ticket" is a line, not an assumption |
| Formal | A machine can read it **and reason over it** | A program can infer that INC001 is a ticket |
| Shared | A group agreed on it | Service desk, CMDB owners and the agent all use the same meaning |

Gruber's later, more practical definition: an ontology "defines a set of representational primitives with which to model a domain", typically classes, attributes and relationships, with "their meaning and constraints on their logically consistent application".

The word that separates an ontology from everything below it on the ladder is **formal**: there is logic a machine can apply.

## 2. The building blocks

| Block | What it is | Example |
| --- | --- | --- |
| Class (concept) | A kind of thing, a set | `Incident`, `Application`, `KnowledgeArticle` |
| Individual (instance) | One specific thing | `INC001`, `payrollApp` |
| Object property (relation) | Links two individuals | `affects`, `dependsOn`, `resolvedBy` |
| Datatype property (attribute) | Links an individual to a value | `priority 2`, `openedAt 2026-12-20` |
| Axiom | A rule that must hold, which a reasoner can use | "Incident is a subclass of Ticket", "Incident and ChangeRequest are disjoint", "dependsOn is transitive" |
| Annotation | Human text: labels, synonyms, definitions | `rdfs:label "Incident"@en`, `skos:altLabel "INC"` |

Two halves, named in description logic:

- **TBox** (terminology): the classes, properties and axioms. The rules of the domain. Changes slowly.
- **ABox** (assertions): the facts about individuals. Changes constantly.

Noy and McGuinness put it as "an ontology together with a set of individual instances of classes constitutes a knowledge base". In industry, the ABox part is what people call a **knowledge graph**.

## 3. The ladder: from word list to ontology

Each step adds something. Most real projects stop at the step that answers their questions.

| Step | Adds | Can a machine infer? | Example | Note in this repo |
| --- | --- | --- | --- | --- |
| Controlled vocabulary | A fixed list of allowed terms | No | Category picklist: Hardware, Software, Network | |
| Taxonomy | A broader/narrower tree | Only "walk up the tree" | Lending → Secured loans → Home loan | [Taxonomy](../rag/taxonomy.md) |
| Thesaurus (SKOS) | Synonyms (`altLabel`), "related" links | No logic. SKOS "is not a formal knowledge representation language" | "Home loan", alt "Mortgage", related "Property valuation" | |
| Ontology (RDFS/OWL) | Classes, typed relations, axioms with formal meaning | Yes: new facts and contradictions | "A Home loan is a Loan secured by some Property" | This branch |
| Knowledge graph | Lots of instance facts, typed by an ontology | Yes, if an ontology is attached | `HL101 securedBy P101` | [GraphRAG](../rag/graphrag.md) |

A knowledge graph may use an ontology and a taxonomy, but needs neither (Microsoft GraphRAG builds one with only four generic entity types).

## 4. Ontology vs database schema vs semantic layer

| | Database schema | Semantic layer (dbt, Cube, Snowflake semantic views) | Ontology |
| --- | --- | --- | --- |
| Describes | How data is stored: tables, columns, keys | How to compute business numbers: metrics, dimensions, join paths | What things exist and how they relate, with rules |
| Level | Logical or physical | Analytical | Semantic (meaning) |
| Missing value | False or NULL (closed world) | Not its concern | Unknown (open world) |
| Example question | "Which rows are in `incident`?" | "What was mean time to resolve last quarter?" | "Which critical services are at risk if srv9 fails?" |
| Inference | No (beyond views) | No | Yes |
| Actions | No | No | In enterprise products, yes (Palantir action types) |

Gruber's point: a primary key is a modelling artifact that "denotes nothing in the domain", while an ontology aims to be independent of how data is stored. In practice you **map** an ontology onto existing tables (Palantir: dataset ≈ object type, row ≈ object, column ≈ property, join ≈ link). See [enterprise ontologies and semantic layers](./enterprise-ontologies-and-semantic-layers.md).

## 5. Worked example: a small ITSM ontology on paper

Competency question (what the ontology must answer): *"When server srv9 is down, which open incidents and which critical services are affected?"*

**TBox**

| Classes | Properties | Axioms |
| --- | --- | --- |
| Ticket, Incident, ChangeRequest | `affects`: Ticket → ConfigurationItem | Incident ⊆ Ticket, ChangeRequest ⊆ Ticket |
| ConfigurationItem, Application, Server | `dependsOn`: CI → CI | Incident and ChangeRequest are disjoint |
| CriticalService | `supports`: inverse of dependsOn | dependsOn is transitive |
| KnowledgeArticle | `resolvedBy`: Ticket → KnowledgeArticle | MajorIncident = Incident and (affects some CriticalService) |

**ABox**

```
INC001 a Incident ; affects payrollApp .
payrollApp a Application, CriticalService ; dependsOn db01 .
db01 dependsOn srv9 .
srv9 a Server .
```

**What a reasoner adds** (run with HermiT in the [OWL note](./owl-and-reasoning.md#5-worked-example-run-with-a-real-reasoner)):

- `INC001 a Ticket` (subclass), `INC001 a MajorIncident` (it affects a critical service).
- `payrollApp dependsOn srv9` (transitivity), so `srv9 supports payrollApp` (inverse).
- The competency question now has a direct answer without hand-written joins.

What a taxonomy could not do: it could say "Application is a kind of CI". It could not say "dependsOn is transitive" or "a major incident is one that affects a critical service", and it could not compute either.

## 6. Kinds of ontology you will meet

| Kind | Scope | Examples |
| --- | --- | --- |
| Upper (top-level) | Domain-neutral categories: object, process, quality | BFO (ISO/IEC 21838-2:2021), DOLCE (21838-3:2023) |
| Domain / reference | One industry, shared across organisations | SNOMED CT (health), FIBO (finance), schema.org (web) |
| Application / enterprise | One company's or one system's model | A ServiceNow CMDB with CSDM, a Palantir Foundry ontology |

Rule of thumb from Ontology Development 101: reuse a domain ontology where one exists, and model only what your application needs.

**Interview line:** "An ontology is a formal, shared model of a domain: classes, typed relationships and axioms a machine can reason over. A taxonomy only gives a tree of terms, a schema only says how data is stored, and a semantic layer only says how to compute metrics. A knowledge graph is the instance data, usually typed by an ontology. I start from the client's competency questions and climb the ladder only as far as those questions need."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Define an ontology | A formal, explicit specification of a shared conceptualization (Studer et al. 1998) |
| TBox vs ABox? | TBox: classes, properties, axioms. ABox: facts about individuals |
| Taxonomy vs ontology? | A taxonomy is a tree of terms. An ontology adds typed relations and axioms a reasoner can use |
| Is SKOS an ontology language? | No. It shares thesauri and taxonomies and is "not a formal knowledge representation language" |
| Schema vs ontology? | A schema says how data is stored (closed world). An ontology says what things mean (open world) |
| Is a knowledge graph an ontology? | No. It is instance data, often typed by an ontology |
| What is a competency question? | A question the ontology must answer. It scopes and tests the design |

## Sources

- Tom Gruber, [Ontology (definition)](https://tomgruber.org/writing/definition-of-ontology/), Encyclopedia of Database Systems: the 1993 and 2008 definitions, ontology vs schema.
- Fabian Neuhaus, [What is an Ontology?](https://arxiv.org/pdf/1810.09171) (2018): Borst and Studer et al. and why the definition is a slogan.
- Natalya Noy and Deborah McGuinness, [Ontology Development 101](https://protege.stanford.edu/publications/ontology_development/ontology101-noy-mcguinness.html), Stanford: classes, slots, facets, knowledge base, competency questions.
- [SKOS Reference](https://www.w3.org/TR/skos-reference/), W3C Recommendation, 2009.
- [OWL 2 Primer](https://www.w3.org/TR/owl2-primer/), W3C, 2012.
- [Palantir Ontology core concepts](https://www.palantir.com/docs/foundry/ontology/core-concepts/) (dataset to object mapping).
- [ISO/IEC 21838](https://en.wikipedia.org/wiki/ISO/IEC_21838) (secondary source for the upper-ontology parts and years).
- Added by me: the ladder, the comparison table and the ITSM example.

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
