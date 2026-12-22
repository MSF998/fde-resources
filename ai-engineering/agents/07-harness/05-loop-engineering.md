# Loop engineering: nine principles for agents that ship work on their own

**Source:** [Principles of Loop Engineering](https://jonathannen.com/principles-of-loop-engineering/), Jonathan Nen (jonathannen.com), about 2026-12-14 (the page prints no date; the image file name suggests it). Found via The Daily Diff (tdd.cat), 2026-12-15.

**Read first:** [Ralph loop](../03-loops/01-agent-loops.md#ralph-loop), [Harness engineering: the six areas](./01-what-a-harness-is.md#3-the-six-areas)

An [agent loop](../03-loops/01-agent-loops.md) is one agent working until a task is done. Loop engineering is one level up: designing several loops in which AI works on its own, checks the results and corrects itself, again and again, against a clear measurable goal. The author runs such loops at their company, Pyn, merging around 100 PRs a day. The aim is not perfection but **meta-stability**: the product and the world keep changing, so the system must tolerate some regression as long as it can measure it and test, control or revert changes.

## The nine principles

| # | Principle | In one line |
| --- | --- | --- |
| 1 | Backpressure | Cap open PRs per loop and pause at the cap |
| 2 | Avoid cycles | One owner per output, so loops do not undo each other |
| 3 | Close the loop | Shipped work needs real feedback (usage, bugs) |
| 4 | Give loops a purpose | One measurable purpose per loop, no "mega loops" |
| 5 | The codebase is the harness | Keep agent instructions, tools and processes in the repo |
| 6 | A loop has to be able to subtract | Something must remove code and stale work |
| 7 | Slow feedback makes a loop unstable | Shorten every feedback path |
| 8 | The loop cannot rewrite its own instructions | Only a supervisor edits a loop's instructions |
| 9 | Stop triggers and a kill switch | Automatic pauses plus a manual stop |

### 1. Backpressure

Stop producing work when the queue is full. Each loop has a cap **L** on open PRs. Throughput is modelled as:

**T = C / (1 - A)**, where C is how many PRs humans can review per period and A is the automerge ratio.

| Automerge ratio | PRs per day with 10 human reviews |
| --- | --- |
| 0% | 10 |
| 50% | 20 |
| 80% | 50 |
| 90% | 100 |
| 95% | 200 |

The author merged 100 PRs in one day (23 automerged, 77 reviewed by hand). The way to 200 is a higher automerge rate, not more reviewing. The author's own goal is 10 detailed reviews a day. The 200 figure is from the formula, not observed. A plain hard cap was enough, and gradual backpressure was not needed.

### 2. Avoid cycles

If two loops own the same output they undo each other, oscillate and waste tokens. Loops should form a **directed acyclic graph**. With coding agents, ownership is hard to guarantee, so **merge conflicts** serve as a proxy: a loop pauses when conflicts pass a threshold.

### 3. Close the loop

A shipped feature needs feedback. Start with trusted measures such as usage and bugs. Tying loops to revenue is "a long bow". At Pyn an agent reads PostHog session recordings, spots problems like stale data or a missing error message, and fixes them with a review bot's help.

### 4. Give loops a purpose

One measurable purpose per loop. A "mega loop" that builds features and writes docs over-focuses on the current feature. Docs get their own scheduled loop whose purpose is the whole support site. Performance may deserve its own loop too.

### 5. The codebase is the harness

Agent instructions (markdown), databases and MCP servers live in the same monorepo as the product. A bug fix is a one-time gain. A better instruction improves every later change, so improvements compound. Humans still set the big direction, and the author spends about half of each day on that.

### 6. A loop has to be able to subtract

If no loop can delete code, the system is incomplete. Candidates: refactoring passes, deprecations, clearing stale backlog items. The author lets agents duplicate code for a while and refactors later. Harness parts are also deleted when a new model makes them unnecessary.

### 7. Slow feedback makes a loop unstable

Late feedback lets regressions compound. Ways to shorten it:

- Lint rules run from a `PostToolUse` hook after every file write.
- Faster CI: builds went from **ten minutes to ninety seconds**. Builds had passed 13 hours in total in January at 100 PRs a day. About a third of the saving came from skipping checks already recorded in a git trailer.
- A **cold read**: an agent that has not seen the PR description writes one from the diff alone, and a judge grades how well it matches. Grades of C or worse fell from **33% (September) to 15% to 8% (November)**. Median changed lines also fell from 106 to 37, and adjusted for that the author puts the rates at 28%, 13% and 10%.

### 8. The loop cannot rewrite its own instructions

A supervisor loop may rewrite a subordinate loop's instructions, never its own. Reviewers are separate from authors, and reviews use a **different model**. When a mistake recurs, the author changes the prompt, skill or lint rule.

### 9. Stop triggers and a kill switch

Loops pause at the PR cap or the merge-conflict threshold. An evaluator routes **architecture, security and interface changes to a human**, and PRs graded below an A cannot automerge. The kill switch is a manual stop, like Toyota's andon cord. Cheap deploys and easy rollback make the whole thing safer.

```mermaid
flowchart LR
    B[Build loop] --> PR[Open PR]
    PR --> CAP{Open PRs below cap and conflicts low?}
    CAP -- no --> P[Pause]
    CAP -- yes --> E[Evaluator, different model]
    E -- grade A, no arch or security change --> M[Automerge]
    E -- otherwise --> H[Human review]
    M --> F[Usage, bugs, session recordings]
    H --> F
    F --> B
    S[Supervisor loop] -. edits instructions .-> B
```

## Limits

- Automerge is a goal, not a rule. Some changes need a human.
- Only part of the codebase improves itself. Docs, patching and customer-reported bugs run without human input. Humans set direction.
- The figures are one author's experience, mostly at one company.
- New models change which harness parts are useful, so the harness needs regular pruning.

## What this means for an FDE

1. **Size human review first.** Ask the client how many PRs (or tickets, or changes) their people can really review per day. That number times 1 / (1 - automerge rate) is the ceiling, not the agent's speed.
2. **Cap and pause.** Give every autonomous loop a hard limit on open work and a conflict threshold that pauses it.
3. **One owner per output, one purpose per loop.** Draw the loops as a graph and check it has no cycles.
4. **Keep the harness in the client's repo,** so instructions, tools and rules are versioned and reviewed like code.
5. **Shorten feedback:** hooks after each write, fast CI, and a cold-read check that the change does what it claims.
6. **Escalate by category:** architecture, security and interface changes always go to a human, and give the client a visible kill switch.

**Interview line:** "When agents ship work on their own, the bottleneck is human review, so throughput is review capacity divided by one minus the automerge rate. I cap open work per loop, give each loop one purpose and one owner, review with a different model, route security and architecture changes to a human, and keep a kill switch."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is loop engineering? | Designing self-correcting loops of autonomous AI work against a measurable goal |
| How do you raise throughput? | Raise the automerge rate. T = C / (1 - A) |
| How do you stop two loops fighting? | One owner per output, loops as a DAG, pause on merge conflicts |
| Who may edit a loop's instructions? | A supervisor loop, never the loop itself |
| What is a cold read? | An agent writes the PR description from the diff alone and a judge grades the match |
| What must always reach a human? | Architecture, security and interface changes, and anything graded below A |

## Sources and changes

- **From the article:** everything above unless marked. Read on 2026-12-19.
- **Added by me:** the principle table, the automerge table layout (numbers from the article), the diagram, the "What this means for an FDE" section, the interview line and the Q&A.
- **Related:** Kunwar's [orchestrator pattern](10-orchestrator-pattern.md) shares several of these rules: one owner per PR, lessons promoted into rules, and a human for risky merges.

---

[Harness engineering](./README.md) · [Home](../../../README.md)
