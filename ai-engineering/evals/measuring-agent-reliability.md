# Measuring agent reliability: how often "done" really means done

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Learn these first:** [Statistics for evals](./statistics-for-evals.md), [Testing beyond unit tests](../production/testing-beyond-unit-tests.md). The full order is in the [prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note).

**Source:** [LLM Agents Are Measurably Unreliable: 68% of the Time, It Works Every Time](https://dumbideas.xyz/posts/llm-agents-are-measurably-unreliable/), omegastick (dumbideas.xyz), 15 December 2026. Found via The Daily Diff (tdd.cat), 2026-12-15.

**Read first:** [Regression harness](./evals.md#regression-harness), [Agents: evaluate the path as well as the answer](./rag-and-agent-evals.md#agents-evaluate-the-path-as-well-as-the-answer), [Critic and refiner](../agents/06-several-agents/01-multi-agent-systems.md#critic-and-refiner-mixture-of-agents-deadlock).

Agents can look strong on benchmarks and still fail unpredictably on ordinary work. The author measured it on their own work: almost 1,000 coding tasks over ten weeks, each traced from spec to post-deployment follow-up. When an agent declared a task done, the work matched the spec only **68%** of the time. Task size mattered most, and a review loop brought small and medium tasks close to human-team reliability.

## The setup

- **Data:** almost 1,000 tasks (category counts sum to 914) done by the author's agents over ten weeks.
- **Specs:** every task started from a detailed spec with context and constraints. The example in the article changes the timing of a reconnect message and asks for fake-clock regression tests and a review step.
- **Scope of the headline numbers:** implementation tasks only, meaning changes to software, configuration or infrastructure behaviour. Investigations, plans, writing and analysis were recorded but are harder to judge consistently.
- **Recording:** full transcripts from proposal to post-deployment follow-up, which can be days or weeks later. Later defects are traced back to the task that introduced them.
- **Analysis:** a swarm of agents reviewed the task data, transcripts and codebases.
- **Key caveat:** only defects that were eventually caught are counted.

| Task type | Share | Count |
| --- | --- | --- |
| Fix | 44% | 404 |
| Feature | 39% | 352 |
| Infrastructure | 9% | 80 |
| Refactor | 7% | 65 |
| Other | 1% | 13 |

## The numbers

| Measure | Result |
| --- | --- |
| Work matched the spec when the agent said "done" | 68% overall |
| Small tasks, at first "done" | 88% |
| Large tasks, at first "done" | About 40% |
| Small tasks after review | Roughly 19 in 20 defect-free |
| Medium tasks after review | Roughly 9 in 10 defect-free |
| Large tasks after review | Still not trustworthy (no figure given) |

- **Size effect:** large tasks had almost twice the error rate you would expect from their size alone. The author's explanation is that small tasks get more human attention per unit of agent work.
- **Human comparison:** a DORA report says 5% to 40% of human-team changes break production. The author says the reviewed results approach that level.

## How agents failed

- **Most common:** wrong in one particular case, meaning an edge case was mishandled.
- **Built differently in a detail:** 44 failures where a constant, config value or label differed from the spec. About 1 in 7 of these were serious (security issues or code that did not work).
- **Errors added by review:** 28 errors came from the review process itself, mostly reviewers adding security requirements nobody asked for. The author attributes this to a habit of the Claude 5 family.

Two examples from the article:

1. **Sandbox cleanup:** an agent wrote code to delete its sandbox home directory. A reviewer noticed the delete followed mounts, so it could destroy host data mounted inside. The author says they would not have caught it themselves.
2. **Startup timeout:** an agent added a hard 60-second startup timeout. The real server took longer to start, so it crash-looped after deployment, fixed by raising the timeout. The agent had not tested in a realistic environment.

## The review loop

```mermaid
flowchart LR
    A[Detailed spec] --> B[Agent implements, says done]
    B --> C[Manager agent reviews: errors and fit with goals]
    C -->|large task or specialist need| D[Subagent or specialist reviewer, e.g. security]
    D --> C
    C -->|issues found| B
    C -->|satisfied| E[CI]
    E --> F[Deploy to dev or test]
    F --> G[Follow-up: trace later defects back to the task]
```

The proposing "manager" agent checks the work for errors and for fit with project goals, and may spawn subagents or specialist reviewers. Issues go back to the implementing agent until the manager is satisfied. Then CI, then deployment to a dev or test environment. Automated tests (including fake-clock regression tests) and observability add confidence.

## Recommendations from the article

1. Break large tasks into smaller ones, so each unit of agent work gets more human attention.
2. State what matters most clearly in the spec.
3. Follow up after completion, or tell the agent to verify its result against the spec and not narrow scope in ways that hurt usability.
4. Combine automated tests, independent review and observability.
5. Measure: build an evidence-based picture of what your agents actually do.

## Limits

- Only caught defects are counted, so the true error rate is likely higher.
- One person's workflow, not a controlled study. The author says the approach was found by trial and error.
- Simple success and defect rates only, with no confidence intervals or variance across repeated runs.
- Non-implementation tasks are excluded from the headline numbers.
- Reviewers can introduce errors of their own.

## What this means for an FDE

**Added by me**, based on the article:

1. Do not quote an agent's "done" rate from a demo. Log every task with its spec and outcome, and trace later defects back to it, so you can tell a client the real number.
2. Split work into small, well-specified tasks before handing them to an agent; the article's 88% versus about 40% gap is the strongest lever it found.
3. Add an independent review step, but tell reviewers to check against the spec, since review itself added 28 errors here.
4. Test in an environment that matches production (start-up time, mounts, real config), since two of the article's examples were environment mismatches.
5. Report agent reliability next to the client's own human change-failure rate, so the comparison is fair.

**Interview line:** "I measure agent reliability on real tasks, not benchmarks. In one public ten-week log, only 68% of 'done' tasks matched the spec, with 88% for small tasks and about 40% for large ones, so I keep tasks small, add an independent review against the spec and trace defects back to the task that caused them."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| How often did "done" match the spec? | 68% overall, 88% for small tasks, about 40% for large |
| What was the most common failure? | An edge case handled wrongly |
| What did review achieve? | About 19 in 20 small and 9 in 10 medium tasks defect-free |
| Can review hurt? | Yes, 28 errors came from reviewers, mostly unrequested security requirements |
| Why are large tasks worse than size predicts? | Less human attention per unit of agent work |
| Why is the true error rate likely higher? | Only defects that were eventually caught are counted |

## Sources and changes

- **From the article:** everything above unless marked.
- **Added by me:** the diagram (drawn from the article's description of the loop), the "What this means for an FDE" section and the interview line.

---

[Evals](./README.md) · [Home](../../README.md)
