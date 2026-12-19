# Turning a business workflow into a graph

Given a messy process, how to get nodes, edges and a state. Stage 4 of 7.

**You are here:** stage 4 of 7. Before: [Routing and loops](./routing-and-loops.md). Next: [Agents with LangGraph](./agents-with-langgraph.md).

```mermaid
flowchart LR
    A["1. The case"] --> B["2. Classify the fields"]
    B --> C["3. Map steps to the graph"]
    C --> D["4. Plan for change"]
```

## 1. The case: claim intake

The sponsor says: reimbursement claims take too long. Forms arrive incomplete and officers chase customers. They want an assistant that collects the details correctly.

The first version needs **no model**. It is a scripted collector.

## 2. Classify the fields

Sort every field before you draw anything.

| Kind | Meaning | Claim example |
| --- | --- | --- |
| **Static** | Always present, one value | Claimant name, policy number |
| **Dynamic** | The count is known only at run time | Bill items, documents |
| **Conditional** | Exists only if an earlier answer says so | Police report number, after an accident |
| **Derived** | Calculated from other fields | Total claim, payable amount |
| **Extensible** | Added by the client later | Employer code |

## 3. Map steps to the graph

| Business step | Graph piece |
| --- | --- |
| Open the claim | A node |
| Wrong policy number, ask again | A branch that loops back, with a counter |
| Three failures, send to an officer | A third branch from the same router |
| Was it an accident? | A conditional edge |
| Collect bill items | One node that builds a list |
| Compute the estimate | A node that fills derived fields |

```mermaid
flowchart TD
    S([START]) --> O["open claim"]
    O --> P["collect policy"]
    P --> V["validate policy"]
    V -->|valid| H["collect hospitalization"]
    V -->|retry| P
    V -->|escalate| X["send to officer"]
    H --> A{"accident?"}
    A -->|yes| M["collect accident details"]
    A -->|no| B["collect bill items"]
    M --> B
    B --> E["compute estimate"]
    E --> Z["show summary"]
    X --> Z
    Z --> F([END])
```

A node that shows a summary must not assume every field exists, because skipped branches leave fields empty.

## 4. Plan for change

The scenario: two weeks after go-live the team asks for two new fields. Keep extra fields in a list (a registry) in the state, then:

1. **Impact analysis:** what assumes the old set of fields?
2. **Database:** add columns or a table, and decide what old records get.
3. **Code and screens:** update them, and add the node that **collects** the new field.
4. **Release in steps:** sandbox, dev, stakeholder review, staging, production.

Talk to the people whose work changes (the claim officers), not only the sponsor.

**Interview line:** "I sort fields into static, dynamic, conditional, derived and extensible. Each step becomes a node, each rule a conditional edge and each retry a loop with a limit."

## Quick Q&A

| Question | Answer |
| --- | --- |
| How do you turn a process into a graph? | Classify the fields, then map steps, rules and retries |
| Unknown number of bill items? | Keep a list in the state |
| Does the bot need a model? | Not until it has to understand free text |

## Check yourself

1. Classify five fields from a process you know.
2. What must happen besides adding a field to the state?

## Notes

- **Source:** cohort session 1 (2026-09-29) and the recap on 2026-10-01.
- **Updated 2026-12-19:** saving progress by hand after each node was removed; stage 6 covers the built-in way. The instructor's rough time split for the FDE role was cut as opinion.
- **Added by me:** the diagram, which redraws the flow described in class.

**Next: [Stage 5: Agents with LangGraph](./agents-with-langgraph.md)** Add a model, tools and knowledge.

---

[LangGraph](./README.md) · [Home](../../../README.md)
