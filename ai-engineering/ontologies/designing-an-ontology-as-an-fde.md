# Designing an ontology as an FDE: from client workshop to tested model

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Read first:** every earlier note in [this branch](./README.md#the-flow), especially [What an ontology is](./what-is-an-ontology.md), [SPARQL and SHACL](./sparql-and-shacl.md) and [Ontologies as agent context](./ontologies-as-agent-context.md). [Project delivery](../../consulting/delivery/notes.md) helps for section 6.

*Question this note answers: how do I scope, design, test and hand over an ontology for a client's AI use case, without it turning into a year-long modelling project?*

## Why it matters to me

As an FDE I will be the person in the room when a client says "we need an ontology" or, more often, when their agent fails because nobody agreed what "active customer" or "critical service" means. I need a repeatable method that starts from their questions, reuses standards (SNOMED CT and FHIR in healthcare, CSDM in ServiceNow), produces something testable within weeks, and has an owner after I leave. This is also the design-thinking story for interviews: competency questions are the acceptance criteria, and the ontology is done when its tests pass.

## 1. What the established methods agree on

| Method | Core idea |
| --- | --- |
| Grüninger and Fox (TOVE, 1995) | Start from **motivating scenarios**, write **competency questions** (CQs) informally, then formally, then add axioms. CQs define the scope |
| Noy and McGuinness, Ontology Development 101 (Stanford) | Seven steps: scope, consider reuse, list terms, classes and hierarchy, properties, facets (cardinality, value types), instances. "There is no one correct way", and it is iterative |
| eXtreme Design (Presutti et al., 2012) | Test-driven and collaborative. Requirements as CQs, built by reusing **ontology design patterns**, each iteration tested against its CQs |
| OOPS! (Poveda-Villalón et al., 2014) | A catalogue of 41 common pitfalls (15 critical, 14 important, 12 minor) and a scanner that finds many of them |

The shared loop: **questions first, reuse before inventing, model the minimum, test against the questions, iterate.** METHONTOLOGY and NeOn are other well-known methods I have not checked against their primary sources.

## 2. The FDE playbook

The steps below are my synthesis of the methods above for client work. No primary source defines a consultant's ontology workshop.

| Week | Step | Output |
| --- | --- | --- |
| 1 | **Use-case workshop.** 3 to 5 motivating scenarios tied to the AI use case: "the agent flags a discharge summary with no follow-up booked" | Scenario list with an owner and a value for each |
| 1 | **Competency questions.** Subject-matter experts phrase 20 to 50 questions the system must answer or act on. Prioritise (must, should, could) and tag each with the system that holds the data | CQ backlog |
| 1-2 | **Term harvest.** Nouns and verbs from documents, forms, ticket fields, database schemas. An LLM can draft this list; experts prune it | Term list with synonyms |
| 2 | **Reuse scan.** Check standards before inventing: SNOMED CT, FHIR, LOINC (health), FIBO (finance), schema.org (web), CSDM (IT), and what the client already owns (a dbt project, a CMDB, a Palantir or Databricks ontology) | Decision per term: reuse, map or create |
| 2-3 | **Minimum viable ontology.** Only the classes, relations, rules and action types needed for the must-have CQs | OWL or a typed schema, plus SHACL shapes |
| 3 | **CQs as tests.** Each CQ becomes a SPARQL or Cypher query with an expected answer on sample data | Test suite in CI |
| 3 | **Lint.** Run OOPS! or equivalent checks and a reasoner consistency check | Clean report |
| 4+ | **Iterate with experts**, review what strict-mode extraction dropped, add the "should" CQs | New version, changelog |
| Handover | **Governance.** Named owner per domain, change process, versioning, a reconciliation job for drift | Runbook |

"Minimum viable ontology" is practitioner shorthand, not a defined term. Ontology 101's rule supports it: model only the distinctions your application needs.

## 3. Modelling rules that prevent most mistakes

From Ontology Development 101 and the OOPS! catalogue:

| Rule | Bad | Good |
| --- | --- | --- |
| Singular class names | `Incidents` | `Incident` |
| Do not confuse class and instance | `PayrollApp` as a class | `payrollApp` as an instance of `Application` |
| Synonyms are labels, not classes | `Prawn` and `Shrimp` as two classes | One class, `altLabel "Prawn"` |
| Things that change are property values, not classes | `OpenIncident` as a class | `Incident` with `state = open` |
| No cycles in the hierarchy | A ⊆ B ⊆ A (OOPS! P06, critical) | A tree or a DAG |
| Give properties a domain and range | `affects` with none (P11, important) | Domain Ticket, range ConfigurationItem, plus a SHACL shape |
| State disjointness where it holds | Incident and ChangeRequest overlap by accident (P10) | `owl:disjointWith` |
| One to about a dozen subclasses per class | A class with a single subclass, or 40 | Regroup |
| Annotate everything | No labels or definitions (P08) | `rdfs:label`, `skos:definition` on every class |
| Stable, owned namespace | Reusing someone else's namespace (P40, namespace hijacking) | `https://ontology.client.example/` you control |

## 4. Worked example: a discharge follow-up agent for a hospital

**Scenario.** A hospital wants an agent that reviews discharge summaries and flags diabetic patients discharged without a follow-up appointment or HbA1c test ordered.

**Competency questions (must-have):**

1. Which patients discharged in the last 7 days have any type of diabetes?
2. For each, is there a follow-up appointment within 30 days?
3. For each, is an HbA1c test ordered or resulted in the last 90 days?
4. Which discharges are missing (2) or (3), and which department owns them?
5. (Action) Create a follow-up task for the owning department, after a nurse confirms.

**Reuse decisions:**

| Term | Decision | Why |
| --- | --- | --- |
| Diabetes, all types | Reuse SNOMED CT: `<< 73211009 \|Diabetes mellitus\|` | One ECL expression covers every subtype; no hand-made code list |
| HbA1c test | Reuse LOINC codes for HbA1c (pick the codes from the lab's own catalogue) | The lab system already sends LOINC |
| Patient, Encounter, Condition, Appointment, ServiceRequest, Observation | Reuse FHIR resources (ABDM profiles if the hospital is on ABDM) | The hospital's records already use FHIR |
| Department, follow-up task | Create: `Department`, `FollowUpTask` | Local to this hospital |
| "Discharged without follow-up" | Create a rule, not a stored class | It changes over time; compute it |

**Minimum model (TBox sketch):**

| Class | Key relations |
| --- | --- |
| Patient | `hasEncounter` → Encounter, `hasCondition` → Condition |
| Encounter (discharge) | `dischargedOn` (date), `ownedBy` → Department |
| Condition | `code` → SNOMED concept |
| Appointment | `forPatient` → Patient, `start` (date) |
| Observation / ServiceRequest | `code` → LOINC concept, `date` |
| FollowUpTask (action output) | `forEncounter`, `assignedTo` → Department, `reason` |

Action type: `create_follow_up_task(encounter_id, department_id, reason)`, nurse confirmation required, server checks that the encounter is a discharge within 7 days and the department exists.

**CQ 4 as a test** (illustrative SPARQL over the mapped graph, with a stand-in `snomed:isA*` for the SNOMED hierarchy):

```sparql
PREFIX ex:     <https://ontology.hospital.example/>
PREFIX snomed: <http://snomed.info/id/>
PREFIX xsd:    <http://www.w3.org/2001/XMLSchema#>
SELECT ?enc ?dept WHERE {
  ?p ex:hasEncounter ?enc ; ex:hasCondition/ex:code ?c .
  ?c ex:isA* snomed:73211009 .                       # any diabetes
  ?enc ex:dischargedOn ?d ; ex:ownedBy ?dept .
  FILTER (?d >= "2026-12-14"^^xsd:date)
  FILTER NOT EXISTS {
    ?appt ex:forPatient ?p ; ex:start ?s .
    FILTER (?s <= ?d + "P30D"^^xsd:duration)          # store-dependent date maths
  }
}
```

Expected result on the sample data: exactly the two seeded test discharges with no appointment. The test fails if a third appears (over-flagging) or one is missing.

**SHACL shape** for incoming data: every discharge Encounter must have exactly one `dischargedOn` and one `ownedBy`; every Condition must have a `code` whose IRI starts with `http://snomed.info/id/`.

**What it deliberately leaves out:** medication, insurance, bed management and every other department's workflow. They are not in any must-have CQ.

## 5. Choosing the technology for the client

| Situation | Recommendation |
| --- | --- |
| Client already runs Palantir Foundry | Model in the Foundry Ontology; actions as action types |
| Client is on Databricks | Unity Ontology pages and metric views; import or export OWL where needed |
| Client is on Microsoft Fabric | Fabric IQ ontology bound to OneLake (preview: check status) |
| Mostly metrics and dashboards | A semantic layer (dbt, Cube, Snowflake semantic views) may be enough |
| Cross-organisation data, standards reuse, inference needed | RDF/OWL with SHACL in a triple store, or Amazon Neptune |
| One app, graph traversal, GraphRAG | A property graph (Neo4j or Neptune) with the ontology as the extraction schema and constraints |
| Small pilot | Turtle files in git, rdflib, pySHACL in CI. No platform until the CQs prove value |

Do not sell a platform before the CQs prove the value.

## 6. Governance: the part that decides success

Thoughtworks' warning applies: "Construction is a one-time event, but reconciliation is continuous." Before handover:

- **Owner per domain.** A named person accepts changes to clinical terms, another to departments.
- **Version and changelog.** Semantic versioning on the ontology file; breaking changes announced to every agent and dashboard that reads it.
- **Change by pull request,** with the CQ tests and SHACL checks in CI.
- **Drift jobs:** a weekly report of values that fail the shapes, terms the LLM extraction dropped, and new SNOMED or local codes that are unmapped.
- **Measure it:** track the CQ pass rate and the agent's task-level evals, so the ontology is judged by outcomes, not by size.

**Interview line:** "I scope an ontology with the client's competency questions, not with an enterprise-wide model. I run a use-case workshop, collect 20 to 50 questions, reuse standards such as SNOMED CT and FHIR or the client's existing CMDB, build the smallest model that answers the must-haves, and turn each question into a SPARQL or Cypher test with SHACL shapes in CI. Then I hand over an owner, a change process and drift checks, because maintenance, not modelling, is what kills ontology projects."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is a competency question? | A question the ontology must be able to answer; it scopes the model and becomes a test |
| Who introduced competency questions? | Grüninger and Fox (TOVE) |
| Ontology Development 101's seven steps? | Scope, reuse, terms, classes, properties, facets, instances |
| What is eXtreme Design? | Test-driven, pattern-based ontology design with CQs as requirements |
| What is OOPS!? | A catalogue and scanner of 41 common ontology pitfalls |
| Should "open incident" be a class? | No: state changes, so it is a property value |
| When is a semantic layer enough? | When the questions are about computing metrics, not relations, rules or actions |
| What kills ontology projects? | No owner and no continuous reconciliation, not the initial modelling |

## Sources

- Natalya Noy and Deborah McGuinness, [Ontology Development 101](https://protege.stanford.edu/publications/ontology_development/ontology101-noy-mcguinness.html), Stanford: the seven steps, competency questions and modelling pitfalls.
- Grüninger and Fox, TOVE methodology, [University of Toronto Enterprise Integration Lab](https://eil.mie.utoronto.ca/theory/enterprise-modelling/entmethod).
- Presutti, Blomqvist, Daga and Gangemi, [Pattern-based ontology design](https://oro.open.ac.uk/39265) (eXtreme Design), 2012.
- [OOPS! pitfall catalogue](http://oops.linkeddata.es/catalogue.jsp), Poveda-Villalón et al.
- [Thoughtworks: Why ontologies matter, fail, and why to build them anyway](https://www.thoughtworks.com/insights/blog/data-strategy/why-ontologies-matter-fail-build-anyway), 17 Jun 2026.
- SNOMED CT [ECL quick reference](https://docs.snomed.org/snomed-ct-specifications/snomed-ct-expression-constraint-language/appendices/appendix-d-ecl-quick-reference) for `<< 73211009`.
- Added by me: the playbook (a synthesis, not a sourced method), the modelling table, the hospital example and the technology table. The SPARQL in section 4 is illustrative and was not run.

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
