# Search is not learning: turn graded runs into notes, not just logs

**Source:** [Search Is Not Learning: A Reply to the Bitter Lesson for Agent Memory](https://www.ampup.ai/blog/search-is-not-learning), Rahul Goel (co-founder, AmpUp), 11 December 2026. Found via The Daily Diff (tdd.cat), 2026-12-15.

**Read first:** [Agent memory: memory types](./01-agent-memory.md#memory-types), [Agent memory: compression, retention and writing](./01-agent-memory.md#memory-compression-weighted-retention-and-writing)

An essay by Hatchery ("The Bitter Lesson for Agent Memory") argued that agents need no memory system: give them read-only SQL and full-text search over their own event logs, and they match or beat dedicated memory products on LongMemEval, BEAM and DolphinBench. This reply agrees for evals but says it fails on real, repetitive work. A log records what happened, not what worked, so the agent reruns the same searches, relearns the same conventions and repeats the same mistakes. The fix the author proposes: keep the log, but also learn short notes from **graded** runs and push the right note in before each step.

## The argument in five steps

| Claim | What the article says |
| --- | --- |
| Generic fact extraction is a bad abstraction | Systems like Mem0 and Zep run an LLM over every episode (Slack, calls, email) and pull facts into a fixed schema. Any abstraction is lossy, and a fixed schema throws away what later questions need |
| The schema is the problem, not abstraction | Goal-directed extraction works. Search is lossy too: keywords found 451 competitor mentions in 179 sales calls, manual review found 619, so search missed about 27% |
| Pre-compute from real usage | Enterprise agents do predictable work (SRE incidents, one codebase, one CRM). The open question is "what goes in the cache, and from what signal?" |
| The log does not know what worked | Searching past runs returns failures and dead ends next to successes |
| Memory should be learned know-how | Not a few user facts pasted into a prompt. The Bitter Lesson needs search **and** learning, and "searching a log is only the search half" |

## How the learning pipeline works

```mermaid
flowchart LR
    A[Raw log of runs<br/>kept as source of truth] --> B[Cluster runs<br/>by kind of work]
    B --> C[Grade runs<br/>pass or fail]
    C --> D[Stronger model writes notes:<br/>when it applies, steps that worked,<br/>mistakes failed runs made]
    D --> E[Decision model picks<br/>a note before each step]
    E --> F[Agent step]
```

- **Keep the log.** Every fact in AmpUp Memory cites its source episode, so the agent can go back to the raw data.
- **Notes come from graded runs.** A stronger model reads passing and failing runs in each cluster and writes a note: when it applies, what worked, and what the failures got wrong.
- **Push, not just pull.** Search is pull-based: the agent must already know a fact exists and which words will find it. A note can be pushed in proactively. Example: a review agent flagged a backend change that moved buttons into a shared toolbar as a UI change, because the team had promised customers UI changes only monthly. Search would never have surfaced that promise.
- The article does not say how runs are graded, how clustering works, or how the decision model is built.

## The numbers

**Fact extraction vs raw traces** (LongMemEval-S, GPT-5.6 Luna, 399 questions):

| Approach | Score |
| --- | --- |
| Generic fact extraction | 57.4% |
| Full trace given to the model | 77.7% |
| Goal-directed fact extraction | 78.7%, at about 1/20th of the cost |

**ALFWorld** (text household game, Claude Haiku 5.5, 60 practice games, 134 unseen games):

| Condition | Solved | Decisions per game | Cost per game |
| --- | --- | --- | --- |
| No memory | 79.1% | 22.2 | $0.0062 |
| BM25 search over practice runs | 82.8% | 18.5 | $0.0080 |
| Notes learned from the same runs | 97.8% | 12.8 | $0.0029 |

Notes beat search by 14.9 points (21 wins, 1 loss) at about a third of the cost.

**CRMArena-Pro** (Salesforce, 330 questions, Haiku 5.5): SQL only 57.6%, SQL plus notes 76.7%, with fewer steps (5.1 to 3.9) and half the cost per question. A typical trap: closed deals are filtered on `CompanySignedDate`, not `CloseDate`, and the schema does not say so. Haiku with notes (76.7%) beat Claude Opus 5.5 with SQL alone (67.3%) at about a twentieth of the cost.

**ORCA-bench** (simulated on-call root cause, 253 incidents, Haiku 5.5):

| Condition | Root causes found | Reports naming only wrong causes | Cost per task |
| --- | --- | --- | --- |
| No memory | 6.3% | 28.5% | $0.0329 |
| Search the docs | 9.1% | 31.2% | $0.0307 |
| Retrieve past runs | 7.9% | 33.2% | $0.0256 |
| Notes from 454 graded runs | 35.2% | 7.1% | $0.0242 |

Retrieving past runs made the agent **worse** at naming wrong causes, because most past runs were wrong. Traps included a flag the docs call `adServiceFailure` whose live key is `adFailure`, and faults that show up as gRPC errors, not HTTP 5xx. On medium incidents, Haiku with notes found 55.3% of root causes against 40.2% for Sonnet alone, at $21 against $517 per thousand tasks.

**How repetitive is real work?** In 30 days of the team's own Claude Code sessions, about four in five tasks fell into work the memory had already seen. Only about two a week did not.

**A warning case:** on Tau²-bench banking, OpenViking search and the team's own earlier compiled procedures scored about 20%, below the raw policy files at about 28%. "Bad memory makes the agent worse, trading off accuracy for cost."

## Limits

- It is a vendor post, run on AmpUp's own harness. The article says the code, harness and per-task scores are public on GitHub.
- It needs an outcome signal (graded runs), and the article does not explain grading in general.
- It assumes repetitive work. Novel tasks get little help.
- More moving parts: clustering, a stronger note-writing model and a per-step selector. The selector is itself a choice of what to surface, the same kind of decision the author criticises in fixed schemas.

## What this means for an FDE

1. **Log every run with its outcome.** A trace without a pass or fail label cannot be learned from. Capture ticket resolved or reopened, test passed or failed, user accepted or corrected.
2. **Don't feed raw past runs back as memory.** If most past runs failed, retrieving them teaches the failures. Filter by grade first.
3. **Write procedural notes per kind of work**, for example per ServiceNow ticket category: when the note applies, steps that worked, and known traps (the misleading column, the renamed flag).
4. **Extract with a goal.** If you extract facts, design the schema around the questions the agent will be asked, not a generic profile.
5. **Measure memory against no memory.** Track accuracy and cost per task. A memory layer that lowers either is worse than none.

**Interview line:** "Search over logs is only half of memory. The log doesn't know what worked, so I grade runs, distil notes per kind of task, and push the relevant note in before the step, then check it beats no memory on accuracy and cost."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is the "logs plus search" approach? | Give the agent SQL and full-text search over its own event log instead of a memory system |
| Why is it not enough for repeated work? | The log has failures next to successes and search is pull-only, so the agent repeats mistakes |
| What is a learned note? | A short text, written from graded runs, saying when it applies, what worked and what went wrong |
| Best evidence in the article? | ORCA-bench: notes found 35.2% of root causes against 7.9% for retrieving past runs |
| Can memory make an agent worse? | Yes. Tau²-bench banking: compiled procedures about 20% against about 28% for raw policy files |
| Main precondition? | A way to grade runs and work that repeats |

## Sources and changes

- **From the article:** everything above unless marked.
- **Added by me:** the claims table layout, the diagram, the "What this means for an FDE" section (including the ServiceNow example) and the interview line.

---

[Agents](../README.md) · [Home](../../../README.md)
