# Graphs and triples: the data shape under every ontology

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Needed for:** [What an ontology is](./what-is-an-ontology.md), [RDF, RDFS and Turtle](./rdf-rdfs-and-turtle.md), [GraphRAG](../rag/graphrag.md)
**Read first:** nothing new. SQL tables and Python dicts are enough. [Code graphs and ASTs, section 5](../tools-and-mcp/code-graphs-and-asts.md#5-graph-databases) gives a short preview.

*Question this note answers: what is a graph, what is a triple, and what are the two ways (RDF and property graphs) that databases store them?*

## Why it matters to me

A ServiceNow CMDB is already a graph: an incident affects an application, the application depends on a database, the database runs on a server. When I write SQL against `cmdb_rel_ci` I am walking that graph one join at a time. Every ontology note after this one assumes I can see data as nodes and edges and read a triple without thinking. GraphRAG, Neo4j MCP servers and Databricks' or Palantir's ontologies all sit on this shape.

## 1. A graph, from zero

A **graph** is a set of **nodes** (things) and **edges** (connections between two things).

```mermaid
flowchart LR
    INC[INC001: incident] -- affects --> APP[Payroll app]
    APP -- dependsOn --> DB[db01: database]
    DB -- dependsOn --> SRV[srv9: server]
```

| Word | Meaning | In the picture |
| --- | --- | --- |
| Node | A thing you can point at | `INC001`, `Payroll app` |
| Edge | A connection between two nodes | the arrow from INC001 to Payroll app |
| Directed edge | The edge has a start and an end. "A depends on B" is not "B depends on A" | all arrows here |
| Edge label (type) | What kind of connection it is | `affects`, `dependsOn` |
| Path | A chain of edges you can follow | INC001 → Payroll app → db01 → srv9 |
| Hop | One edge along a path | INC001 to srv9 is 3 hops |
| Neighbour | A node one hop away | db01 is a neighbour of Payroll app |
| Traversal | Walking the graph by following edges | "start at srv9, follow dependsOn backwards" |

**Why not just tables?** The same data in SQL is a table of relationships:

| source | relation | target |
| --- | --- | --- |
| INC001 | affects | payrollApp |
| payrollApp | dependsOn | db01 |
| db01 | dependsOn | srv9 |

"Which tickets touch anything that sits on srv9?" needs one self-join **per hop**, and you do not know the number of hops in advance (a recursive CTE in SQL). A graph database stores each node with direct pointers to its neighbours, so following edges 5 or 10 hops deep stays cheap.

## 2. The triple: one edge written as a sentence

A **triple** is one edge written as three parts: **subject, predicate, object**. It reads like a tiny English sentence.

```
INC001      affects    payrollApp
payrollApp  dependsOn  db01
db01        dependsOn  srv9
INC001      priority   2
```

- The **subject** is the node the statement is about.
- The **predicate** is the edge label (the relationship or attribute).
- The **object** is either another node (`db01`) or a plain value such as a number or string (`2`). A plain value is called a **literal**.

A whole graph is just a set of triples. The table above has exactly three columns because a triple has exactly three parts. That is the main mental model for the rest of this branch: **a graph is a bag of 3-column rows**.

## 3. Two ways databases store graphs

| | RDF (triple stores) | Labelled property graph (LPG) |
| --- | --- | --- |
| Unit of storage | The triple | Nodes and relationships, each with key-value properties |
| Names | Global web-style IDs (IRIs) such as `http://example.org/itsm#db01` | Local IDs inside one database |
| Attribute of a node | Another triple: `INC001 priority 2` | A property on the node: `{priority: 2}` |
| Attribute of an edge ("since 2024") | Needs extra machinery (RDF 1.2 triple terms, still a draft in Dec 2026) | Built in: `-[:DEPENDS_ON {since: 2024}]->` |
| Meaning (schema, inference) | Standard languages on top: RDFS, OWL, SHACL | Usually none beyond labels and constraints |
| Query language | SPARQL (W3C) | Cypher (Neo4j), ISO GQL (2024) |
| Typical products | Apache Jena Fuseki, GraphDB, Stardog, Amazon Neptune | Neo4j, Amazon Neptune, Spanner Graph |

The same fact in both, from the standards research for this branch (the Cypher line is illustrative):

```cypher
// Property graph (Cypher)
CREATE (:Application {name:'Payroll'})-[:DEPENDS_ON {since: 2024}]->(:Database {name:'db01'})
```

```turtle
# RDF (Turtle)
ex:payrollApp ex:dependsOn ex:db01 .
```

**How to choose.** Pick a property graph when one application owns the graph and you mostly traverse and run graph algorithms. Pick RDF when you need shared global IDs, reuse of public vocabularies (SNOMED CT, schema.org, FIBO), formal inference or standard validation. Amazon Neptune hosts both models, but you generally pick one per graph. Most GraphRAG tooling targets Neo4j, yet an RDF/OWL ontology can still guide the extraction (see [ontologies with LLMs](./ontologies-with-llms.md)).

## 4. Worked example: count hops in plain Python

```python
edges = [("INC001", "affects", "payrollApp"),
         ("payrollApp", "dependsOn", "db01"),
         ("db01", "dependsOn", "srv9")]

def reachable(start, rel):
    """Every node reachable from start by following rel edges, any number of hops."""
    seen, frontier = set(), [start]
    while frontier:
        node = frontier.pop()
        for s, p, o in edges:
            if s == node and p == rel and o not in seen:
                seen.add(o); frontier.append(o)
    return seen

print(reachable("payrollApp", "dependsOn"))   # {'db01', 'srv9'} (a set, so order may vary)
```

That loop is what a graph query language does for you with one symbol: SPARQL writes it `ex:dependsOn+`, Cypher writes it `-[:DEPENDS_ON*]->`. Knowing that the database runs this loop explains why unbounded paths can be slow on a large graph: always cap the depth in production.

**Interview line:** "A graph is nodes and typed, directed edges. Written as data it is a set of subject, predicate, object triples. RDF stores triples with global IDs and a standard semantics on top. Property graphs store properties on nodes and edges and are easier for app-centric traversal. I pick by whether I need shared vocabularies and inference, or fast traversal inside one app."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is a triple? | Subject, predicate, object: one edge of a graph written as a sentence |
| What is a literal? | A plain value (string, number, date) used as an object. It cannot be a subject |
| Why are graphs better than SQL for "N hops away"? | SQL needs a join per hop and recursion when N is unknown. A graph store follows stored pointers |
| RDF vs property graph in one line? | RDF: triples with global IDs and formal meaning. Property graph: nodes and edges with properties, app-centric |
| Where do edge properties live in each? | Native in a property graph. In RDF via reification or RDF 1.2 triple terms |
| Which query language goes with which? | SPARQL with RDF. Cypher or GQL with property graphs |

## Sources

- [Neo4j: graph database concepts](https://neo4j.com/docs/getting-started/graph-database/) (nodes, labels, relationships, properties).
- [ISO/IEC 39075:2024 GQL](https://www.iso.org/standard/76120.html) (published April 2024).
- [RDF 1.2 Concepts](https://www.w3.org/TR/rdf12-concepts/) (Candidate Recommendation Draft, Nov 2026; triple terms) and [RDF 1.1 Semantics](https://www.w3.org/TR/rdf11-semantics/).
- [Amazon Neptune user guide](https://docs.aws.amazon.com/neptune/latest/userguide/intro.html) (SPARQL, openCypher and Gremlin).
- Added by me: the ITSM example, the Python traversal (run locally) and the comparison table.

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
