# Verticals and horizontals: why an FDE needs both

**Source:** Cohort session (2026-10-13), the opening discussion. Instructor Vinay Kumar.

*Question this note answers: how much domain knowledge does a forward deployed engineer really need, and what goes wrong without it?*

```mermaid
flowchart LR
    H["Horizontal<br/>technology that cuts across domains<br/>ML, NLP, GenAI"] --> FDE["Forward deployed engineer"]
    V["Vertical<br/>one business domain<br/>banking, healthcare"] --> FDE
    FDE --> Out["Can turn a business problem<br/>into a working solution"]
```

## 1. The two words

How a large services company is organised (the instructor's picture from his years at one):

| Term | Meaning | Example |
| --- | --- | --- |
| **Vertical** | A business unit for one domain, with its own head and its own cost and revenue to report | Banking and finance, healthcare, retail |
| **Horizontal** | A skill practice that serves every vertical | Java, data science, GenAI |
| **Central unit** | A group near the top that tests new technology before the verticals use it | An innovation or CTO office |

Why some domains sit together in one vertical: it is a business choice about cost and headcount, not a technical rule. Banking, finance and insurance are grouped because they all handle money.

## 2. Why one is not enough

- **Horizontal only:** you can build, but you ask a clinician or banker many basic questions, and each call with an expert costs the company money.
- **Vertical only:** the instructor's description of people who stayed in a domain and stopped learning technology: they grow into managers and lose the engineering edge.
- **Both:** you can talk to the stakeholder, shape the problem, and build the solution. The instructor's advice is to pick a domain you like and stay in it, so the knowledge compounds. He gave his own as healthcare.

**Interview line:** "Technology gives leverage, but the domain tells you where to apply it. I ask sharper questions because I learned the vocabulary first, so I need fewer expert hours."

## 3. A failure story: the black box

The instructor's first team in healthcare built a deep learning model that coded medical records at over 90 percent accuracy. Three months in, a stakeholder asked: for one code, show me the path from the record to the answer. The team could not, because the model was a black box. The project was dropped.

Lessons he took:

1. **Bring the stakeholder in from day one**, not at the end.
2. **In regulated work, explainability is a requirement**, not a nice extra. They went back to a simpler classifier with a language layer on top, so each result could be traced.
3. **Domain experts as annotators are hard to manage.** They know too much and add detail the model does not need, so he kept a small group full time on the annotation task only.
4. **A three-person team did everything:** requirements, annotation tools, training, deployment, feedback. That is the shape of the FDE job.

## 4. Be sceptical of AI

The instructor's reminder: not every problem needs AI. Some are solved with a regular expression. A good FDE says so, and saves the client money.

## Quick Q&A

| Question | Answer |
| --- | --- |
| Horizontal or vertical: which is ML? | Horizontal. It applies in any domain |
| Why can't an FDE skip domain knowledge? | You cannot shape the problem or judge the output, and each expert call costs money |
| What went wrong with the 90 percent model? | Nobody could explain a single decision, so the stakeholder rejected it |

## Notes

- **Added by me:** the diagrams, the interview line, the Quick Q&A, and the grouping of the failure lessons.
- **Left out:** the instructor's career history and salary details, his community talks, and the long Wipro and Infosys organisation anecdotes beyond the three definitions.
- **Not verified:** the claim that organisations group verticals by headcount in a fixed way. It is the instructor's account of his own employer.

---

[Domain context](./README.md) · [Home](../../README.md)
