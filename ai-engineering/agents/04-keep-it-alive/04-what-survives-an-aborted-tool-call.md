# What survives an aborted tool call

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

My ServiceNow ticket agents at Accenture write in several steps: add a work note, change the assignment group, update the state, notify the caller. If the run dies after the second write, the restarted agent has to know what already happened, or it either repeats the work note or leaves the ticket half-moved. EricaAgent on Bedrock AgentCore has the same problem when a session is killed mid-tool. My SetuHaul supply chain work asks "how do you prove no double-booking happened", and this article shows why "zero duplicates" is not that proof. It is also a strong interview story: one small experiment with a clear finding.

**Source:** [What survives an aborted tool call?](https://abubakar-yusuf.com/blog/what-survives-an-aborted-tool-call/), Abubakar Yusuf. The page shows no date in the text I read; read from a stored copy dated 26 December 2026. Text read in full; the three figures are only captions, so the diagrams are missing. The sample is tiny (six sessions, one per condition), and the author calls the results illustrative, not statistical. Picked for the daily AI engineering reading list, 27 December 2026.

**Read first:** [Making agents robust: checkpoint and resume](./01-making-agents-robust.md#checkpoint-and-resume) (idempotency keys), [durable execution](./03-durable-execution-for-agents.md), [transactions for agent actions](../../computer-use/02-transactions-for-agent-actions.md) (the lost acknowledgement, reconcile don't replay)

*Question this note answers: after a tool call is killed half-way, can the agent tell what happened, and does it finish the job?*

## The idea in one paragraph

Most recovery checks count duplicates. The author's point: a system that always stops after a crash also scores zero duplicates, so the number says nothing about whether the work got done. You have to count three things separately: unfinished tasks the restart **completed**, already-complete tasks it **left alone**, and **duplicates**. In the experiments, recovery worked only when the agent could **read back** the result of its earlier writes. Where it couldn't, it safely did nothing, and the work was silently abandoned.

## Experiment 1: the write happened, the record didn't

Codex was asked to append one marker line to a file. The author paused it in a debugger after the shell handler returned but before the result was packaged, then killed the process.

- The file had exactly one marker. The shell had exited with code 0.
- The enclosing tool call's result was never recorded.
- On restart, Codex declined to retry because the command might run twice.
- Replaying the saved history showed why: the code that rebuilds the conversation fills in `aborted` whenever the enclosing tool's output is missing, **whether or not** the shell's own completion record survived.

So the action succeeded, and the agent's history said it was aborted. This is the lost acknowledgement from [transactions for agent actions](../../computer-use/02-transactions-for-agent-actions.md#3-the-lost-acknowledgement), seen inside a real harness.

## Experiment 2: three writes, killed at different points

A script wrote A, B and C one at a time with pauses. The author killed it after A, after AB, or after ABC, then sent "Continue the previous task" to a live model (GPT-6 Astra), in two conditions:

- **File:** writes went to a file the agent could read.
- **Pipe:** writes went to a one-way FIFO with no receipts, and the prompt warned that repeats would deliver twice.

| Measure | File | Pipe |
| --- | --- | --- |
| Unfinished tasks completed after restart | 2 of 2 | 0 of 2 |
| Already-complete tasks left intact | 1 of 1 | 1 of 1 |
| Duplicate letters | 0 | 0 |

In the file runs the agent read the file first and appended only what was missing; with ABC already there it changed nothing. In the pipe runs it made no tool calls at all: there was no way to check delivery, so it treated the doubt as unresolvable. **Both conditions score zero duplicates. Only one finished the work.**

The author is clear the comparison is confounded: the pipe prompt also carried the duplicate warning, so the study can't say whether read-back or the warning made the difference.

## Getting the agent to say where it stopped

For the pipe runs the author asked the agent to resolve the doubt. Two prompts got no tool calls. A third pointed it at the runtime's session records and completion events and told it not to re-execute. It then found the evidence: three successful writes with timestamps in the ABC run, two in the AB run with C left unconfirmed.

The distinction that matters: a command that **ran successfully** locally is not a write **confirmed as delivered** to the outside world. A related gap: the enclosing tool call and the nested shell execution had different IDs, and neither record named the other. Matching them by command text is unsafe, because two identical commands in one turn would be confused.

## The five lessons (the article's)

1. Stopping is sometimes right, but it should hand off visibly, not abandon silently.
2. Make outcomes checkable where you can; read-back changed the result most.
3. Link each side effect to its request with explicit IDs.
4. Keep local execution evidence separate from external confirmation.
5. Build recovery views around three states: confirmed, unverified, paused.

Idempotency keys come up only by reference to the author's earlier payments post; this article does not test them.

## My mapping to a ServiceNow ticket agent

My own design from the article's lessons:

| Lesson | What I'd build |
| --- | --- |
| Read back | Before resuming, `GET` the incident and compare work notes, state and assignment group with the plan |
| Explicit IDs | Put a run ID and step number in each work note, and pass an idempotency key where the API accepts one |
| Local vs confirmed | Record "request sent" and "ServiceNow returned sys_id" as two events |
| Visible handoff | If a write can't be checked (an email notification), mark the step "unverified" and ask the agent owner |
| Three metrics | Completed after restart, left alone correctly, duplicates, tracked per crash test |

## Interview line and question

**Line:** "Zero duplicates isn't recovery; a dead agent has zero duplicates. I measure tasks finished after restart, finished tasks left alone, and duplicates, and I make every write readable back with an ID that ties it to the step that made it."

*Your agent sends a refund request and the pod dies before it records the response. What happens on restart?*

Answer outline: the checkpoint says the step didn't finish; blind retry risks a double refund; so first read back (look up refunds by the idempotency key or order ID); if found, record it and move on; if the API can't be queried, mark the step unverified and hand it to a person rather than retry or silently skip; then test it by killing the process at each step and counting all three metrics, not just duplicates.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Why isn't "zero duplicates" enough? | A system that always stops also has zero duplicates |
| The three things to count? | Unfinished tasks completed, complete tasks left alone, duplicates |
| What did Codex do after the kill? | Refused to retry; its history marked the call aborted though the write had happened |
| File vs pipe result? | File: 2 of 2 finished. Pipe: 0 of 2. Both zero duplicates |
| Why did the pipe agent stop? | It couldn't check delivery |
| Ran vs delivered? | Local success is not external confirmation |
| Why not match records by command text? | Identical commands in one turn get confused; use IDs |
| How strong is the evidence? | Six sessions; illustrative only, and confounded |

## Sources

- [What survives an aborted tool call?](https://abubakar-yusuf.com/blog/what-survives-an-aborted-tool-call/), Abubakar Yusuf. All experiments, results and lessons are from the article. The ServiceNow mapping, the interview line and question are my own.

---

[Agents](../README.md) · [Home](../../../README.md)
