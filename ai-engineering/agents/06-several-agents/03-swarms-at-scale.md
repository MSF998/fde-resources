# Swarms at scale: running hundreds of agents without chaos

**Source:** [Introducing Capy Swarms](https://capy.ai/blog/introducing-capy-swarms), Capy engineering blog, 17 Dec 2026

**You are here:** a deep dive after stage 6 in the [agents flow](../README.md#the-flow). Read [several agents](./01-multi-agent-systems.md) first. Next: [harness engineering](../07-harness/).

*Question this note answers: what breaks when you go from a few agents to hundreds, and what runtime design keeps it working?*

```mermaid
flowchart TD
    H[Human: goal + limits] --> C[Coordinator: owns the goal]
    C --> W1[Worker thread, own VM]
    C --> W2[Worker thread, own VM]
    W1 --> S1[Sub-agents, same VM]
    W1 -. handoff .-> W2
    W1 --> B[(Task board: atomic claims)]
    W2 --> B
    W1 --> D[(Shared files: per-path versions)]
    W2 --> D
    W2 --> V[Verifier: fresh VM, other model family]
    V --> H
```

The post is a product launch. This note keeps the engineering and drops the product. Capy calls the coordinator a "Captain" and a worker a "crew thread". The figures below are the vendor's own, from one security-audit benchmark. I did not check them.

## 1. What went wrong with flat swarms

Their benchmark: find real security bugs in 325 open-source repos, each proven by a working exploit. The final runs used about 104,000 agent sessions over three weeks and reported 990 verified bugs. The first runs did badly.

- **No structure:** the first week produced 142 draft reports and zero usable ones.
- **Unbounded recursion:** a five-hour burst of about 34,500 nested sub-agents cost over $18,000 for two real bugs.
- **Root causes:** state lived in chat, no one owned each candidate, and workers graded their own work.
- **Scale problems:** raw results piled into the coordinator's history and filled its memory, mid-run prompt edits broke the cache, finishes queued behind one coordinator, and many workers pushing to one git branch kept rejecting each other.

**Interview line:** "Past a dozen workers, the failures are about state, ownership and grading, not about the model."

## 2. Who talks to whom

A shared group chat for all agents grows message traffic as O(N²), so they use three tiers instead.

| Tier | Who talks | Rule |
| --- | --- | --- |
| Vertical | A sub-agent and its parent | The runtime rejects messages between siblings. All 216,641 such messages went up or down the tree |
| Lateral | Top-level worker threads | Handoffs pass a path to the evidence (find, then validate, then verify). About 3% of messages. One-way "no reply" handoffs pass status without opening a conversation |
| Peer coordinators | Coordinator to coordinator | For work that crosses domains, such as two teams diagnosing one database lock |

This extends the orchestrator and specialist pattern in [stage 6](./01-multi-agent-systems.md#orchestrator-and-specialist-pattern): keep it a tree, allow a few named side channels, and never broadcast.

## 3. Shared state that does not live in chat

- **Shared files, versioned per path:** each file has its own history, and agent writes use compare-and-swap. Writers to different files never block each other. In their 16-writer test, one shared git branch rejected up to 8.6 pushes per publish, and the per-path store rejected none. Repos and builds stay on each VM's own disk.
- **Task board with atomic claims:** a claim is one indexed atomic update, so a worker that loses the race is told at once who owns the task. This replaces agents racing over a shared markdown checklist.
- **Pass paths, not content:** a default read of another thread returns a header and the 12 newest messages. Logs, diffs and screenshots go by file path. One parent read fell from 849k tokens to 2.3k.
- **Re-plan from stored rows each turn:** a restarted pod resumes from the database, and idle VMs can sleep. Same idea as [checkpoint and resume](../04-keep-it-alive/01-making-agents-robust.md#checkpoint-and-resume).

## 4. Verify with a different model

- Parallel discovery without independent checks multiplies false positives, and a model grading its own work shares its blind spots.
- Before a finding reaches a person, a fresh VM running a model from another family gets only a frozen reproduction kit, with none of the finder's notes, and must reproduce the bug beside a control.
- **Routing result (40 runs on 5 repos):** splitting the work by folder hurt the strongest model (3 of 5 found at about 3 times the cost of running it alone). Structured coordination with cheap "probe" workers matched the solo model's 5 of 5. One mix did it at about 45% of the solo cost with no unverified claims. On this small scope, some structured mixes cost more than the strong model alone.

**Interview line:** "Naive parallelism can make a strong model worse. I add workers only with clear ownership and an independent check on a different model."

## 5. Runtime tricks that cut cost

- **Tool calls as code:** each agent runs its tool loop as code in a sandbox, batching parallel calls and filtering results before they reach the model. Model turns fell 62%, and 46% of raw tool output stayed out of context (91% on the widest sweeps).
- **Frozen prompt prefix:** never edit the opening prompt mid-run. Append changes as short notes at the end of history. About 96% of tokens were cache reads.
- **Batch nearby completions:** results that finish within a few seconds of each other wake the coordinator once (54% shared a turn). Failures, refusals and questions for a human skip the wait.
- **Credentials stay out of workers:** git and GitHub calls go through a server-side proxy that adds short-lived tokens.

## 6. Limits and the human

- The person approves a plan with hard caps on spend (checked before every step), VM memory (checked at each VM start) and allowed models (checked at each dispatch).
- Only a person can raise a limit. At 100% of budget the fleet stops and asks once.
- Coordinators averaged 435 agent runs per human turn, and about a third of their questions were withdrawn before a human had to answer.

**Interview line:** "Every limit is enforced in code at the point of action, and only a human can raise it."

## What an FDE should take away

1. **Model quality is rarely the bottleneck past a few agents. Runtime discipline is:** a sandbox, a frozen prompt prefix, shared state that does not conflict, atomic task claims and independent checks.
2. **Keep coordination a tree.** Allow a few named side channels and never broadcast.
3. **Never let a worker grade its own work.** Verify on a fresh machine with a different model and only the evidence.
4. **Pass references, not payloads.** Paths and short headers keep the coordinator's context small.
5. **Budget caps live in code,** checked before each step, and only a human can raise them.

Fits with: [deadlock fixes](./01-multi-agent-systems.md#critic-and-refiner-mixture-of-agents-deadlock) (a tree with no sibling messages cannot loop sideways), [file system as context](../04-keep-it-alive/01-making-agents-robust.md#file-system-as-context) and [human in the loop](../04-keep-it-alive/01-making-agents-robust.md#human-in-the-loop-hitl).

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Why not one group chat for all agents? | Traffic grows as O(N²). Use a tree, a few side handoffs, and coordinator-to-coordinator links |
| Why did flat swarms fail? | State in chat, no owner per task, self-grading, and the coordinator's context filling with raw results |
| How do two workers avoid taking the same task? | An atomic claim on a task board. The loser is told who owns it |
| Why not share one git branch? | Concurrent pushes reject each other. Version each file and keep repos on each worker's disk |
| How do you stop false positives? | Reproduce each finding in a fresh sandbox on a different model, with only the evidence and a control |
| Does more parallelism always help? | No. Splitting naively made the strongest model find less at about 3 times the cost |
| How do you keep cost down? | Tool loops as code, a frozen prompt prefix for caching, batched wake-ups, and hard caps checked in code |

## Notes

- **From one vendor post.** All figures are Capy's own, from one security-audit benchmark. I did not verify them, and they may not carry over to other tasks.
- **Left out:** product names, pricing, the launch features and the list of use cases.
- **Renamed:** "Captain" is the coordinator, "crew thread" a worker thread, "Capy Drive" the shared file store, "Issue Board" the task board, "Codemode" tool calls as code.
- **Added by me:** the diagram, the takeaways and the interview lines. They summarise the post and add no new claims.

---

[Agents](../README.md) · [Home](../../../README.md) · [Tree](../../learning-tree.md)
