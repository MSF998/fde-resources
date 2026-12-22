# OWL and reasoning: rules a machine can apply

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Read first:** [RDF, RDFS and Turtle](./rdf-rdfs-and-turtle.md), [Sets and logic for ontologies](./sets-and-logic-for-ontologies.md)

*Question this note answers: what does OWL add on top of RDFS, what does a reasoner actually compute, which OWL profile fits which job, and how do I run one from Python?*

## Why it matters to me

SNOMED CT, the terminology at the centre of my chosen healthcare domain, is an OWL 2 EL ontology classified by a reasoner. If I do not understand OWL, I cannot explain why `<< 73211009 |Diabetes mellitus|` returns type 2 diabetes. In my ITSM work the same machinery would let an agent work out that a server outage makes an incident "major" without me hard-coding the rule in Python. And OWL's open-world behaviour is the reason I must not use it as a data validator, which is a common mistake in ontology-plus-LLM projects.

## 1. What OWL adds to RDFS

OWL 2 (W3C, Second Edition 11 Dec 2012) adds description-logic **axioms**. The main ones:

| Construct | Turtle | Meaning |
| --- | --- | --- |
| Equivalent class | `ex:Person owl:equivalentClass ex:Human` | Same members, so either name can be used |
| Disjoint classes | `ex:Incident owl:disjointWith ex:ChangeRequest` | No shared members. Classes are **not** disjoint unless you say so |
| Existential restriction | `[ a owl:Restriction ; owl:onProperty ex:affects ; owl:someValuesFrom ex:CriticalService ]` | Has at least one `affects` edge to a CriticalService |
| Universal restriction | `... owl:allValuesFrom ex:ConfigurationItem` | Every `affects` edge goes to a CI (true if there are none) |
| Cardinality | `owl:maxQualifiedCardinality 1` | At most one such value |
| Intersection, union, complement | `owl:intersectionOf ( A B )` | And, or, not |
| Transitive property | `ex:dependsOn a owl:TransitiveProperty` | A→B, B→C gives A→C |
| Inverse property | `ex:supports owl:inverseOf ex:dependsOn` | Each edge implies the reverse edge |
| Symmetric, functional | `owl:SymmetricProperty`, `owl:FunctionalProperty` | A→B gives B→A; at most one value |
| Same individual | `ex:James owl:sameAs ex:Jim` | Two names, one thing |

**Defined classes** are the powerful part. `MajorIncident ≡ Incident ⊓ ∃affects.CriticalService` is not a label someone attaches by hand. Any incident that meets the condition **is** a major incident, and the reasoner finds them.

## 2. What a reasoner computes

A **reasoner** reads the axioms and answers four standard questions:

| Task | Question | ITSM example |
| --- | --- | --- |
| Consistency | Can all these axioms be true at once? | Is INC001 both an Incident and a ChangeRequest, which are disjoint? |
| Class satisfiability | Can this class have any members? | A class defined as "Server and Application" when those are disjoint is empty, so it is a modelling bug |
| Classification | What is the full subclass tree, including inferred links? | Father ⊆ Parent was never written, but follows from the definitions |
| Realisation | What is each individual's most specific type? | INC001 is a MajorIncident |

Well-known reasoners: **HermiT** (full OWL 2 DL, ships with Protégé), **Pellet/Openllet**, **FaCT++**, **Konclude** (fast, parallel), and **ELK** and **Snorocket** for the EL profile at SNOMED scale. The descriptions of reasoner internals come from general knowledge; SNOMED's own guide names Snorocket, ELK and FaCT++ as classifiers for its OWL conversion.

## 3. Open world and no unique names, in practice

These two features make OWL a poor data validator:

- **Open world:** a missing fact is unknown. "Every incident has some priority" does not flag an incident with no stored priority. The reasoner assumes one exists.
- **No unique names:** if `hasOwner` is functional and a CI has two owners, `alice` and `a.smith`, OWL infers they are the **same** person. It does not raise an error unless you stated `alice owl:differentFrom a.smith`.

So `owl:FunctionalProperty`, `owl:maxCardinality` and `rdfs:range` look like constraints but behave as inference rules. Use SHACL to check data ([SPARQL and SHACL](./sparql-and-shacl.md)).

## 4. Profiles: trade expressiveness for speed

Full OWL 2 DL (based on the description logic SROIQ) is decidable but expensive in the worst case. OWL 2 Full is undecidable. The OWL 2 Profiles spec defines three cheaper subsets:

| Profile | Built for | Reasoning cost | Gives up | Typical use |
| --- | --- | --- | --- | --- |
| **EL** | "Very large numbers of properties and/or classes" | Polynomial time for classification and consistency | Universal restrictions, cardinality, disjunction, negation, inverse properties | SNOMED CT and other large biomedical ontologies (ELK, Snorocket) |
| **QL** | "Very large volumes of instance data" where query answering matters | Queries rewrite to SQL (LOGSPACE in data size) | Universal restrictions, cardinality, transitive and functional properties, `sameAs` | An ontology over an existing SQL database (virtual knowledge graph, e.g. Ontop) |
| **RL** | Scalable reasoning with rule engines | Polynomial time, runs as forward-chaining rules | Some class constructs on the left or right of axioms | Triple stores that materialise inferences (GraphDB rulesets, owlrl in Python) |

How to pick: huge class tree, few individuals → EL. Ontology on top of live SQL tables → QL. Lots of triples you want expanded with simple rules → RL. Need everything above → DL, and keep it small.

## 5. Worked example: run with a real reasoner

The ITSM ontology from [What an ontology is](./what-is-an-ontology.md#5-worked-example-a-small-itsm-ontology-on-paper), in OWL:

```turtle
@prefix :     <http://example.org/itsm#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

<http://example.org/itsm> a owl:Ontology .

:Ticket a owl:Class .
:Incident      a owl:Class ; rdfs:subClassOf :Ticket .
:ChangeRequest a owl:Class ; rdfs:subClassOf :Ticket ; owl:disjointWith :Incident .
:ConfigurationItem a owl:Class .
:Application a owl:Class ; rdfs:subClassOf :ConfigurationItem .
:Server      a owl:Class ; rdfs:subClassOf :ConfigurationItem .
:CriticalService a owl:Class ; rdfs:subClassOf :ConfigurationItem .

:affects   a owl:ObjectProperty .
:dependsOn a owl:ObjectProperty , owl:TransitiveProperty .
:supports  a owl:ObjectProperty ; owl:inverseOf :dependsOn .

# A major incident is any incident that affects a critical service
:MajorIncident a owl:Class ; owl:equivalentClass [
    owl:intersectionOf ( :Incident
        [ a owl:Restriction ; owl:onProperty :affects ; owl:someValuesFrom :CriticalService ] ) ] .
# An at-risk CI is any CI that supports a critical service
:AtRiskCI a owl:Class ; owl:equivalentClass [
    owl:intersectionOf ( :ConfigurationItem
        [ a owl:Restriction ; owl:onProperty :supports ; owl:someValuesFrom :CriticalService ] ) ] .

:payrollApp a :Application , :CriticalService ; :dependsOn :db01 .
:db01 a :ConfigurationItem ; :dependsOn :srv9 .
:srv9 a :Server .
:INC001 a :Incident ; :affects :payrollApp .
```

Python with owlready2 (`pip install owlready2 rdflib`, needs Java for HermiT). owlready2 reads RDF/XML, so convert first:

```python
import rdflib, owlready2 as o

rdflib.Graph().parse("itsm-owl.ttl").serialize("itsm.owl", format="xml")
onto = o.get_ontology("file:///full/path/itsm.owl").load()
with onto:
    o.sync_reasoner(infer_property_values=True)   # runs HermiT

print(onto.INC001.is_a)                 # [Incident, MajorIncident]
print(onto.srv9.is_a)                   # [Server, AtRiskCI]
print(onto.db01.is_a)                   # [ConfigurationItem, AtRiskCI]
print(onto.srv9.INDIRECT_supports)      # db01, payrollApp (plus a class expression)

onto.INC001.is_a.append(onto.ChangeRequest)   # now both Incident and ChangeRequest
with onto:
    o.sync_reasoner()                   # raises OwlReadyInconsistentOntologyError
```

What happened, step by step (output from my run, owlready2 0.51 with HermiT, 21 Dec 2026):

1. **Realisation:** INC001 affects payrollApp, which is a CriticalService, so INC001 meets the MajorIncident definition. Nobody tagged it.
2. **Transitivity and inverse:** payrollApp → db01 → srv9 through `dependsOn`, so srv9 `supports` payrollApp, and so does db01.
3. **Defined class:** srv9 and db01 support a critical service, so both are AtRiskCI. That is the answer to "what is at risk if srv9 fails?" read the other way round.
4. **Consistency:** adding ChangeRequest to INC001 contradicts the disjointness axiom, and HermiT refuses the whole ontology.

Two owlready2 quirks: plain `srv9.supports` returns only the non-redundant values, so use the `INDIRECT_` prefix for the full set, and that list can include a class expression, which you filter out.

## 6. Where reasoning fits in an AI system

- **Offline, at build time:** classify the TBox, materialise inferred types and edges, store the expanded graph. Retrieval and agents then read plain facts and need no reasoner at query time. This is the usual pattern.
- **As a consistency gate:** after an LLM extracts facts, add them to a copy of the ontology and run the reasoner. An inconsistency means the extraction contradicts a rule.
- **Query-time reasoning:** some stores (Stardog, GraphDB) reason when a query runs. Simpler to keep fresh, slower to answer.

Keep the expensive part away from the request path: a reasoner on a large DL ontology can take minutes.

**Interview line:** "OWL adds axioms such as disjointness, transitive and inverse properties, and classes defined by 'some' and 'only' restrictions. A reasoner checks consistency, classifies the hierarchy and assigns each individual its most specific types. I pick a profile by workload: EL for huge terminologies like SNOMED, QL for an ontology over SQL, RL for rule-based materialisation. Because OWL is open world with no unique names, I never use it as a validator; I materialise inferences offline and validate with SHACL."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is a defined class? | A class with an equivalence axiom, so the reasoner assigns members that meet the condition |
| Name the four reasoning tasks | Consistency, satisfiability, classification, realisation |
| Why does a functional property not catch duplicates? | No unique names: OWL infers the two values are the same individual |
| Which profile does SNOMED CT use? | OWL 2 EL, classified with ELK, Snorocket or FaCT++ |
| Which profile for an ontology over SQL tables? | OWL 2 QL, whose queries rewrite to SQL |
| Where should reasoning run in a RAG or agent system? | Usually offline, materialising inferences before retrieval |
| What does an inconsistent ontology mean? | Some axioms contradict each other, so no model satisfies them; fix it before using the ontology |

## Sources

- [OWL 2 Primer (Second Edition)](https://www.w3.org/TR/owl2-primer/), W3C, 11 Dec 2012: constructs, open world, no unique names, OWL 2 DL and Full.
- [OWL 2 Profiles (Second Edition)](https://www.w3.org/TR/owl2-profiles/), W3C, 11 Dec 2012: EL, QL, RL purposes and complexity.
- [owlready2 reasoning docs](https://owlready2.readthedocs.io/en/latest/reasoning.html): HermiT and Pellet, `sync_reasoner`, inconsistency errors.
- [SNOMED CT Data Analytics Guide 6.4](https://docs.snomed.org/snomed-ct-practical-guides/snomed-ct-data-analytics-guide/6-snomed-ct-analytic-techniques/6.4-description-logic-over-terminology): OWL conversion and named classifiers.
- Not checked against a source: the exact complexity class of OWL 2 DL and the reasoner descriptions in section 2 come from general knowledge.
- Example run locally with owlready2 0.51 and HermiT on 21 Dec 2026. The example is mine.

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
