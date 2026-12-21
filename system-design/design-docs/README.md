# Design documents

The documents to write before building a project, in order. Each one narrows the scope and adds detail to the one before. Each guide explains the purpose, the sections, common mistakes and gives a blank template.

**Start here: [What is a BRD](./what-is-a-brd.md)**, then follow the Next link on each page.

## The sequence

```mermaid
flowchart LR
    BRD --> PRD --> UF[User flows] --> WF[Wireframes] --> UI[UI/UX design]
    UI --> SD[System design] --> HLD --> NFR --> LLD --> BR[Build roadmap]
```

- **Product language:** BRD to UI/UX design. What to build and why.
- **Engineering language:** system design onwards. How to build it.

## The documents

| # | Guide | Question it answers | What goes in it |
| --- | --- | --- | --- |
| 1 | [BRD](./what-is-a-brd.md) (business requirements) | Why are we building this? | Problem, objectives, users, scope, success criteria, risks |
| 2 | [PRD](./what-is-a-prd.md) (product requirements) | What exactly are we building, and how do we know it works? | Features, user stories, acceptance criteria, MoSCoW priorities |
| 3 | [User flow](./what-is-a-user-flow.md) | What does the user see and decide, screen to screen? | Navigation map and one flow per feature |
| 4 | [Wireframe](./what-is-a-wireframe.md) | What does each screen contain, and where? | Screen inventory, low-fidelity layouts, screen states |
| 5 | [UI/UX design](./what-is-ui-ux-design.md) (optional) | What does it look and feel like? | Design tokens, components, high-fidelity screens, interactions |
| 6 | [System design](./what-is-system-design.md) | What runs where, what talks to what, and why? | Architecture diagram, decisions, component responsibilities |
| 7 | [HLD](./what-is-hld.md) (high-level design) | How does each component work, for every flow? | Route contract, component internals, sequence diagrams |
| 8 | [NFR](./what-is-an-nfr.md) (non-functional requirements) | How well, and under what limits? | Performance, security, accessibility, guardrails, exact error shapes |
| 9 | [LLD](./what-is-an-lld.md) (low-level design) | What exactly do the data and contracts look like? | Table schemas, request and response models, formulas |

The build roadmap comes after the LLD and has no guide here yet.

## Where does a decision belong?

| If the decision is about... | Put it in |
| --- | --- |
| Why it matters to the business | BRD |
| What the user can do and how to verify it | PRD |
| What the user sees or decides, and in what order | User flow |
| Which element is where, and what it says | Wireframe |
| Colour, type, spacing, motion | UI/UX design |
| Which components exist and what each is responsible for | System design |
| The steps inside a component, or which route does what | HLD |
| An exact threshold or rule that can be tested | NFR |
| Exact field names, types and schemas | LLD |

## How to use these

- Write them in order. A later document should trace back to an earlier one.
- If a later stage exposes a gap, go back and amend the earlier document.
- NFRs come after the HLD and before the LLD, so the data models are written against settled rules.
- UI/UX design can be skipped on a small solo project, with a light visual pass after it works end to end.

---

[Up one level](../README.md) · [Home](../../README.md)
