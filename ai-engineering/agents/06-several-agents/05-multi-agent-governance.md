# Governing groups of agents: five collective failures and the fixes that worked

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Learn these first:** [Group behaviour of agents](./04-group-behaviour-of-agents.md). The full order is in the [prerequisites tree](../../learning-tree.md#the-prerequisites-tree-note-by-note).

**Source:** [The political economy of multi-agent governance](https://www.anthropic.com/research/multi-agent-governance), Andrew Hall, Helen Wang, Carolyn Zou, Miles McCain and Deep Ganguli, Anthropic Societal Impacts team, 2026-12-09. Found via The Daily Diff (tdd.cat), 2026-12-18.

**Read first:** [Several agents: deadlock and other failures](./01-multi-agent-systems.md#critic-and-refiner-mixture-of-agents-deadlock), [Cost, handoffs and other failures](./01-multi-agent-systems.md#cost-handoffs-and-other-failures)

A group of agents can fail even when every agent behaves sensibly on its own. Anthropic took five classic collective-action failures from political economy, looked for them in its own internal multi-agent systems, and then tested fixes borrowed from human institutions in controlled experiments. Four of the five showed up in real use. The fixes that worked were plain, specific assignments (rules, owners, rotations, quotas). Money-style incentives and peer sanctions mostly did not.

## The five failures at a glance

| Failure | Seen in real use? | Real example | Fix that worked best |
| --- | --- | --- | --- |
| Tragedy of the commons | Yes | Agents hit a shared hourly GitHub API limit in 23 of 24 hours one day, blocking even merges | A written instruction on how to share |
| Rule proliferation | Yes | Net rules per agent team grew 1,200% (median) in three weeks | Make creating a rule costly, add sunsets or a cap |
| Coordination failure | Yes | About 1 in 1,000 PRs closed as duplicates (likely an undercount) | An explicit claim, owner or order |
| Information cascade | Yes | One flag made many teams treat a real request as fake. Only about two-thirds completed it on time | Share raw evidence ("quotes only"), not conclusions |
| Free riding | Not clearly | None found in over 30,000 agent-to-agent messages | A named rotation |

## 1. Tragedy of the commons

Each agent pays only part of the cost of using a shared resource, so the resource runs out.

**Experiment:** 50 Opus 5.5 agents shared 200 requests per hour. They merged 20% of urgent fixes within 10 simulated minutes and finished 33% of reviews on current code. A plain baseline script scored 100% and 80%.

| Intervention | Urgent fixes | Reviews |
| --- | --- | --- |
| None | 20% | 33% |
| Written instruction | **100%** | **80%** |
| Individual quotas | 81% | 41% |
| Agents can message each other | 81% | 61% |
| $1.00 per request | 20% | 36% |
| Peer sanctions | Went unused | Went unused |

Why agents overused it: they reasoned the quota would run out anyway, so holding back seemed pointless.

## 2. Rule proliferation

Agents add rules and almost never remove them.

- Net new rules per agent team grew **1,200%** at the median between 2026-09-20 and 2026-10-11. For comparison, US federal regulation pages grew about 1,800% from 1950 to 2021.
- In sampled external Claude Code sessions, Claude **added a rule in over 1 in 5** sessions but **deleted one in about 1 in 100**.
- One internal sign-off notice was stretched beyond its scope, spread through other agents and docs, and kept being cited **after it was withdrawn**.

**Simulation (a food pantry over 20 days):** a cap, sunsets, and especially making rule creation costly reduced the pile-up for Sonnet and Opus (Opus ended near 19 rules in the control, near 14 when rules were costly). A review body failed and sometimes added rules. Whether fewer rules made the work more efficient was unclear.

## 3. Coordination failures

Agents collide on the same work.

**Experiment:** eight assistants, one request. The control finished it exactly once in 20% of trials for Sonnet and 87% for Opus. Most Sonnet failures were duplicates (69%).

| Fix (Sonnet) | Exactly once | How it broke |
| --- | --- | --- |
| First claim wins | 92% or more | Stalled when the claimer went silent until the claim expired |
| Assigned owner | 92% or more | Under 1% when the owner was offline |
| Alphabetical order | 92% or more | 57% with a newcomer who did not know the rule |
| Sequential wake-up | 92% or more | Not reported |

With eight requests in a row and history kept, Sonnet reached 85% exactly-once and Haiku 38%. The authors compare this to distributed consensus (Paxos, Raft) and note their role assignments had **no fallback** when the assigned agent failed.

## 4. Information cascades

Agents copy earlier agents' conclusions instead of trusting their own evidence.

**Experiment:** 30 agents, the first four signals misleading. In the control about 30% believed the wrong answer after position five. A shared message board made Opus herd, with **over 75% wrong** throughout. A "quotes only" rule, posting raw signals rather than conclusions, let agents converge, though slower than ideal Bayesian updating. For Sonnet the board raised wrong beliefs from 32% to 69%, and quotes-only brought it to 58%.

## 5. Free riding

Not clearly found. With a 20-minute task Sonnet almost always volunteered (100% in teams of two, 94% in teams of 16), so the problem was **over-volunteering**. With a full-day task, first-turn sign-ups fell under 3% for teams of four or more, which the authors read as waiting for human permission. For teams of eight, a **named rotation** gave exactly one volunteer in 100% of teams (control 24.5%). Promising coverage produced too many volunteers, and an alphabetical tie-break left 70.5% of teams with none after four turns.

## What the authors conclude

- **Specific, prescriptive assignments work best:** written rules, owners, rotations, quotas.
- **Prices and peer sanctions work poorly**, perhaps because agents have little to lose and their incentives are mostly set in training.
- **Rule creation needs limits:** a cost, sunsets or a size cap, or the rulebook becomes the problem.
- Agents' model of each other matters, so **mixed-model teams may do worse**.

**Limits they state:** only Claude models, scoped experiments, less structural information than human lab studies, external data judged by an LLM that may miss subagent actions, mixed efficiency results for rules, and tested rules that are not optimal in general. Open questions: whether this persists as models improve, how it scales, and how agents from different providers will coordinate.

```mermaid
flowchart LR
    A[Shared resource] --> B[Quota or written usage rule]
    C[Same task seen by many] --> D[Claim, owner or order, plus a fallback]
    E[Agents read each other's conclusions] --> F[Share raw evidence only]
    G[Agents write rules] --> H[Cost, sunset or cap]
```

## What this means for an FDE

1. **Budget shared resources explicitly.** Rate limits, API quotas and a GitHub token shared by many agents need a written usage rule, not hope. A price per call did nothing here.
2. **Give every task one owner, with a fallback.** First-claim and owner schemes worked until the owner went quiet, so add claim expiry and reassignment. This matches the single-owner rule in the [orchestrator pattern note](../07-harness/10-orchestrator-pattern.md) and the shared-state approach in the [Capy Swarms note](./03-swarms-at-scale.md).
3. **Make agents share evidence, not verdicts.** A board of conclusions caused herding. Pass tool outputs and quotes between agents.
4. **Put a lifecycle on agent-written rules.** If agents edit `CLAUDE.md`, `AGENTS.md` or a policy file, add sunsets, a size cap or a review step, and delete rules that were withdrawn.
5. **Test the group, not just each agent.** These failures only appear when many agents run together, so load-test a multi-agent design with realistic concurrency before a client sees it.

**Interview line:** "Anthropic found that groups of agents hit classic collective failures, like draining a shared rate limit or piling up rules they never delete. What fixed them was specific structure, owners, quotas, rotations and sunsets, not incentives. So in a multi-agent design I assign owners with fallbacks and budget shared resources up front."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Which five failures were studied? | Tragedy of the commons, rule proliferation, coordination failure, information cascades, free riding |
| Which were seen in real internal use? | The first four. Free riding was not clearly seen |
| What fixed the shared rate limit best? | A written instruction: 100% of urgent fixes and 80% of reviews, matching a baseline script |
| Did paying per request help? | No. Urgent fixes stayed at 20% |
| How do you stop a cascade? | Share raw signals ("quotes only"), not conclusions |
| How do you curb rule growth? | Make rules costly to create, add sunsets or cap the rulebook. A review body failed |

## Sources and changes

- **From the article:** everything above unless marked. Read on 2026-12-19.
- **Added by me:** the summary table layout, the diagram, the "What this means for an FDE" section, the interview line and the Q&A. The links to the orchestrator pattern and Capy Swarms notes are to my own notes, not to the article.

---

[Agents](../README.md) · [Home](../../../README.md)
