# Postmortems as evals: turning your own incidents into a private test suite

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Learn these first:** [Testing beyond unit tests](../production/testing-beyond-unit-tests.md), [Benchmarks and contamination](./benchmarks-and-contamination.md), [Incidents and vulnerability IDs](../safety/incidents-and-vulnerability-ids.md). The full order is in the [prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note).

**Source:** [Your Postmortems Are Your Best Eval Set](https://www.lukasmarquardt.com/writing/your-postmortems-are-your-best-eval-set/), Lukas Marquardt, 14 December 2026. Found via The Daily Diff (tdd.cat), 2026-12-15.

**Read first:** [Build the eval set](./evals.md#build-the-eval-set), [Regression harness](./evals.md#regression-harness), [Agents: evaluate the path as well as the answer](./rag-and-agent-evals.md#agents-evaluate-the-path-as-well-as-the-answer).

Public benchmarks cannot tell you which model or coding agent will work best on **your** codebase. The author argues the best eval set is private and already exists: postmortems and 5-Whys documents that record a real failure, its first symptom and what the fix needed, in code no model has seen. Turned into sandboxed tasks graded on user-visible outcomes, they separate agents that understand your system from agents that got lucky.

## Why public benchmarks are not enough

- They test general skill on shared, cleaned-up problems, with no access to your systems, conventions or failure modes. Good for a shortlist only.
- **Saturation:** on Vercel's earlier public `AGENTS.md` evals, models passed 53% of the time without documentation. Frontier models now reach 100% even without it, so the benchmark no longer tells models apart.
- Andrej Karpathy (March 2025) called it an "evaluation crisis": MMLU past its usefulness, SWE-Bench Verified "too narrow", arena leaderboards overfit.
- A high GPQA Diamond or Terminal-Bench score says little about an agent that cancels customer orders (a point from Husain and Shankar).

## Why an incident beats a synthetic test

A postmortem holds three things a synthetic test lacks: the **state before the fix**, the **symptom as first seen**, and **what a working fix required**.

**The author's FDE example (Palantir):** a pipeline over a large dataset used a daily cutoff. The test environment ran in a public cloud where every instance was on UTC, and the build passed cleanly. Production was air-gapped in the Middle East, and the timezone difference broke the daily-cutoff assumption. The team had to snapshot and rebuild from scratch, and the customer had stale, wrong data during recovery. No public benchmark contains that case.

**Vercel's private Next.js suite:** on 10 December 2026, Guillermo Rauch said Vercel's work had shifted from "DX engineering" to "eval engineering". The suite uses full-application tasks drawn from production incidents (customer sites, v0, vercel.com), agent friction reports and new features. Tasks are packaged with **Harbor**, a sandboxed agent-evaluation framework from the terminal-bench makers, and kept private to avoid contamination.

| Model group | Old public suite | Private incident suite (pass@1) |
| --- | --- | --- |
| Smaller models | Near 100% | 0% to 4% |
| Frontier models | Near 100% | 8% to 42% |

Vercel built it mainly to improve Next.js, not to rank models. Telling capable agents from lucky ones was the by-product.

## Turning a postmortem into a task

Harbor defines a task as **instruction + environment + test script**. A postmortem maps onto it in four steps:

| Step | What to do |
| --- | --- |
| 1. Starting environment | Check out the repo at the commit just before the fix, in an isolated sandbox that reflects real production constraints |
| 2. Unvarnished instruction | Write the prompt as the symptom was first reported. Remove the root cause and the 5-Whys diagnosis so the agent must investigate |
| 3. Outcome-based grading | Grade observable, user-visible outcomes, not code patterns. Vercel runs Playwright tests on the running app to catch browser, caching and navigation failures that a clean build hides |
| 4. Validate the task | Before trusting scores, run it against a reference solution, a second valid solution and a deliberately broken control |

The rule behind it, quoted from Husain and Shankar: "Write evaluators for errors you discover, not errors you imagine."

## Few postmortems? Capture operator corrections

The author suggests the higher-leverage move is to capture live operator feedback. Example: a multimedia pipeline (ingestion, transcription, translation, summarisation, entity resolution against people and location records, report compilation). When an operator flags an error, a supervisor edits the output and explains what was wrong. The system stores four things and adds them to the private suite:

1. The original input.
2. The flagged failure.
3. The corrected artefact.
4. The supervisor's commentary.

Each correction raises the bar for the next model or prompt change.

```mermaid
flowchart LR
    A[Postmortem or operator correction] --> B[Eval task: pre-fix state, raw symptom, outcome test]
    B --> C[Private suite]
    C --> D[Test the next model or prompt]
    D -->|new failure in production| A
```

## Limits and traps

- **Noise:** a small suite gives wide confidence intervals; a five-point gap may be noise. Use it to catch big regressions and to separate agents that understand the system from those that fail outright, not to rank close models.
- **Cost:** full-application agent evals in sandboxes cost far more than unit tests. Vercel runs theirs on a controlled schedule, not on every change.
- **Git history leakage:** after a bug is fixed, the patch is in the repo history. If the harness does not strip future commits, tags and reflogs, the agent can read the fix and score 100% without solving anything.
- **Human judgement stays:** automated checks handle mechanical correctness, but deciding what "good" means is human work. Vercel: "Even with automated checks, we keep a human in the loop when building evals."

## What this means for an FDE

1. On a new engagement, ask for the client's postmortems, incident tickets and 5-Whys documents in week one. They are a ready-made eval backlog.
2. For each chosen incident, record the pre-fix commit, the first user report and the outcome check, and keep the task in a private repo.
3. Build the sandbox to match the client's production constraints (air-gapped network, timezone, data volume), since that is where the real failures came from.
4. Strip git history after the pre-fix commit and test each task with a good, an alternative and a broken solution before using it.
5. Add an operator-correction capture to any human-reviewed workflow you deploy, so every correction becomes a regression case.
6. Present results as "catches regressions and outright failures", not as a fine-grained model ranking.

**Interview line:** "My best eval set is the client's own incidents. I replay each postmortem from the commit before the fix, with the symptom as first reported and an outcome test, and add every operator correction to the suite, so model or prompt changes are judged on failures we actually had."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What does a postmortem give that a synthetic test does not? | The pre-fix state, the raw symptom and what a real fix needed, in unseen code |
| What are the three parts of a Harbor task? | Instruction, environment, test script |
| Why grade outcomes instead of code? | Many valid fixes exist, and user-visible failures can hide behind a clean build |
| How can the agent cheat? | Reading the fix from git history if future commits, tags and reflogs are not stripped |
| How do you validate a task? | Reference solution, a second valid solution, and a deliberately broken control |
| What if there are few postmortems? | Capture operator corrections: input, failure, corrected output, commentary |

## Sources and changes

- **From the article:** everything above unless marked, including the Palantir and Vercel examples and the cited quotes.
- **Added by me:** the step table layout, the diagram wording, the "What this means for an FDE" section and the interview line.

---

[Evals](./README.md) · [Home](../../README.md)
