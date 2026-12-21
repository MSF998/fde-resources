# Ontologies

Formal models of a domain (things, how they relate, and the rules between them) and how AI systems use them: to build cleaner knowledge graphs, to ground LLM answers, and to give agents governed context and safe actions.

Start here after [RAG stage 6, taxonomy](../rag/taxonomy.md). The first two notes are prerequisites written from zero.

## The flow

Read in this order. Each note has a **Read first** line, a "Why it matters to me" section, a worked example and a Quick Q&A.

```mermaid
flowchart TD
    P1["1. Graphs and triples (prerequisite)"] --> P2["2. Sets and logic (prerequisite)"]
    P2 --> W["3. What an ontology is"]
    W --> R["4. RDF, RDFS and Turtle"]
    R --> O["5. OWL and reasoning"]
    R --> S["6. SPARQL and SHACL"]
    O --> S
    W --> E["7. Enterprise ontologies and semantic layers"]
    O --> H["8. Healthcare ontologies"]
    S --> L["9. Ontologies with LLMs"]
    E --> A["10. Ontologies as agent context"]
    L --> A
    H --> D["11. Designing an ontology as an FDE"]
    A --> D
```

| # | Note | What it covers |
| --- | --- | --- |
| 1 | [Graphs and triples](./graphs-and-triples.md) *prerequisite* | Nodes, edges, paths, triples, RDF vs property graphs, a traversal in plain Python |
| 2 | [Sets and logic for ontologies](./sets-and-logic-for-ontologies.md) *prerequisite* | Classes as sets, "some" and "only", inference, open vs closed world, no unique names |
| 3 | [What an ontology is](./what-is-an-ontology.md) | Definition, building blocks, TBox and ABox, the ladder from vocabulary to knowledge graph, schema vs semantic layer vs ontology |
| 4 | [RDF, RDFS and Turtle](./rdf-rdfs-and-turtle.md) | IRIs, literals, Turtle, JSON-LD, RDFS entailment, the domain and range trap, rdflib |
| 5 | [OWL and reasoning](./owl-and-reasoning.md) | Axioms, defined classes, what a reasoner computes, EL, QL and RL profiles, HermiT from Python |
| 6 | [SPARQL and SHACL](./sparql-and-shacl.md) | Queries and property paths, closed-world validation, how inference changes validation, competency questions as tests |
| 7 | [Enterprise ontologies and semantic layers](./enterprise-ontologies-and-semantic-layers.md) | Palantir, Databricks Unity Ontology, Fabric IQ, dbt, Cube, Snowflake, Apache Ossie, FIBO, the ServiceNow CMDB |
| 8 | [Healthcare ontologies](./healthcare-ontologies.md) | SNOMED CT and ECL, ICD-10 and ICD-11, LOINC, RxNorm and Indian drug codes, FHIR terminology, UMLS, OMOP, LLM coding accuracy |
| 9 | [Ontologies with LLMs](./ontologies-with-llms.md) | Schema-guided extraction, grounding, SHACL repair, text-to-SPARQL evidence, OG-RAG vs GraphRAG, LLMs as ontology engineers |
| 10 | [Ontologies as agent context](./ontologies-as-agent-context.md) | Nouns and verbs, typed action tools, MCP context layers, an ontology-backed LangGraph agent |
| 11 | [Designing an ontology as an FDE](./designing-an-ontology-as-an-fde.md) | Competency questions, reuse, minimum model, tests in CI, pitfalls, governance, a hospital example |

**Related read:** [Context layers: why Databricks open-sourced Unity Ontology](../rag/unity-ontology-context-layer.md), the Latent Space article note. Read it with note 7.

## Jump to

- [The ladder: vocabulary, taxonomy, thesaurus, ontology, knowledge graph](./what-is-an-ontology.md#3-the-ladder-from-word-list-to-ontology)
- [Closed world vs open world](./sets-and-logic-for-ontologies.md#5-closed-world-vs-open-world)
- [The domain and range trap](./rdf-rdfs-and-turtle.md#5-the-domain-and-range-trap)
- [OWL profiles: EL, QL, RL](./owl-and-reasoning.md#4-profiles-trade-expressiveness-for-speed)
- [SHACL catches what OWL lets through](./sparql-and-shacl.md#4-worked-example-shacl-catches-what-owl-lets-through)
- [The CMDB as an ontology](./enterprise-ontologies-and-semantic-layers.md#6-industry-and-system-ontologies-you-can-reuse)
- [Coding clinical text safely](./healthcare-ontologies.md#7-llms-and-clinical-codes)
- [Text-to-SPARQL: 16.7% vs 54.2%](./ontologies-with-llms.md#4-text-to-sparql-the-strongest-evidence-for-a-semantic-layer)
- [The FDE playbook](./designing-an-ontology-as-an-fde.md#2-the-fde-playbook)

## Check yourself

Answer from memory, then open the note.

1. Write the INC001 facts as triples, then say what a property graph would store differently.
2. Why is "every value is X" true for a thing with no values, and why does that matter for OWL?
3. Taxonomy, thesaurus, ontology, knowledge graph: what does each step add?
4. You declare `affects` with range ConfigurationItem. An LLM extracts `printerJam affects coffeeMachine`. What does RDFS do, and what should you use instead?
5. Name the four things a reasoner computes, and pick an OWL profile for SNOMED CT and for an ontology over SQL tables.
6. Write a SPARQL query for "tickets touching anything that depends on srv9", then a SHACL shape that rejects an incident with priority 7.
7. Semantic layer vs Palantir Ontology vs Unity Ontology: what does each give an agent?
8. Why is SNOMED CT an ontology and ICD a classification? What does `<< 73211009` return?
9. Why should an LLM never produce ontology IDs or medical codes from memory? Quote one number.
10. Design the read tools and action tools for an ITSM agent from its ontology, and say which actions need a human.
11. A client says "we need an enterprise ontology". What do you do in the first two weeks?

## Related

- [Taxonomy and hierarchical retrieval](../rag/taxonomy.md): the step below an ontology.
- [GraphRAG](../rag/graphrag.md): a knowledge graph without an ontology, and why graph quality decides the answer.
- [Context at database scale](../production/concepts-at-scale.md#3-context-at-database-scale): the semantic layer as agent context.
- [MCP](../tools-and-mcp/model-context-protocol/README.md) and [authorising agent actions](../safety/authorising-agent-actions.md): how ontology tools reach agents safely.

---

[Up one level](../README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
