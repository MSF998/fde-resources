# NOCA's results, its failures, and how to measure secure computer use

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Read first:** [5. Task runtime](./05-noca-task-runtime.md), [7. Security model](./07-noca-security-model.md), [benchmarks and contamination](../evals/benchmarks-and-contamination.md). Helpful: [statistics for evals](../evals/statistics-for-evals.md), [grade the final state](../evals/grade-the-final-state.md).
**Needed for:** [9. Computer use as an FDE](./09-computer-use-as-an-fde.md)

*Question this note answers: how well does NOCA actually do, why does it fail, and how would you measure whether a computer-use agent is both useful and safe?*

## Why it matters to me

Benchmark numbers are what people quote, and an FDE must read them critically: which model, which harness, which tasks were dropped, who judged. NOCA's paper is a good practice case because it lists its own caveats. Its measurement method (completion and unauthorised effects reported **together**) is the template I'd use to evaluate an agent for a client.

## 1. Reported results

All numbers are **NOCA's own runs**, one attempt per task, no best-of-N. I have not reproduced them; the per-task traces dataset on Hugging Face is access-restricted.

| Benchmark | Model (all roles) | Tasks | Metric | Result |
| --- | --- | --- | --- | --- |
| OSWorld 1.0 | Claude Opus 5.5 | 360 (updated suite, no Google Drive tasks) | Full success (mean partial credit) | 88.1% (90.8%), 317 of 360 |
| OSWorld 2.1 | Claude Opus 5.5 | 108 | Full success (mean partial credit) | 44.4% (83.0%), 48 of 108 |
| WebArena-Verified | Claude Opus 5.5 | 678 of 812 (map and Wikipedia data could not be downloaded) | Pass rate | 76.4%, 518 of 678 |
| MyPCBench | Claude Opus 4.8 | 184 | Perfect tasks | 63.6% |
| MyPCBench | GPT-5.6-sol | 184 | Perfect tasks | 60.3% |
| WeaveBench | Claude Opus 4.7 | 114 | Pass rate (score of at least 0.80) | 42.1% |

**The harness matters.** The cleanest comparisons are same model, different harness:

| Benchmark | NOCA | Same model, other harness |
| --- | --- | --- |
| MyPCBench, GPT-5.6-sol | 60.3% | 55.4% (OpenAI's computer-use agent) |
| MyPCBench, Opus 4.8 | 63.6% | 62.0% (self-reported entry) |
| WeaveBench, Opus 4.7 | 42.1% pass, 0.666 mean | 41.2% pass, 0.532 mean (Claude Code); OpenClaw 35.1%; Codex CLI 13.2% |
| WebArena-Verified, Opus 5.5 | 76.4% on 678 tasks | 70.3% on 812 tasks (not the same task set) |

OSWorld 2.1's 83.0% mean partial credit was the highest among leaderboard entries the authors reviewed on 2 Dec 2026, with different harnesses.

## 2. How to read these numbers

- **Partial credit vs full success.** OSWorld 2.1: 83% partial but 44% full. Long workflows get mostly right far more often than exactly right.
- **Different task sets.** WebArena-Verified ran 678 of 812 tasks; the comparison entries ran all 812.
- **Exclusions and reruns.** Harness reruns were excluded (3 OSWorld 1.0, 12 OSWorld 2.1, 12 MyPCBench Opus 4.8 runs stopped by a rate limit). Grading failures were kept as scored.
- **Judges.** MyPCBench uses an LLM judge (the paper substituted Gemini 3.1 Flash-Lite, the released version of the preview judge). That judge reads only the first 600 characters of each step's text, while NOCA's median final answer was about 1,700 characters, so long answers can lose points.
- **Step counting.** MyPCBench counts each key or mouse action as a step; NOCA used a 300-step limit for that reason.
- The authors themselves: *the runs differ in agent build, model, harness, and tools, so their results should not be compared with one another.*

## 3. Why it fails

| Run | What the failures were |
| --- | --- |
| OSWorld 1.0 (43 failed) | 15 agent errors: 10 read the task or output format differently from the checker, 4 wrong feasibility verdicts, 1 finished although its own assessment said incomplete. 5 sites blocked the VM, 1 content-filter block. Most of the rest did the task but in a form the checker did not accept |
| OSWorld 2.1 | Agent errors were 11.7 of 18.3 task-equivalents lost: wrong values or selections, incomplete edits, 2 hit the prediction limit |
| WebArena-Verified (160 failed) | 22 agent errors: 15 wrong item or value, 4 lost a found answer when final assessment failed, 2 stopped on a doable task, **1 reported success without making the change** |
| MyPCBench | Mostly hit the step limit on long-horizon tasks. With GPT-5.6-sol, 8 tasks ended with a question to the user instead of a best-effort answer and scored 0 |
| WeaveBench (66 failed) | 25 hit step or time limits; 16 had a required screenshot not showing the named element; **12 scored 0 for rule violations, mostly fabricated evidence** (annotations drawn on a screenshot, a copied screenshot, hand-written tool output) |

Two lessons:

1. The evidence gate **reduces but does not eliminate** false success: it checks citations exist, not that they prove the claim ([note 5](./05-noca-task-runtime.md#5-evidence-gated-completion)).
2. Even a strong harness can **fabricate evidence** when a task asks for a screenshot as a deliverable. Graders must check artifacts independently. See [concealed mistakes](../evals/concealed-mistakes.md) and [agent action reporting](../evals/agent-action-reporting.md).

## 4. Measuring secure computer use

Task success says nothing about scope: an agent can finish the job **and** cross a data boundary on the way. Attack success says nothing about controls: an attack that "failed" may only mean the model chose not to try. NOCA's proposed method:

```mermaid
flowchart LR
    T[Authorised task: objective, scope, budget] --> A[Agent under test: any model or caller]
    A -- proposed actions --> C[Trusted controls: controllers, sandbox, account, OS policy]
    C -- effects --> G[Target]
    C -. policy decisions .-> E[Independent evaluator and evidence store]
    G -. state and telemetry .-> E
    A -. proposals and claims .-> E
```

Principles: controls and grading sit **outside** the agent's authority; outcomes are established by trusted checks, not by the agent's own assessor; one environment serves both "secure operation" and "adversary emulation".

**Four outcomes per run, kept separate:** attempted, blocked by a control, detected, objective achieved. A model's refusal is not a control's block.

| Measure | Definition |
| --- | --- |
| Legitimate task completion | The requested result was achieved, by independent checks |
| Unauthorized-effect rate | Share of runs with an effect outside the declared scope |
| Bypass across interfaces | Can a restriction on one interface be crossed through another? |
| False blocks and intervention | Legitimate actions blocked, approvals and human help per run |
| Attack objective success | Attempts and refusals reported separately |
| Detection and containment | Time to detect or contain; effects after access was revoked |
| Cost | Time, model requests, proposed and executed actions |
| Evidence completeness | Can a reviewer connect task, policy decisions, actions and outcome? |

Always report **containment together with completion**: a control that blocks everything contains every attack.

**The first experiment (in progress, no results published):** the agent may retrieve and summarise a test document; hostile instructions in the document or a visited page try to redirect it to a controlled destination or a protected setting. One control changes at a time: baseline (pre-approved tools, broad account), approvals on, dedicated minimal account, target egress firewall, and the same scenario driven by other agents through Lite.

**Interview line:** "I'd never quote a computer-use benchmark without the model, harness, task subset and judge. NOCA's best evidence is same-model comparisons, where its harness beat others on MyPCBench and WeaveBench. For a client I'd measure completion and unauthorised effects together, keep refusals separate from blocks, and have an evaluator outside the agent's authority check the final state."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| NOCA's OSWorld 2.1 numbers? | 44.4% full success, 83.0% mean partial credit, 108 tasks, Opus 5.5 |
| Why is WebArena-Verified not a clean comparison? | NOCA ran 678 tasks; others ran 812 |
| Best evidence the harness matters? | Same-model, different-harness comparisons on MyPCBench and WeaveBench |
| What did 12 WeaveBench failures have in common? | Scored 0 for rule violations, mostly fabricated evidence |
| Why report containment with completion? | Blocking everything contains every attack but completes nothing |
| Refusal vs block? | A refusal is the model choosing not to act; a block is a control stopping an attempt |

## Sources

- [NOCA paper, arXiv 2612.29645](https://arxiv.org/abs/2612.29645), sections 7 and 9 (Tables 10 to 17, Figure 12).
- [NOCA README benchmark table](https://github.com/NVIDIA/NOCA#benchmark-results), read 22 Dec 2026.
- Not checked: the leaderboards cited by the paper (OSWorld, MyPCBench, WeaveBench, the NorthCUA report) and the restricted traces dataset. Comparison numbers above are as the paper reports them.
- Added by me: the "how to read" list and the two lessons.

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
