# LangGraph: turning a business workflow into a graph

**Source:** Cohort session on LangGraph with business schemas (2026-09-29), recap in the 2026-10-01 session

**You are here:** stage 4 of 5 in the [LangGraph flow](./README.md#the-flow). Before this: [graph, state and routing](./notes.md). Next: [agents with LangGraph](./agents-with-langgraph.md).

**Read first:** [Graph, state and routing](./notes.md). See the [learning path](../../learning-tree.md#the-learning-path).

*Question this note answers: given a messy business process, how do I turn it into nodes, edges and a state?*

```mermaid
flowchart LR
    A["1. The case: claim intake"] --> B["2. Classify the fields"]
    B --> C["3. Map steps to nodes and edges"]
    C --> D["4. Keep it safe and extensible"]
```

The point of this session was that **there is nothing new in the graph**. The instructor spent the first half on a dummy graph (collect a name, an email and a phone number) so that the business part was only new data on a known shape.

## 1. The case: claim intake

**The business problem (the sponsor's words):** reimbursement claims take too long. Intake is manual, forms come back incomplete, and claim officers keep chasing customers for missing details. They want an assistant that collects the claim details correctly.

The sessions deliberately used **no LLM** here. The graph is a scripted data collector, and it already shows most of what LangGraph does.

## 2. Classify the fields

Before drawing anything, sort every field in the schema. This is the instructor's framing step.

| Field kind | Meaning | Claim example |
| --- | --- | --- |
| **Static** | Always present, one value | Claimant name, policy number |
| **Dynamic** | Count or shape is only known at run time | The number of bill items (three or five), the number of documents |
| **Conditional** | Exists only if an earlier answer says so | The FIR or MLC number, asked only if the patient came in after an accident |
| **Derived** | Calculated from other fields | Total claim, payable amount, estimate |
| **Extensible** | Fields the client will add later | TPA reference, employer code |

The **state** is the schema you start from and end at. Most of it is known before the run starts. Some parts, like the inner details of a dynamic list, fill in as the run goes.

## 3. Map steps to nodes and edges

Take each step the business describes and map it to a graph piece.

| Business step | Graph piece |
| --- | --- |
| Greet the claimant and open the claim | A node that sets name, relationship and mobile |
| Collect the policy number | A node |
| "If the policy is wrong, ask again" | A **conditional edge that loops back** (a retry), with an attempt counter |
| "After three failed tries, hand to a claim officer" | A third branch from the same router: `escalate` |
| "Was it an accident?" | A **conditional edge**: yes goes to the accident-details node, no skips it |
| Collect each bill item | One node that builds a list of items (the count is dynamic) |
| Compute the estimate | A node that fills derived fields |
| Show a summary | A last node, then END |

```mermaid
flowchart TD
    S([START]) --> O["open claim"]
    O --> P["collect policy"]
    P --> V["validate policy"]
    V -->|valid| H["collect hospitalization"]
    V -->|retry| P
    V -->|escalate| X["escalate to officer"]
    H --> A{"accident?"}
    A -->|yes| M["collect FIR and accident details"]
    A -->|no| B["collect bill items"]
    M --> B
    B --> E["compute estimate"]
    E --> Z["print summary"]
    X --> Z
    Z --> F([END])
```

The diagram is my redrawing of the flow the instructor described, in the order he gave it. The sessions' picture had the same nodes.

**A rule you can reuse.** A **retry loop** is a conditional edge that points back, and a **three-way** choice (valid, retry, escalate) is one router that returns three labels.

**Reading and writing.** Every node does the same small job: read fields from the state, do its work, return the fields it filled. The nodes never talk to each other. One node can return **several fields** at once, so one node can ask for two alternate emails and write both.

### Optional fields

A node that prints the summary must not assume every field exists. The instructor's summary node checks whether the phone number was set, and prints "phone number not provided" if not. Skipped branches leave their fields empty.

### Nothing in LangGraph is LLM-specific here

The functions could ask a user, call a database, download from S3 or call an LLM. LangGraph only cares about the order, and that is the flexibility the instructor kept returning to: "you write the function, I will call it."

## 4. Keep it safe and extensible

### Do not lose the user's progress

The question: if the graph fails halfway, do we ask the user for everything again? The instructor's answer:

- **Persist the state after each node.** In the demo this meant writing the current state to a database or a JSON file in S3 before the node returns.
- **Key it by a user or session ID.** When the user returns tomorrow, load their saved state and resume.
- **Validate and handle errors inside the node.** Retry, `try`/`except` and null checks are your code, not LangGraph's.

> **Added by me:** LangGraph has a built-in way to save the state after every step, called a **checkpointer**, with a thread ID that plays the role of the session ID. The sessions did the saving by hand to show the idea. The general pattern of checkpoint and resume is in [Make it robust](../../agents/applied-ai-03-building-agents.md#part-2-make-it-robust-stage-3).

### Plan for change requests

The scenario: two weeks after go-live the claims team asks for a TPA reference and an employer code. The demo's answer was an **extra field registry**: a list of extra fields kept in the state, so a new field is a new entry and not a new schema.

The instructor's order of work for a live change, in his words:

1. Do an **impact analysis**: does anything hard-code four fields that will now be eleven? (He suggested an LLM can scan the code for that.)
2. Change the **database** (new columns or a joined table). Decide what old records get, because null fields may break production.
3. Change the **code and any UI** that shows these fields.
4. Test in a sandbox, then dev, then show the internal stakeholder, then staging, then release.

You still need **a node that collects** the new field. The registry only extends the schema, it does not collect the data.

## 5. The FDE angle

The instructor tied this to forward deployed work with a simple loop: **frame** the problem, **deploy** it, **engage** the client, then go round again, because each deployment brings a new requirement.

| Principle he gave | In practice |
| --- | --- |
| Talk to the **adopters** as well as the sponsor | The people whose workflow changes (claims officers) will tell you what breaks |
| Build it the way you will maintain it | Do not hand over code you could not support yourself |
| **Useful, usable, used** | A product has to pass all three. A model was useful long before chat made it usable |
| Time split (his rough guess) | About 30% building, about 40% with the customer. He said there is no global definition of the role yet |

These are the instructor's opinions, not a standard.

**Interview line:** "I sort the fields into static, dynamic, conditional, derived and extensible. Each business step becomes a node, each rule a conditional edge, each retry a loop back, and I save the state after every node so a user can resume."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| How do you turn a business process into a graph? | Sort the fields, then map each step to a node, each rule to a conditional edge and each retry to a loop |
| What kinds of fields does a business schema have? | Static, dynamic, conditional, derived and extensible |
| How do you handle a field whose count is unknown (bill items)? | Keep a list in the state and let one node build it. The inner shape is decided at run time |
| How do you make a graph survive a crash? | Save the state after each node, keyed by session ID, and resume from it. A LangGraph checkpointer does this for you |
| How do you add a field after go-live? | Impact analysis, then database, code and UI changes. Use an extra-field registry so the schema does not change, and add a node to collect it |
| Does a LangGraph claim bot need an LLM? | No. The scripted collector uses no model. You add one in a node when you need language understanding |
| One router, how many branches? | As many as it can return: retry, valid and escalate are three from one router |

## Notes

- **Restructured** from a long live-coding walkthrough into a business-first order. The code is in the course notebook and is not copied here.
- **Left out:** the step-by-step copy-paste of inputs for the demo run, the OpenAI-key logistics, the instructor's biography and the class-timing talk.
- **Added by me:** the field-kind table's examples, the step-to-graph table, the claim flow diagram, the checkpointer pointer (flagged above), the three-line "order of work" restating his answer, and the interview line.
- **Gap:** the instructor said the `Command` and "edgeless execution" ideas handle dynamic routing but did not demo them. See [graph, state and routing](./notes.md#beyond-one-path-named-not-taught).

---

[LangGraph](./README.md) · [Home](../../../README.md)
