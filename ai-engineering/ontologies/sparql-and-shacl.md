# SPARQL and SHACL: asking the graph and checking the data

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Read first:** [RDF, RDFS and Turtle](./rdf-rdfs-and-turtle.md), [Sets and logic for ontologies](./sets-and-logic-for-ontologies.md#5-closed-world-vs-open-world). [OWL and reasoning](./owl-and-reasoning.md) helps but is not required.

*Question this note answers: how do I query RDF with SPARQL, how do I reject bad data with SHACL, and why do I need both next to OWL?*

## Why it matters to me

SPARQL is the "SQL" an LLM writes when an agent asks an ontology-backed knowledge graph a question, and the data.world benchmark showed GPT-4 answering far more enterprise questions correctly through SPARQL over an ontology than through raw SQL. SHACL is the guardrail I would put between an LLM extraction step and a production graph, the same role Pydantic plays for my FastAPI payloads today. Competency questions written as SPARQL queries also become the test suite for any ontology I design for a client.

## 1. SPARQL in five minutes

SPARQL 1.1 (W3C Recommendation, 21 Mar 2013) matches **graph patterns**: triples with variables (`?x`) in them.

| SPARQL | SQL equivalent | What it does |
| --- | --- | --- |
| `SELECT ?a ?b WHERE { ... }` | `SELECT a, b FROM ... WHERE ...` | Returns rows of variable bindings |
| Several triple patterns in `{ }` | `JOIN`s on shared variables | All patterns must match |
| `OPTIONAL { ... }` | `LEFT JOIN` | Keep the row even if this part is missing |
| `FILTER (?p <= 2)` | `WHERE p <= 2` | Drop rows that fail the test |
| `CONSTRUCT { ... } WHERE { ... }` | `INSERT ... SELECT` into a new table | Builds new triples |
| `ASK { ... }` | `SELECT EXISTS(...)` | Returns true or false |

**Property paths** let you follow edges without knowing the number of hops:

| Path | Meaning |
| --- | --- |
| `ex:dependsOn+` | One or more `dependsOn` hops |
| `ex:dependsOn*` | Zero or more hops |
| `^ex:dependsOn` | The edge read backwards |
| `a/rdfs:subClassOf*` | `rdf:type`, then any number of subclass hops: "is a member of this class or any subclass" |
| `ex:p \| ex:q` | Either edge |

`a/rdfs:subClassOf*` is the most useful idiom for a beginner. It gives subclass reasoning at query time without running a reasoner, but it does not apply domain, range or OWL axioms.

## 2. Worked example: SPARQL over the ITSM graph

Data: the `itsm.ttl` file from the [RDF note](./rdf-rdfs-and-turtle.md#4-worked-example-run-rdfs-inference-in-python). No reasoner has run.

```sparql
PREFIX ex:   <http://example.org/itsm#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
# Which tickets touch something that sits on srv9, directly or not?
SELECT ?ticket ?label ?ci
WHERE {
  ?ticket a/rdfs:subClassOf* ex:Ticket ;
          ex:affects ?ci .
  ?ci ex:dependsOn+ ex:srv9 .
  OPTIONAL { ?ticket rdfs:label ?label }
}
```

Result: one row, `ex:INC001, "Payroll page times out", ex:payrollApp`. INC001 is only typed `Incident`, and the path `a/rdfs:subClassOf*` reaches `Ticket`. `printerJam` is absent because nothing states it is a Ticket: that type exists only after RDFS inference.

More forms, all run with rdflib on the same file:

```sparql
PREFIX ex: <http://example.org/itsm#>
ASK { ex:payrollApp ex:dependsOn+ ex:srv9 }            # true

PREFIX ex: <http://example.org/itsm#>
CONSTRUCT { ?ci ex:hasTicket ?t } WHERE { ?t ex:affects ?ci }
# payrollApp hasTicket INC001 ; coffeeMachine hasTicket printerJam

PREFIX ex: <http://example.org/itsm#>
SELECT ?t WHERE { ?t ex:priority ?p FILTER(?p <= 2) }   # INC001
```

Python:

```python
from rdflib import Graph
g = Graph().parse("itsm.ttl")
for row in g.query(QUERY):      # QUERY is any string above
    print(row)
```

For larger data, load the file into a SPARQL server such as Apache Jena Fuseki, GraphDB, Stardog or Amazon Neptune and send the same query over HTTP.

## 3. SHACL: closed-world checks for RDF

SHACL (Shapes Constraint Language, W3C Recommendation, 20 Jul 2017) validates a data graph against **shapes** and returns a **validation report**. It is to RDF what JSON Schema or Pydantic is to JSON. SHACL 1.2 Core was a Working Draft in December 2026.

| Term | Meaning |
| --- | --- |
| Shapes graph | The file of rules |
| Data graph | The data being checked |
| Node shape | Rules about a node, e.g. every Incident |
| Target | Which nodes a shape applies to: `sh:targetClass ex:Incident` |
| Property shape | Rules about the values on a path: `sh:path ex:priority` |
| Focus node | The node currently being checked |
| Constraints | `sh:minCount`, `sh:maxCount`, `sh:datatype`, `sh:class`, `sh:in`, `sh:pattern`, `sh:minInclusive`, `sh:closed` and more |
| Report | `sh:conforms true` only if there are no results; otherwise one result per violation |

Two details from the spec that matter: `sh:targetClass` also reaches instances of subclasses in the data graph, and `sh:closed true` reports any property the shape does not mention.

## 4. Worked example: SHACL catches what OWL lets through

Shapes (`shapes.ttl`):

```turtle
@prefix sh:  <http://www.w3.org/ns/shacl#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix ex:  <http://example.org/itsm#> .

ex:IncidentShape a sh:NodeShape ;
    sh:targetClass ex:Incident ;
    sh:property [ sh:path ex:priority ;
                  sh:minCount 1 ; sh:maxCount 1 ;
                  sh:datatype xsd:integer ;
                  sh:minInclusive 1 ; sh:maxInclusive 4 ] ;
    sh:property [ sh:path ex:affects ;
                  sh:minCount 1 ;
                  sh:class ex:ConfigurationItem ] .
```

A bad record, as an LLM extractor might produce it (`bad.ttl`):

```turtle
@prefix ex: <http://example.org/itsm#> .
ex:INC002 a ex:Incident ; ex:priority 7 ; ex:affects ex:mysteryBox .
```

Python (`pip install pyshacl`):

```python
from rdflib import Graph
from pyshacl import validate

data = Graph().parse("itsm.ttl"); data.parse("bad.ttl")
shapes = Graph().parse("shapes.ttl")
for inference in ["none", "rdfs"]:
    conforms, report_graph, report_text = validate(data, shacl_graph=shapes, inference=inference)
    print(inference, conforms)
```

Results from my run (pySHACL 0.40.2, 21 Dec 2026):

| Inference before validation | Conforms | Violations reported |
| --- | --- | --- |
| `none` | False | INC002 `affects`: "Value does not have class ex:ConfigurationItem". INC002 `priority`: "Value is not <= 4" |
| `rdfs` | False | Only the priority violation |

INC001 passed in both runs: it affects payrollApp, an Application, and SHACL follows `rdfs:subClassOf` in the data to see that an Application is a CI.

The second row is the lesson. With RDFS inference switched on, the range of `affects` **turned `mysteryBox` into a ConfigurationItem**, so the class check passed. Inference changes what counts as valid. Decide on purpose whether your validation runs on asserted data only (strict: catches LLM-invented entities) or on inferred data (lenient: accepts what the rules imply).

## 5. OWL, SPARQL and SHACL side by side

| | OWL / RDFS | SPARQL | SHACL |
| --- | --- | --- | --- |
| Job | Infer new facts, find contradictions | Ask questions, build new graphs | Check data meets rules |
| World | Open | Pattern matching on what is stored | Closed |
| Missing value | Unknown, no error | No match | A violation |
| Output | More triples, or "inconsistent" | Rows, a graph or true/false | A validation report |
| Python | owlready2, owlrl | rdflib | pySHACL |

The pipeline for an AI system:

```mermaid
flowchart LR
    X[LLM extracts triples] --> V[SHACL on asserted data]
    V -- violations --> R[Repair or reject]
    V -- conforms --> I[Materialise RDFS or OWL inferences]
    I --> S[Store]
    S --> Q[SPARQL: competency questions as tests]
    S --> A[Agent tools query with SPARQL]
```

**Competency questions as tests.** Write each question the ontology must answer as a SPARQL query with an expected answer, and run them in CI like unit tests. This is the test-driven idea behind eXtreme Design (see [designing an ontology](./designing-an-ontology-as-an-fde.md)).

**Interview line:** "SPARQL is pattern matching over triples, with property paths for multi-hop questions. SHACL is closed-world validation: shapes say what a node must have and produce a report. OWL infers, SHACL checks, SPARQL asks. In an LLM pipeline I validate extracted triples with SHACL before they reach the graph, decide deliberately whether validation sees inferred facts, and keep the competency questions as SPARQL tests."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What does `a/rdfs:subClassOf*` do? | Matches members of a class or any of its subclasses at query time |
| SPARQL `OPTIONAL` is like what in SQL? | `LEFT JOIN` |
| What does `CONSTRUCT` return? | A new RDF graph built from a template |
| Why does OWL not catch a missing priority but SHACL does? | OWL is open world; SHACL is closed world |
| What does `sh:closed true` do? | Reports any property not listed in the shape |
| How can inference hide a violation? | A range rule types an unknown value, so a class check passes |
| How do you test an ontology? | Competency questions as SPARQL queries with expected answers, plus SHACL shapes |

## Sources

- [SPARQL 1.1 Query Language](https://www.w3.org/TR/sparql11-query/), W3C Recommendation, 21 Mar 2013: query forms and property paths.
- [SHACL](https://www.w3.org/TR/shacl/), W3C Recommendation, 20 Jul 2017: shapes, targets, reports, `sh:closed`, entailment.
- [SHACL 1.2 Core](https://www.w3.org/TR/shacl-core) Working Draft, 4 Dec 2026.
- [pySHACL](https://github.com/RDFLib/pySHACL) and [rdflib](https://rdflib.readthedocs.io/).
- Examples run locally with rdflib 7.6.0 and pySHACL 0.40.2 on 21 Dec 2026. The examples and the pipeline are mine.

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
