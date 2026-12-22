# RDF, RDFS and Turtle: writing an ontology down

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Read first:** [What an ontology is](./what-is-an-ontology.md), [Graphs and triples](./graphs-and-triples.md)

*Question this note answers: how is an ontology actually written as data (RDF, IRIs, Turtle, JSON-LD), and what does RDFS add, including the domain and range trap?*

## Why it matters to me

Every standard ontology I would reuse for a client is published as RDF: SNOMED CT ships an OWL conversion, FIBO is OWL files, schema.org is used as JSON-LD on 45 million web domains, and Databricks' open-source Unity Ontology imports Turtle, RDF/XML and JSON-LD. If I can read Turtle and run rdflib, I can open any of them, query them and load them into a RAG or agent pipeline. The domain and range trap is the bug I would otherwise ship in my first ontology.

## 1. RDF: everything is a triple with global names

RDF (Resource Description Framework, W3C) stores data as **subject, predicate, object** triples. RDF 1.1 (2014) is the current W3C Recommendation. RDF 1.2 (adds triple terms, statements about statements) was a Candidate Recommendation Draft in November 2026 and not yet a Recommendation.

Three kinds of term:

| Term | What it is | Example | Can be |
| --- | --- | --- | --- |
| IRI | A global name, written like a web address | `http://example.org/itsm#payrollApp` | subject, predicate, object |
| Literal | A value with a datatype or language tag | `2` (xsd:integer), `"Payroll page times out"@en` | object only |
| Blank node | An unnamed node, local to one file | `_:b1` | subject, object |

Why IRIs? Two systems that both say `http://snomed.info/id/73211009` mean exactly the same concept. Two systems that both say `id = 42` mean nothing in common. Global names are what make merging data from many sources possible.

**Prefixes** shorten IRIs: declare `ex:` as `http://example.org/itsm#` and write `ex:payrollApp`.

## 2. Turtle, the readable syntax

```turtle
@prefix ex:   <http://example.org/itsm#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

ex:INC001 a ex:Incident ;                       # "a" is short for rdf:type
    rdfs:label "Payroll page times out"@en ;   # ";" = same subject, new predicate
    ex:priority 2 ;                            # integer literal
    ex:affects ex:payrollApp .                 # "." ends the subject
```

Rules worth memorising:

- `a` means `rdf:type` (membership in a class).
- `;` repeats the subject, `,` repeats subject and predicate (`ex:x a ex:A, ex:B .`).
- Every statement block ends with `.`.

Other syntaxes for the same triples: N-Triples (one full triple per line, good for streaming), RDF/XML (old, still used by some tools such as owlready2), and **JSON-LD** (JSON with an `@context` that maps keys to IRIs, which is how schema.org appears in web pages).

## 3. RDFS: the first layer of meaning

RDF Schema adds a small vocabulary for classes and properties:

| Term | Meaning |
| --- | --- |
| `rdfs:Class` | This is a class |
| `rdfs:subClassOf` | Every member of A is a member of B |
| `rdfs:subPropertyOf` | Every A link is also a B link |
| `rdfs:domain` | Anything that **uses** this property as subject is in this class |
| `rdfs:range` | Anything that is the **value** of this property is in this class |
| `rdfs:label`, `rdfs:comment` | Human-readable name and description |

The RDF 1.1 Semantics spec gives these as **entailment rules** (rules that add triples):

- rdfs9: `A subClassOf B` and `x a A` ⟹ `x a B`
- rdfs11: `A subClassOf B` and `B subClassOf C` ⟹ `A subClassOf C`
- rdfs2: `p domain D` and `x p y` ⟹ `x a D`
- rdfs3: `p range R` and `x p y` ⟹ `y a R`
- rdfs7: `p subPropertyOf q` and `x p y` ⟹ `x q y`

## 4. Worked example: run RDFS inference in Python

File `itsm.ttl`:

```turtle
@prefix ex:   <http://example.org/itsm#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

# ---- TBox: the vocabulary ----
ex:Ticket            a rdfs:Class .
ex:Incident          rdfs:subClassOf ex:Ticket .
ex:ConfigurationItem a rdfs:Class .
ex:Application       rdfs:subClassOf ex:ConfigurationItem .
ex:Server            rdfs:subClassOf ex:ConfigurationItem .
ex:affects   rdfs:domain ex:Ticket ;
             rdfs:range  ex:ConfigurationItem .
ex:dependsOn rdfs:domain ex:ConfigurationItem ;
             rdfs:range  ex:ConfigurationItem .

# ---- ABox: the facts ----
ex:INC001 a ex:Incident ;
    rdfs:label "Payroll page times out"@en ;
    ex:priority 2 ;
    ex:affects ex:payrollApp .
ex:payrollApp a ex:Application ;
    ex:dependsOn ex:db01 .
ex:db01 ex:dependsOn ex:srv9 .
ex:srv9 a ex:Server .
ex:printerJam ex:affects ex:coffeeMachine .
```

Code (`pip install rdflib owlrl`):

```python
from rdflib import Graph, RDF
import owlrl

g = Graph().parse("itsm.ttl")
before = set(g)
owlrl.DeductiveClosure(owlrl.RDFS_Semantics).expand(g)   # apply the RDFS rules
for s, p, o in sorted(set(g) - before):
    if p == RDF.type and "itsm" in str(o):
        print(g.qname(s), "a", g.qname(o))
```

Output when I ran it (rdflib 7.6, owlrl via pySHACL, 21 Dec 2026), with the generic `rdfs:Resource` lines removed:

```
ex:INC001 a ex:Ticket                    # subclass rule
ex:coffeeMachine a ex:ConfigurationItem  # range rule: surprise
ex:db01 a ex:ConfigurationItem           # domain of dependsOn
ex:payrollApp a ex:ConfigurationItem     # subclass and domain
ex:printerJam a ex:Ticket                # domain rule: surprise
ex:srv9 a ex:ConfigurationItem           # subclass and range
```

## 5. The domain and range trap

Look at the last fact in the data: `ex:printerJam ex:affects ex:coffeeMachine`. Neither was declared a Ticket or a CI. A developer who wrote `rdfs:domain ex:Ticket` expected "only tickets may use `affects`", like a foreign key. RDFS does the opposite: it **concludes** that printerJam is a Ticket and the coffee machine is a CI.

| You wanted | What RDFS actually does | What to use instead |
| --- | --- | --- |
| "Only tickets may have `affects`" | Makes anything with `affects` a ticket | A SHACL shape (see [SPARQL and SHACL](./sparql-and-shacl.md)) |
| "Priority must be present" | Nothing: a missing value is unknown | SHACL `sh:minCount 1` |
| "Priority must be 1 to 4" | Nothing | SHACL `sh:minInclusive 1 ; sh:maxInclusive 4` |

This matters for LLM pipelines. If an LLM extracts a wrong triple, RDFS will happily **type** the garbage instead of rejecting it, and your graph quietly grows wrong classes.

## 6. Mental model for SQL people

| SQL | RDF |
| --- | --- |
| A row in a 3-column table `(s, p, o)` | A triple |
| Primary key, local to a table | IRI, global |
| Table name | `rdf:type` (a class) |
| Column | Predicate |
| A view that adds rows | An entailment rule |
| `CHECK`, `NOT NULL`, foreign key | Not in RDFS. Use SHACL |

**Interview line:** "RDF stores everything as subject, predicate, object triples with global IRIs, so data from different systems merges cleanly. I write it in Turtle and load it with rdflib. RDFS adds subclass, subproperty, domain and range, but domain and range are inference rules, not constraints: they add types to bad data instead of rejecting it, so I validate with SHACL."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What are the three kinds of RDF term? | IRIs, literals, blank nodes |
| Can a literal be a subject? | No, only an object |
| What does `a` mean in Turtle? | `rdf:type`: class membership |
| What does `rdfs:range` do? | Infers the type of every value of that property |
| How do you reject a triple whose subject is the wrong type? | SHACL, not RDFS |
| Why global IRIs? | So the same concept has the same name in every system and data merges without key mapping |
| Is RDF 1.2 a Recommendation? | Not as of December 2026: Concepts was a Candidate Recommendation Draft, Turtle 1.2 a Working Draft |

## Sources

- [RDF 1.1 Semantics](https://www.w3.org/TR/rdf11-semantics/), W3C Recommendation, 25 Feb 2014 (entailment rules rdfs2, 3, 7, 9, 11).
- [RDF 1.2 Concepts](https://www.w3.org/TR/rdf12-concepts/) (Candidate Recommendation Draft, 16 Nov 2026) and [RDF 1.2 Turtle](https://www.w3.org/TR/rdf12-turtle/) (Working Draft, 18 Dec 2026).
- [RDF 1.1 Primer](https://www.w3.org/TR/rdf11-primer/) and [JSON-LD 1.1](https://www.w3.org/TR/json-ld11/), W3C.
- [schema.org](https://schema.org/) (45 million domains figure, 2024).
- Example run locally with rdflib 7.6.0 and owlrl on 21 Dec 2026. The example and tables are mine.

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
