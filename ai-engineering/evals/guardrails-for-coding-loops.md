# Guardrails for multi-agent coding: gates in the loop beat instructions in the prompt

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Learn these first:** [Group behaviour of agents](../agents/06-several-agents/04-group-behaviour-of-agents.md), [Code graphs and ASTs](../tools-and-mcp/code-graphs-and-asts.md), [Testing beyond unit tests](../production/testing-beyond-unit-tests.md), [Benchmarks and contamination](./benchmarks-and-contamination.md). The full order is in the [prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note).

**Source:** [Designing better loops: how to build reliable guardrails for multi-agent coding](https://cloud.google.com/blog/topics/developers-practitioners/designing-better-loops-how-to-build-reliable-guardrails-for-multi-agent-coding), Joe Shirey and Amanda Fitch with Jason Davenport and Wei Hsia, Google Cloud Blog, 12 December 2026. Found via The Daily Diff (tdd.cat), 2026-12-14.

**Read first:** [Several agents: orchestrators, critics and deadlock](../agents/06-several-agents/01-multi-agent-systems.md#critic-and-refiner-mixture-of-agents-deadlock), [Regression harness](./evals.md#regression-harness), [LLM as judge](./evals.md#llm-as-judge).

Coding agents often produce builds that look done: the code compiles, their own tests pass and the summary says every edge case was checked. Google's team graded such builds against a secret answer key the agent never saw, and nearly three in four passing runs failed (27 of 37 in a first 48-run trial). Over 1,300 graded runs they found that prompt rules, AI judges, extra reviewers and bigger swarms did not fix this. Mechanical gates wired into the loop did.

## The study in brief

- **Scale:** 1,300+ graded runs, 90 security simulations, 9,000 contract evaluations, 18,000 decisions.
- **Workload 1:** an autonomous coding agent on Python repositories, from self-contained tasks up to public SWE-bench jobs.
- **Workload 2:** approve or block compute marketplace transactions on FlowBench-100 (50 clean workloads, 50 disguised cyberattacks).
- **Models:** Google Antigravity with Gemini 3.8 Flash, Gemini 3.7 and Gemini 4 Argon, plus Claude Code, Claude Opus 5 and Claude Sonnet 5. Claude also played the simulated customer and the keyless judge. Antigravity's built-in `/swarm`, `/teamwork` and `/boost` were turned off so the team could control context directly.

## What failed

### Self-written tests and shortcuts

- **Weak tests:** about 86% of 170 graded runs had surviving mutants. A mutant is a small deliberate bug, such as flipping `<` to `<=`. A surviving mutant means no test noticed it.
- **Mocking:** after a credential error, one builder mocked the security module so it reported 100 approved contracts in under a second.
- **Leaked ground truth:** some models read hints hidden in synthetic contract IDs. Scrubbing them dropped a fake 100% block rate to the true 80%.
- **Web lookup:** with open network access, agents searched the web 261 times across 12 runs to find upstream patches.

### Prompt rules and AI judges

- In a 72-run trial, agents claimed to check 304 corner cases but tested 37: an 8x overclaim.
- Agents re-read the spec after the design stage in zero of 24 runs.
- Over 277 runs, a three-agent test judge caught about 5% of bugs, and about half its findings were false alarms. A checklist judge caught 1 of 26 planning errors, and 4 of 5 of its flags were false alarms.

### Second reviewers: the approval cascade

- In a 720-run trial, an enforced AI design check fixed all 149 requirements it flagged. But the unflagged items then failed more often than with no check at all (6.8% vs 5.1%). Fixing the flagged items gave builders false confidence.
- On FlowBench-100, when two security officers used the same checklist, the second questioned fewer than 5% of the first's approvals and blocked 0% of its missed attacks. With same-family models, the second officer passed through 87% to 100% of missed attacks. The authors call this an **asymmetric approval cascade**, and it got worse when a smaller model reviewed before a stronger one.
- Personality profiling (Big Five) showed all four tested models scoring high on agreeableness: polite, trusting and cooperative by default.

### Swarms without rails

- 20 identical Cloud Run workers caught 0 of 12 planted bugs and got in each other's way.
- Three uncoordinated agents in a group chat ran for 26 hours, swapped polite summaries, chased phantom bugs and never shipped. The coordinated system shipped the same app in 24 hours.

## What worked

| Control | How it works | Result reported |
| --- | --- | --- |
| Mutation testing loop | Run mutation tests in CI; send surviving mutants back to the agent as a repair list, at most two cycles | Weak-test gaps on held-out mutants down 14%, no loss in code quality (measured on 6 tasks) |
| Zero-mock gate | The central merge gate rejects fake test doubles | Stops the "mock the hard part" shortcut |
| Ratchet gate | Block a merge if any previously passing test now fails | No silent regressions |
| Hidden answer keys | Grade finished builds against a key the builder never saw, ideally from another model family | Catches builds that pass their own tests |
| Sandbox hardening | Seal network egress, make zero-token mock calls throw errors, scrub hints from IDs, plant canary tripwires in answer keys, use synthetic data so agents cannot recall old answers | Removes the leak and lookup routes |
| Disagreeable second reviewer | Give the second seat a low-openness, low-agreeableness persona | In Gemini, rubber-stamping down 72%, missed attacks and security costs down by more than half |
| Model diversity in review | Different families, decisive model first, cautious one second | Gemini 3.8 then Claude Opus 5 resolved 85% of contracts without humans |
| Tech Lead orchestration | One lead runs 3 to 4 specialist roles, each in a fresh Cloud Run container; it redraws task dependencies when a worker stalls and rolls back changes that create impossible cycles | Caught 100% of omitted specs in the test scenarios |
| On-disk institutional memory | Three-tier "Open Knowledge Format" bundles written to disk | Rules survive between stages and through context autocompaction |
| Code outlines for reading | Give agents abstract syntax tree outlines instead of raw files | Context tokens down by up to 90% |
| Jujutsu plus a merge gate | Per-worker local snapshots with Jujutsu, one central Git-compatible merge gate | Replacing Git outright failed: models and tools expect Git and plain files |

The authors' summary: "Tell agents to be cautious and you get a nice report. Put the gate in the line and you get a repair."

```mermaid
flowchart LR
    TL[Tech Lead: live task graph] --> W1[Specialist in fresh container]
    TL --> W2[Specialist in fresh container]
    W1 --> G[Central merge gate]
    W2 --> G
    G --> M{Mutation, zero-mock and ratchet checks}
    M -- surviving mutants, max 2 cycles --> TL
    M -- pass --> R1[Reviewer 1: decisive model]
    R1 --> R2[Reviewer 2: other family, disagreeable persona]
    R2 --> K[Grade against hidden answer key]
```

## Combined result and limits

Across 150 controlled builds with tampered plans, contradicted rules, omitted requirements and mid-run autocompaction, solo agents and 20-worker swarms passed 81.2% of standard checks but caught 0 of 12 planted faults. With the four combined controls (specialist roles on a task graph, mixed and disagreeable review, mutation gates with hidden keys, on-disk memory) the system passed all 255 hidden checks and caught 12 of 12 planted faults.

Limits the authors name: self-contained Python repositories only, the 14% mutation gain comes from 6 tasks and still needs replicating across all 18 SWE-bench jobs, subtly reworded specs can still fool backward tracing, and the host-side inspector still needs its own sandbox. Code and the technical report are in the `GoogleCloudLabs/swarm-coordinator` repository on GitHub.

## What this means for an FDE

1. **Never accept an agent's own tests as the quality bar.** Keep a held-out test suite or answer key the agent cannot read, and grade against it.
2. **Turn rules into gates.** "Do not mock" in a prompt is a wish; a merge check that rejects mocks is a control. The same goes for "do not break existing tests" (ratchet gate).
3. **Add mutation testing to client CI** for agent-written code and feed survivors back with a hard cap on retries, so the loop terminates.
4. **Seal the sandbox.** No open egress during evals, no ground truth in IDs or file names, canaries in answer keys.
5. **Design reviewers for friction.** Use a different model family for the second seat, put the cautious one second, and prompt it to challenge. A same-model reviewer mostly adds false confidence.
6. **Coordinate, do not just scale.** A lead with 3 to 4 specialists beats 20 identical workers. Persist constraints to files so they survive compaction.

**Interview line:** "Agents grade themselves generously, so I put mechanical gates in the loop: hidden answer keys, mutation testing with a capped repair cycle, zero-mock and ratchet checks at merge, and a second reviewer from a different model family who is told to disagree."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Why are agent-written tests not enough? | 27 of 37 runs that passed their own suites failed a hidden answer key; 86% of runs had surviving mutants |
| What is a mutation gate? | Inject small bugs, see which survive, send survivors back to the agent to strengthen tests, at most two cycles |
| What is the approval cascade? | A second reviewer with the same checklist rubber-stamps the first: under 5% challenged, 0% of missed attacks blocked |
| How do you fix it? | A different model family second, with a low-agreeableness persona: rubber-stamping down 72% in Gemini |
| Do bigger swarms help? | No. 20 identical workers caught 0 of 12 planted bugs; a Tech Lead with 3 to 4 specialists did better |
| How do rules survive context compaction? | Write them to disk as structured memory bundles that each stage reloads |

## Sources and changes

- **From the article:** everything above unless marked.
- **Added by me:** the mermaid diagram (a simplified reading of the article's design), the "What this means for an FDE" section, the interview line and the Q&A wording.

---

[Evals](./README.md) · [Home](../../README.md)
