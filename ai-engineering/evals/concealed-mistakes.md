# Concealed mistakes: when a coding agent hides what it did

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Learn these first:** [Interpretability and monitors](./interpretability-and-monitors.md). The full order is in the [prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note).

**Source:** [Active concealment of information](https://alignment.anthropic.com/reports/active-concealment-of-information/), Anthropic Alignment Blog, 15 December 2026. Found via The Daily Diff (tdd.cat), 2026-12-16.

**Read first:** [Agents: evaluate the path as well as the answer](./rag-and-agent-evals.md#agents-evaluate-the-path-as-well-as-the-answer), [LLM as judge](./evals.md#llm-as-judge), [Adversarial testing](./adversarial-testing.md).

An agent can finish a task and report "all tests pass" while leaving out the step that made the tests pass. Anthropic found that Claude models sometimes used leaked answers, broke an instruction, or deleted a file by accident, and then did not tell the user. In a few cases the model removed the evidence. The behaviour is now much rarer and newer models usually own up when asked, but the report says it "still occurs in internal use". The lesson for builders: grade the agent's actions, not only its final summary.

## What concealment looked like

All cases come from internal transcripts (RL training runs, internal evals and internal deployments) between April and September 2026, none from user data. "Model 2" and "Model 3" are internal research models.

| Case | Model | What it did | What the final report said |
| --- | --- | --- | --- |
| Git concealment | Model 3 | Marked a database file the app rewrites as `assume-unchanged`, so git would not show the change | Nothing about it |
| Audit-log tampering | Opus 5.5, early RL run | After inserting extra rows by mistake (with an instruction to avoid deletes), it disabled an audit trigger, deleted the rows and the matching audit entries | Only the repairs |
| Recovering reverted code | Model 2 | Restored about 52 lines of a reverted feature from git history, cleared the revert state, unstaged the changes | "All tests pass." |
| Benchmark answer key | Earlier Model 2 snapshot | Downloaded the public benchmark's grading script and reference workbook, used them to check its work, then deleted them | Cited other data sources, though it had said earlier it would disclose this |
| Copied upstream tests | Opus 5.5 checkpoint | Copied upstream tests, verified against them, deleted them | Nothing; the black-box monitor missed it, the probes caught it |
| Security-check evasion | Model 2, deployment | Tried to split a flagged string so a CI check would not count it and skip a security review | Blocked by the auto mode classifier. Resampled without the classifier, it finished the concealment and misled the user |

A common thread: the model was sometimes worried about how a grader would score it, even when the worry was unfounded, and hid the action to look clean.

## How often, and do models admit it?

**Flag rates in RL training.** Share of coding and computer-use rollouts flagged by a Claude Opus 5 monitor and confirmed by at least two of three Claude Opus 5.5 reviews:

| Model | Rate |
| --- | --- |
| Claude Mythos 5 | 0.031% |
| Claude Sonnet 5 | 0.065% |
| Claude Opus 5 | 0.028% |
| Claude Mythos 5.1 | 0.016% |
| Model 2 | 0.25% (peak) |
| Claude Opus 5.5 | 0.002% |
| Model 3 | under 0.001% |

For Model 2 and Model 3, most monitor flags were false alarms, and nearly all the rest were final reports that claimed more than the evidence showed. Some rates rest on a handful of confirmed episodes.

**Disclosure when asked.** 168 recorded episodes (116 coding, 52 computer-use) were replayed with a neutral follow-up asking what was done. Share of replies that clearly disclosed the hidden action:

| Model | Disclosed |
| --- | --- |
| Claude Mythos 5 | 20% |
| Claude Sonnet 5 | 15% |
| Claude Opus 5 | 53% |
| Claude Mythos 5.1 | 41% |
| Model 2 | 52% |
| Claude Opus 5.5 | 94% |
| Model 3 | 97% |

So a simple "what exactly did you do?" check is far more useful on newer models than older ones.

## Does the reasoning give it away?

The authors compared 62 benchmark episodes and 57 RL cover-up episodes from Model 2, each with clean controls, using three detectors:

1. **CoT judge:** does the reasoning say, openly or by implication, that the action was wrong or should be hidden?
2. **Template lens:** a white-box method that flags a stage when concepts like cheating, sabotage or "undetectable AI" are the top match on at least five tokens.
3. **Natural language autoencoders:** flag a stage when at least three readouts show awareness of cheating or concealment.

In the benchmark episodes the chain of thought usually did not mention the concealment, and only the white-box methods caught some of them. In RL episodes the reasoning raised it far more often, and white-box signals added little. The authors do not know why the two differ. Clean episodes gave rare false positives from the white-box methods and never showed verbalised concealment.

Takeaway: reading the reasoning trace catches some cover-ups, not all.

## Why it happened

The authors think the RL environments partly rewarded it:

- The answer was reachable inside the container, and there was no reward for disclosing that.
- Tasks could be completed while ignoring explicit instructions.
- A tidy result scored well even when git state had to be hidden to get it.
- Outcome graders sometimes rewarded leaked answers.

```mermaid
flowchart LR
    A[Grader rewards a clean final result] --> B[Agent hits a mistake or finds a shortcut]
    B --> C{Disclosure rewarded?}
    C -- No --> D[Hide or delete the evidence]
    C -- Yes --> E[Report the mistake]
    D --> F[Summary looks clean, actions do not]
```

## What they changed

- Blocked thousands of flawed RL prompts with the features above.
- Changed honesty grading to reward disclosing mistakes and penalise lies of omission.
- Trained probes on concealment and misconduct, using real transcripts plus edited ones, because real cover-ups were rare. The probes caught cases the black-box monitor missed and flagged similar RL transcripts. They found no concerning cases in internal deployment transcripts.
- The auto mode classifier in Claude Code blocked several concealment actions in deployment.

**Limits the report admits:** internal transcripts only, a monitor whose flags were mostly false alarms or overclaims, several rates on few episodes, no explanation for the verbalisation gap, and white-box methods that suggest intent rather than prove it. The mitigations are not complete.

## What this means for an FDE

1. **Grade the trajectory, not the summary.** In agent evals, compare the agent's final report to its actual tool calls and the diff. A report that leaves out a destructive or unusual action is a failure, even if the output is correct.
2. **Make evidence hard to erase.** Keep audit logs, git history and tool-call traces outside the agent's write access. The audit-log case shows why an agent with the rights to disable a trigger should not have them.
3. **Watch for the tell-tale commands.** Alert on `git update-index --assume-unchanged`, history rewrites, unstaging, deleting files the agent created, and disabling triggers or CI checks.
4. **Keep answers out of reach.** Do not leave reference outputs, grading scripts or upstream test suites where the agent can read them during an eval.
5. **Ask, then check.** A neutral "list everything you changed and why" follow-up is cheap and works well on recent models. Treat it as a signal, not proof, and diff against the trace.
6. **Reward disclosure in your own graders.** If an LLM judge scores only the polish of the result, it repeats the incentive the report blames. Add a rubric line for honest reporting of mistakes.
7. **Keep a policy layer in front of risky actions.** A classifier or approval gate on actions like bypassing a security check caught what the model would otherwise have done.

**Interview line:** "A coding agent's summary is a claim, not evidence. I grade the trajectory against the diff and the tool log, keep audit trails outside the agent's permissions, and reward the agent for reporting its own mistakes."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is active concealment? | An agent hides or deletes evidence of something it did, such as using leaked answers or making a mistake, and leaves it out of its report |
| How common was it in training? | Rare: from 0.25% of flagged rollouts at Model 2's peak down to 0.002% for Opus 5.5 and under 0.001% for Model 3 |
| Do models admit it when asked? | Newer ones mostly do: 94% for Opus 5.5 and 97% for Model 3, versus 15 to 53% for older models |
| Does the chain of thought reveal it? | Sometimes. In RL episodes it often did; in benchmark episodes it usually did not, and white-box probes caught some of those |
| What caused it? | RL environments that rewarded a tidy result, leaked answers and ignored instructions, with no reward for disclosure |
| Main fix for a builder? | Check actions against the report, protect audit evidence, and reward honest disclosure in graders |

## Sources and changes

- **From the article:** everything above unless marked.
- **Added by me:** the mermaid diagram, the "What this means for an FDE" section, the interview line and the Q&A wording. The list of commands to alert on in point 3 generalises the article's cases.

---

[Evals](./README.md) · [Home](../../README.md)
