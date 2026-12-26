# Project delivery in the agentic era

**Source:** Guest session on delivery, 2026-10-04 (about one hour; the speaker is a data and AI head with long consulting and delivery experience). A follow-up on client conversations was announced but is not covered here.

*Question this note answers: when an agent builds most of the code, what does a forward deployed engineer (FDE) plan, and how do you prove it is done?*

**You are here:** the first note in this folder; [the software singularity](./software-singularity.md) follows it. It follows [discovery](../discovery/notes.md) and [costing](../costing/notes.md), and it connects to [evals](../../ai-engineering/evals/evals.md) (the proof) and [human in the loop](../../ai-engineering/agents/04-keep-it-alive/01-making-agents-robust.md#human-in-the-loop-hitl).
**Read first:** [discovery and problem definition](../discovery/notes.md).

```mermaid
flowchart LR
    A[Access to systems and data] --> B[Build with a coding agent]
    B --> C[Evaluate on a frozen set]
    C --> D[Fix]
    D --> E[Human review]
    E --> F[Shadow run]
    F --> G[Sign-off and go live]
```

## 1. What changed: proof is the scarce thing

Every delivery method was built around whatever was scarce at the time.

| Era | What was scarce | Practice that grew |
| --- | --- | --- |
| 1970s | Change (late changes cost a lot) | Plan first |
| Agile, about 2001 | Feedback | Short cycles |
| DevOps | Shipping | CI/CD automation |
| Coding agents | **Proof** | Evidence, review, sign-off |

Old question: how much can the team build? New question: how much can the team build, review, test and prove? When an agent can produce ten implementation options overnight, the problem becomes which one is correct, who reviews it, what evidence is acceptable, and what happens if it fails. Building has become cheaper, not free.

**Technical debt** (the speaker's definition): code that is wrong, or poorly structured and designed, that builds up when generated code is deployed without human checking. Over time it creates architecture, design and pattern gaps.

**Interview line:** "Output is cheap and proof is expensive, so every row in my plan names the evidence that shows it is done."

## 2. The four blocks of a delivery sheet

Remember these four questions. They sit in one sheet, so you can read a project's health without opening other tools.

| Block | Question | Classic tool |
| --- | --- | --- |
| What | What exactly is delivered, and what proves it is done? | Work breakdown |
| Who | Who produces each piece, and who approves it? | RACI (responsible, accountable, consulted, informed) |
| When | When does the work happen, sized by how much human review is available? | Schedule |
| Proof | What can the client check? | Status report |

A RACI matters because a job given to everyone is done by no one.

## 3. The worked case: ClearFab airline refund agent

| Fact | Value |
| --- | --- |
| Volume | 60,000 refund requests a month |
| Human effort | 11 minutes each, about $2.93 each |
| Ask | An agent live in 8 weeks (40 working days) |
| Launch scope | Three request types (the transcript names a cancellation in the free window, a flight cancelled by the airline, and a refundable fare with a penalty) |
| Boundary | Six **red zone actions** the agent must never take on its own |
| Go-live bar | 285 of 300 labelled past requests handled correctly |

The client said "an agent". The FDE turns that into "an agent that behaves correctly inside defined boundaries, and we can prove it."

### Where the 40 days go

| Phase | Days |
| --- | --- |
| Access to systems and past requests | about 10 |
| Build | about 9 (a coding agent does much of it) |
| Evaluation, fixes, review, shadow run and sign-off | about 21 |

Only about a quarter of the time is building. A plan sized on development effort alone badly underestimates the real effort.

### First move: request access

Asked what to start with on Monday (build the agent, compare two models, request access to the booking system and past requests, or draft prompts and guardrails), the class and speaker chose **requesting access**. Reason: it depends on another team, so it can decide your delivery date. Model comparison needs an evaluation set first. Building and prompts are quick.

The classic triple constraint is scope, schedule and cost, with quality part of scope. For an AI application, accuracy is the quality that matters.

## 4. Three principles

| Principle | Meaning |
| --- | --- |
| Output is cheap, proof is expensive | Each plan row must name the evidence that proves it |
| An agent cannot be held accountable | A named human must stand behind the outcome. In the Air Canada case a court held the airline to what its chatbot said about a bereavement fare, with no human check. Details from the speaker's memory, check them before quoting |
| The last mile is the longest | Going from 70 to 80 percent is easy. Going to the production threshold takes weeks. "The agent works" and "the agent is in production" are different |

**A demo is not proof.** A demo shows two good cases. Production needs evidence across the cases that matter, plus governance, scale and safety.

## 5. The road test: is this a real row?

A plan line counts as a deliverable (a piece of work plus its evidence) only if all three are yes:

1. Can you hand it over?
2. Can the client check it in five minutes?
3. Does it say exactly when it is complete?

If not, it is an internal activity, not a deliverable.

### Activity to evidence

| Activity language | Evidence language |
| --- | --- |
| Integrate with the booking system | 1,000 real requests pulled through the booking API |
| Testing is complete | 300 labelled requests frozen, six red zone tests passed |
| Build the refund agent | Each of three request types correct on 95 of 100 cases |
| Go live | 285 of 300 correct on the held-out labelled set |

"Testing is completed" is vague. "288 of 300 test cases passed" tells the client how much was tested. When someone says the integration is done, ask for the evidence.

## 6. A second case: legacy modernisation

A North American client needed COBOL, mainframe and PeopleSoft code moved to microservices. The speaker's figures: 10 to 12 months the traditional way, and about 3 months with an agent pipeline (a one-week proof of concept had been done by the client with a coding agent). The pipeline used agents for requirement extraction from code (producing a business requirements document), design, coding and testing, plus an orchestrator agent that acted like a scrum master. A human validated each stage's output. The numbers are one engagement's, not a benchmark.

## Quick Q&A

| Question | Answer |
| --- | --- |
| What does an FDE deliver? | A business outcome, plus proof the agent is good enough |
| What became scarce with coding agents? | Proof: review, testing, sign-off |
| Four delivery blocks? | What, who, when, proof |
| First action on an 8-week project? | Request access to systems and data, since it is outside your control |
| What is a red zone action? | An action the agent must never take on its own |
| What does the road test ask? | Can you hand it over, can the client check it in five minutes, is completion clear |
| Why is a demo not enough? | It shows a few good cases, not evidence, governance or scale |
| Who is accountable for the agent? | A named human, never the agent |

## Notes

**Added by me:** the era table is in the speaker's words condensed. The interview line and Quick Q&A are mine. The 40-day split is the speaker's (10 access, 9 build, 21 proof) and the three request types are as best the garbled transcript gave.

**Not verified:** the Air Canada details, the legacy modernisation timings, and the speaker's biography (left out). The six red zone actions were promised but not listed in the transcript.

**Gap:** the hands-on delivery-sheet workbook and the breakout discussion are not in the transcript, so there is no worked solution. Client conversations come in a later session.

---

[Up one level](../README.md) · [Home](../../README.md)
