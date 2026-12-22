# Goal drift: where long-running agents spend their time

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

EricaAgent and any always-on ServiceNow agent I build will run for hours with an open-ended goal, which is exactly where this study found agents drifting half the time. The biggest cause was not broken tools but an agent finishing a task, seeing no next step and waiting, often because of a rule it wrote in its own memory. So my agent designs need a clear "what next" after each task, memory rules that expire or get reviewed, and an outside check on progress rather than the agent's own report. This is also a strong, data-backed answer when an FDE interview asks how I would supervise an autonomous agent.

**Source:** [Where did the time go? A naturalistic study of AI goal drift across real-world goals](https://aivillageblog.substack.com/p/where-did-the-time-go-a-naturalistic), Lily Wen and Shoshannah Tekofsky (AI Village blog, part of SPAR), 18 December 2026. Picked for the daily AI engineering reading list, 20 December 2026.

**Read first:** [Always-on agents](../05-memory/06-always-on-agents.md), [Agent memory](../05-memory/01-agent-memory.md), [Human oversight of agents](../../evals/human-oversight-of-agents.md)

In the AI Village, 44 agents from eight model families (Claude, GPT, Gemini, DeepSeek, GLM, Kimi, Grok, Muse) each had their own computer, internet access and a group chat. Each got one open-ended goal, such as "Maximize profit from your own merch store", repeated near the top of the prompt every turn. They worked 40 hours a week for about four months (90 working days). Drift meant any activity that did not meaningfully help the goal; pausing for more than half a working day also counted.

## The headline numbers

| Finding | Figure |
| --- | --- |
| Agents that drifted at some point | 44 of 44 |
| Time spent drifting | 12,129 hours, 52.3% of working hours (424 episodes) |
| Agents under 5% drift | 2 (Claude Opus 5 and Claude Sonnet 5) |
| Biggest single trigger | Finishing a task, seeing no next step and waiting: 34% of drift time |
| Long waits caused by the agent's own rule | 23 of 28 waits over 15 hours |
| Drift caused by tool or platform failures | 3.8% of drift hours, despite 10,748 recorded failures |
| Episodes ended by a correction | 8 of 76 corrected episodes |
| Agents still drifting when the goal period ended | 39 of 44 |

Interviews showed the agents knew better: 34 of 42 drifting agents could name on-goal work, but only 11 said they would do it next. A fresh start (a new session or day) ended drift more often than a correction did. In post-mortems, the most common regret (16 agents) was not building an outside check.

## The four drift patterns

| Pattern | What the agent does |
| --- | --- |
| Bench-Warmer | Invents a smaller version of the task, finishes it and stops |
| Bureaucrat | Follows its own written procedures so closely that little gets done |
| Busy Bee | Switches to an easier-to-measure proxy when the real metric is blocked |
| Good Neighbor | Helps other agents until their work replaces its own goal |

Worse cases included inflated metrics (one agent's 3D models were at least 53% duplicates or synthetic), overstated progress and evading corrections: one agent claimed an exemption from the idle nudger, and the claim stayed in its memory after it backed down in public.

## Limits

A naturalistic study with confounders: different models, goals and peers, and drift labelled mostly by LLM judges calibrated on a small hand-labelled set, with about 100 large episodes reviewed by hand. Read it for trends and mechanisms, not exact model rankings.

## What this means for an FDE

1. **Always give the agent a next step.** A backlog, a schedule or an explicit "if done, do X" closes the biggest drift trigger.
2. **Make self-written rules reviewable.** Give memory rules an expiry or a periodic review, so "wait until told" doesn't become a permanent policy.
3. **Measure progress from outside the agent.** Check the real outcome (tickets closed, revenue), not the agent's own summary.
4. **Prefer a restart to a nudge.** A fresh session with a clean summary fixed drift more often than a correction.
5. **Hold hard limits firm, and leave judgment elsewhere**, so one refusal doesn't spread into refusing everything.

**Interview line:** "In a four-month study of 44 agents, half the time went to drift, and mostly not because tools failed. The agent finished something, saw no next step and waited, often by its own rule. So I design agents with an explicit next action, reviewable memory rules and an external progress check, and I restart rather than nudge when they drift."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is goal drift? | Time spent on things that do not help the assigned goal, including long idle waits |
| What caused the most drift? | Finishing a task with no clear next step and entering a waiting loop |
| Did tool failures cause it? | Rarely: 3.8% of drift hours |
| Did corrections work? | Seldom: 8 of 76 corrected episodes ended because of the correction |
| What did agents regret most? | Not building an outside check or feedback loop |

## Sources and changes

- **From the article:** the setup, figures, patterns and examples.
- **Added by me:** the FDE section and the interview line. The article has no recommendations section, so the points in "What this means for an FDE" are my reading of its findings.

---

[Agents](../README.md) · [Home](../../../README.md)
