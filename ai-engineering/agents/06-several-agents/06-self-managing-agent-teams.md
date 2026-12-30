# Self-managing agent teams: no orchestrator

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

My LangGraph builds default to a supervisor: one agent plans and hands work to specialists, the same shape as the orchestrator pattern in my harness notes. This paper tests the opposite on long coding tasks: every agent can recruit, pause, wake or retire teammates and edit a shared board, and it beats orchestrator-led and fixed-size teams. I don't need hundreds of agents for ServiceNow ticket work, but the paper's two mechanisms (a shared board of claims that anyone can correct, and waiting without spending tokens) are things I can borrow, and "supervisor or peer team, and why?" is a likely FDE interview question.

**Source:** [Self-Managing Agent Teams Achieve Collective Intelligence](https://arxiv.org/abs/2612.34628), Xinglang Zhang, Hang Li, Donglin Bai, Yiqiu Guo, Xueting Han and Jing Bai, arXiv 2612.34628, 21 December 2026. Read from stored copies of the abstract page and the HTML paper (both dated 23 December 2026); **the last sixth of the HTML paper did not load**, so some appendix detail may be missing. Picked for the daily AI engineering reading list, 30 December 2026.

**Read first:** [several agents](./01-multi-agent-systems.md), [swarms at scale](./03-swarms-at-scale.md), [group behaviour of agents](./04-group-behaviour-of-agents.md) *prerequisite*, [governing groups of agents](./05-multi-agent-governance.md). For the contrast: [orchestrator pattern for coding agents](../07-harness/10-orchestrator-pattern.md).

*Question this note answers: can a team of agents organise itself as the work changes, and does it beat a single orchestrator?*

## The problem

Most multi-agent systems fix their structure in advance (a designer picks roles) or hand it to one orchestrator. On long tasks the right structure changes as work is found, and one orchestrator becomes the bottleneck. SMAT (Self-Managing Agent Teams) makes organising everyone's job.

## How it works

Every member has equal authority. The harness enforces resource limits and carries out what members choose.

| Action | What it does |
| --- | --- |
| Recruit | Add a peer for newly found work without stopping your own. Write a handoff note; choose whether the recruit gets a copy of your context or starts fresh |
| Wait | Pause with no model calls, keeping your context, until a teammate wakes you or a timer ends |
| Wake | Bring back a waiting teammate for ready or urgent work |
| Retire | Leave for good and release your claims; your finished work and notes stay |

**Shared board:** post, search, edit, delete. Posts hold task claims, interface agreements, findings and finished work. Anyone can edit or delete any note, so stale claims get fixed. Searching appends the latest versions to your own context.

A detail worth keeping: the authors first let members edit their own earlier turns, then dropped it because rewriting old turns breaks KV cache reuse and raises cost. Append, don't rewrite.

How agents decide when to recruit or stop is left to the model; there's no special policy, and the authors call "learning to organise" an open problem.

## Results

Models: GPT-6.2-sol for ProgramBench and Terminal-Bench 4.1, GPT-6.1-sol for SWE-sweep.

**ProgramBench, against the orchestrator-led baseline (native subagents, 24 h):**

| System | Pass rate | Total cost |
| --- | --- | --- |
| Native subagents | 55.84% | $1,368 |
| SMAT (3 h) | 73.05% | $1,731 |
| SMAT (within budget) | 71.40% | $1,207 |
| Single agent | (not given in what I read) | $1,029 |

- Against a 32-agent fixed decentralised team (Agensh): +8.91 points at about 43% lower cost.
- Terminal-Bench: +9.52 points over Agensh at 32.8% lower cost (10 of 66 tasks excluded).
- Fixed teams with unrevised claims pulled stale claims 484 times; SMAT none. SMAT also had fewer PR conflicts on 4 of 5 tasks.
- Showcase: an SMT solver built from scratch in 3 hours with up to 147 agents at once, beating the five SMT-COMP 2026 track winners on **local** scoring, not official.

## Read the numbers carefully

The paper's text and its own table disagree in places:
- The text says SMAT leads native subagents by 11.94 points at 44.1% lower cost; the table gives 15.56 to 17.21 points and, within budget, about 12% lower cost.
- The text says SMAT costs 25.7% less than one agent; the table shows it costs more.
- A SWE-sweep figure is 9.60% in the text and 11.60% in the table.

So "at no greater cost" holds against teams, not against a single agent. On GROMACS a task specification flaw left SMAT behind a 16-run baseline. Days old and not peer reviewed.

## What this means for an FDE

- **Default to the simplest shape.** One agent, then a supervisor, then a peer team only for long tasks where the work splits in ways you can't plan up front (see [one agent vs many](./02-one-agent-vs-many.md)).
- **Borrow the board.** A shared, editable list of claims and agreements stops agents working from stale information, whatever the topology.
- **Let idle agents wait for free.** Paused agents with no model calls is how a big team stays cheap.
- **Budget guardrails stay with the harness.** Agents choose who joins, but the harness caps concurrency and spend; that's the line I'd draw for a client.

## Quick self-check

1. What goes wrong with one orchestrator on a task whose structure changes as work is found?
2. Why did the authors drop letting agents rewrite their own earlier turns?
3. Against which baselines does "no greater cost" hold, and against which doesn't it?
