# Group behaviour of agents: why sensible agents fail together, and the ideas used to fix it

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Needed for:** [PR #24](./05-multi-agent-governance.md) (multi-agent governance), [PR #38](../../evals/guardrails-for-coding-loops.md) (guardrails for multi-agent coding)
**Read first:** [Several agents: orchestrators, critics and deadlock](./01-multi-agent-systems.md), [Leader election](../../../system-design/09-availability-and-resilience.md#4-leader-election)

*Question this note answers: what are collective-action failures, Bayesian updating, consensus and personas, in the plain sense [PR #24](./05-multi-agent-governance.md) and [PR #38](../../evals/guardrails-for-coding-loops.md) use them?*

## 1. Collective-action failures

A **collective-action failure** is when every member of a group does something reasonable for itself, and the group as a whole ends up worse off. Economists and political scientists named these patterns for humans; [PR #24](./05-multi-agent-governance.md) finds them in agents.

| Failure | Plain meaning | Agent version |
| --- | --- | --- |
| Tragedy of the commons | A shared resource with no owner gets overused, because each user pays only a small share of the cost | 50 agents drain one shared GitHub rate limit |
| Free riding | Someone enjoys a shared benefit without paying in, hoping others will | Nobody volunteers for the on-call task ([PR #24](./05-multi-agent-governance.md) found the opposite: over-volunteering) |
| Coordination failure | People who want the same outcome still collide because nobody knows who goes first | Two agents fix the same bug; duplicate PRs |
| Information cascade | People copy what earlier people concluded and ignore their own evidence | One agent flags a request as fake; the rest agree without checking |
| Rule pile-up (rule proliferation) | Rules are cheap to add and costly to remove, so they only grow | Agents keep appending to `AGENTS.md` and rarely delete |

The common fix in [PR #24](./05-multi-agent-governance.md) is **structure**: a quota, a named owner, a rotation, a cost on new rules. Prices and peer punishment did little, partly because an agent has nothing it fears to lose.

## 2. Bayesian updating, in plain words

**Bayesian updating** is the rule for changing your belief when new evidence arrives: start with a **prior** (how likely you thought something was), multiply by how much more likely the evidence is if the claim is true than if it is false (the **likelihood ratio**), and you get the **posterior** (your new belief). Each independent piece of evidence pushes you a fixed step. Simplification: real agents do not compute this; it is the ideal yardstick [PR #24](./05-multi-agent-governance.md) compares them with.

An information cascade happens when people see **conclusions** instead of **evidence**. A conclusion from agent 1 and the same conclusion repeated by agent 2 look like two votes, but agent 2 may have had no new evidence at all. That is why [PR #24](./05-multi-agent-governance.md)'s "quotes only" rule (share raw signals, not verdicts) helped.

## 3. Consensus vs leader election

**Leader election** picks one node to coordinate. The repo's system design note uses it to stop the "who watches the watcher" loop. Simple schemes like the Bully algorithm assume you can tell reliably when a node is dead; if the network splits, two nodes can each think they lead.

**Distributed consensus** is the stronger problem: several machines must **agree on one value** (or one ordered log of commands), and once decided it never changes, even when some machines crash. **Paxos** (Leslie Lamport) and **Raft** (Ongaro and Ousterhout, built to be easier to understand) solve it.

The key idea is a **quorum**: a majority of nodes. Any two majorities overlap in at least one node, so two conflicting decisions cannot both win. Raft uses leader election as one step, but a candidate needs votes from a majority, and leadership has a numbered **term**, so a stale leader is ignored. With 5 servers, a majority is 3: the cluster keeps working with 2 down and halts (safely, without wrong answers) with 3 down.

[PR #24](./05-multi-agent-governance.md)'s link: an assigned owner is like a lock, and its experiments had **no fallback** when the owner went silent. Consensus systems always have one: missed heartbeats start a new election.

## 4. Persona prompting and the Big Five

The **Big Five** is the standard model of human personality: **o**penness, **c**onscientiousness, **e**xtraversion, **a**greeableness, **n**euroticism (OCEAN). **Agreeableness** means warm, trusting, cooperative; low agreeableness means sceptical and willing to challenge.

Researchers have shown that LLMs score reliably on personality questionnaires and that a **persona prompt** ("You are a sceptical, detail-focused reviewer who expects to find faults") shifts those scores. [PR #38](../../evals/guardrails-for-coding-loops.md) found the tested models all scored high on agreeableness, which explains the **approval cascade**: a second reviewer mostly agrees with the first. Giving the second seat a low-agreeableness, low-openness persona cut rubber-stamping by 72% in its Gemini runs.

## Worked example

Thirty agents decide whether a grader read a transcript. Each gets a private test that is right 70% of the time, so each signal has a likelihood ratio of 0.7 / 0.3, about 2.33. Start at 50:50 (odds 1).

| Situation | Calculation | Belief that the true answer is right |
| --- | --- | --- |
| One correct signal | odds 2.33 | 70% |
| Two correct signals | odds 2.33 x 2.33 = 5.4 | 84% |
| First four signals misleading, then agent 5's own correct signal | odds 2.33^-4 x 2.33 = 1 / 12.7 | 7% (a rational agent still leans wrong) |
| By agent 30: 4 wrong + 26 more, of which 18 right and 8 wrong | net 18 - 12 = 6 right steps, odds 2.33^6, about 160 | 99% |

With raw signals pooled, the group recovers. With only verdicts on a board, agents 5 to 30 each see "wrong, wrong, wrong..." and add nothing new, so the group stays stuck. That is the cascade [PR #24](./05-multi-agent-governance.md) measured (over 75% wrong for Opus with a board).

**Interview line:** "Multi-agent designs fail like human groups: shared quotas get drained, work gets duplicated and agents herd on each other's verdicts. I give each task an owner with a fallback, pass evidence rather than conclusions, and make the second reviewer a different model told to disagree."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Tragedy of the commons? | A shared resource is overused because each user bears only part of the cost |
| Why does sharing conclusions cause herding? | Repeated verdicts look like new evidence but are not, so later agents ignore their own signal |
| Consensus vs leader election? | Election picks a coordinator; consensus makes a group agree on values safely; Raft uses election inside consensus |
| Why a majority quorum? | Any two majorities overlap, so two conflicting decisions cannot both be accepted |
| Why make a reviewer disagreeable? | Models default to high agreeableness, so a second reviewer rubber-stamps the first |

## Sources

- [The political economy of multi-agent governance](https://www.anthropic.com/research/multi-agent-governance), Hall, Wang, Zou, McCain and Ganguli, Anthropic (2026)
- [A Theory of Fads, Fashion, Custom, and Cultural Change as Informational Cascades](https://www.journals.uchicago.edu/doi/10.1086/261849), Bikhchandani, Hirshleifer and Welch, Journal of Political Economy (1992)
- [The Raft consensus algorithm](https://raft.github.io/), Ongaro and Ousterhout (site with the paper "In Search of an Understandable Consensus Algorithm")
- [Personality Traits in Large Language Models](https://arxiv.org/abs/2307.00184), Serapio-García et al., arXiv (2023)

---

[Up one level](../README.md) · [Prerequisites tree](../../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../../learning-tree.md)
