# Sets and logic for ontologies: classes, "some", "all" and the open world

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Needed for:** [What an ontology is](./what-is-an-ontology.md), [OWL and reasoning](./owl-and-reasoning.md), [SPARQL and SHACL](./sparql-and-shacl.md)
**Read first:** [Graphs and triples](./graphs-and-triples.md)

*Question this note answers: what do "class", "subclass", "some", "all", "inference" and "open world" mean, in the plain set terms that OWL and SHACL are built on?*

## Why it matters to me

Every OWL surprise I will hit comes from four ideas in this note. A missing value is not "false". Two names may be the same thing. A domain rule adds a fact instead of rejecting one. "All values are X" is true when there are no values. Text-to-SQL and RAG never forced me to think about these. An ontology-backed agent will, and an FDE interviewer who knows ontologies will test exactly these traps.

## 1. A class is a set

A **class** is a set of things. An **individual** (instance) is one thing in it.

- `Incident` is the set of all incidents. `INC001` is a member.
- **Membership:** `INC001 ∈ Incident`, written in RDF as `INC001 rdf:type Incident` (or `INC001 a Incident`).
- **Subclass = subset:** `Incident ⊆ Ticket` means every incident is also a ticket. In RDF: `Incident rdfs:subClassOf Ticket`.
- **Disjoint classes** share no members. Incident and ChangeRequest are disjoint: nothing is both.
- **Intersection** (`A ⊓ B`, "and"): things in both. **Union** (`A ⊔ B`, "or"): things in either.

```mermaid
flowchart TD
    T[Ticket] --> I[Incident]
    T --> C[ChangeRequest]
    I -.- X[INC001]
```

## 2. Properties are relations between sets

A **property** links an individual to another individual or to a value. `affects` links tickets to configuration items. Two things about any property:

- **Domain:** the set its subjects come from (`affects` has domain Ticket).
- **Range:** the set its objects come from (`affects` has range ConfigurationItem).

Useful property characteristics, each in one line:

| Characteristic | Meaning | Example |
| --- | --- | --- |
| Transitive | If A→B and B→C then A→C | `dependsOn`: app depends on db, db depends on server, so app depends on server |
| Symmetric | If A→B then B→A | `peerOf` |
| Inverse | One property is the reverse of another | `supports` is the inverse of `dependsOn` |
| Functional | At most one value per subject | `hasAssignmentGroup` if each ticket has one group |

## 3. "Some" and "all": the two quantifiers

OWL defines classes by the edges their members have. Two words do most of the work:

- **Some** (existential, `∃`): "has **at least one** edge of this kind to a member of class X". `MajorIncident = Incident and (affects some CriticalService)`: an incident with at least one affected critical service.
- **All / only** (universal, `∀`): "**every** edge of this kind goes to a member of X". `affects only ConfigurationItem`: whatever it affects is a CI.

The trap with "only": a thing with **no** such edges satisfies it. "Every value is X" is true when there are zero values. The OWL 2 Primer warns that a "HappyPerson = all children are happy" definition would class every childless person as happy, which is why it is usually paired with "some".

## 4. Inference: new facts from rules

**Inference** (entailment) means deriving facts that follow from what is stated, without anyone writing them down.

| Stated | Rule | Inferred |
| --- | --- | --- |
| `INC001 a Incident`, `Incident ⊆ Ticket` | Members of a subset are members of the superset | `INC001 a Ticket` |
| `payrollApp dependsOn db01`, `db01 dependsOn srv9`, `dependsOn` is transitive | Transitivity | `payrollApp dependsOn srv9` |
| `printerJam affects coffeeMachine`, range of `affects` is ConfigurationItem | Range rule | `coffeeMachine a ConfigurationItem` |

The last row is the big beginner surprise. A domain or range statement is **a rule that adds types**, not a check that rejects data. To reject data you need validation (SHACL), covered in [SPARQL and SHACL](./sparql-and-shacl.md).

A **reasoner** is the program that applies these rules. It also finds **contradictions**: if INC001 is stated to be both an Incident and a ChangeRequest, and those are disjoint, the whole ontology is **inconsistent**.

## 5. Closed world vs open world

This is the single most important difference between a database and an ontology.

| | Closed world (SQL, Python, SHACL) | Open world (RDFS, OWL) |
| --- | --- | --- |
| A fact is missing | It is false. "No row" means "no" | It is unknown. It may be true, nobody said |
| "Does INC001 have an assignment group?" with no value stored | No, and a NOT NULL constraint fails | Unknown, and nothing fails |
| Use it for | Checking data is complete before you use it | Combining partial knowledge from many sources |

**No unique names.** OWL also does not assume two different names mean two different things. If a functional property `hasOwner` has two values, `alice` and `a.smith`, OWL does **not** raise an error. It concludes they are the same person (`owl:sameAs`), unless you said they are different. A database would reject the second row.

Why build it this way? The web, and an enterprise, are full of partial data from many systems. Open-world logic lets you merge them without every source being complete. Then you add a closed-world check (SHACL) at the point where you need completeness, for example before an agent acts.

## 6. Worked example: one question, two worlds

Data: `INC002 a Incident`. No `priority` is stored.

- **SQL view:** `SELECT * FROM incident WHERE priority IS NULL` returns INC002. A `NOT NULL` rule would have blocked the insert.
- **OWL view:** add the axiom "every incident has some priority". The reasoner is happy: INC002 **has** a priority, we just do not know which. No error.
- **SHACL view:** a shape "Incident needs `priority` minCount 1" reports INC002 as a violation.

So the design rule for an agent pipeline is: **infer with OWL or RDFS, then validate with SHACL, then let the agent act**.

**Interview line:** "Ontologies run on set logic. Classes are sets, subclass is subset, properties relate sets, and OWL defines classes with 'some' and 'only'. The two traps are the open world, where a missing fact is unknown rather than false, and no unique names, where two IDs can be inferred to be the same thing. So I use OWL to infer and SHACL to check completeness before anything acts on the data."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is a class in set terms? | A set. Subclass is subset, an individual is a member |
| What does "some" mean in OWL? | At least one edge of that property to a member of the class |
| Why is "only" a trap? | It is true when there are no values at all |
| Does a range statement reject a wrong value? | No. It infers that the value belongs to the range class |
| Open world in one line? | A missing fact is unknown, not false |
| What does "no unique name assumption" cause? | Two names with a functional property clash get merged as the same individual |
| What makes an ontology inconsistent? | A contradiction, such as one individual in two disjoint classes |

## Sources

- [OWL 2 Web Ontology Language Primer (Second Edition)](https://www.w3.org/TR/owl2-primer/), W3C, 11 Dec 2012: open world, no unique names, someValuesFrom, allValuesFrom and the childless-person trap.
- [RDF 1.1 Semantics](https://www.w3.org/TR/rdf11-semantics/), W3C, 2014: RDFS entailment rules for subClassOf, domain and range.
- [SHACL](https://www.w3.org/TR/shacl/), W3C Recommendation, 20 Jul 2017: closed-world validation.
- Added by me: the ITSM examples and the three-world comparison.

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
