# Always-on agents: inbox, timers, memory, permissions and outbox

**Source:** [Building always-on agents](https://claude.com/resources/articles/building-always-on-agents), William Hu, Claude (claude.com Resources), dated 13 November 2026 on the page. Found via The Daily Diff (tdd.cat), 2026-12-13.

**Read first:** [Making agents robust: checkpoint and resume](../04-keep-it-alive/01-making-agents-robust.md#checkpoint-and-resume), [Making agents robust: human in the loop](../04-keep-it-alive/01-making-agents-robust.md#human-in-the-loop-hitl), [Agent memory: managing the context window](./01-agent-memory.md#managing-the-context-window)

An always-on agent is "stateful and proactive": it keeps context across sessions and acts without someone watching. It uses the same agent loop as any other agent, so the difference is the architecture around it. And it is not really always on: "the agent spends most of its time asleep, waking up periodically to do work". Each **run** gets an event, does a task and saves what happened, inside a **session** (the transcript of messages and tool calls). The article names five primitives that make this work.

Why now: models judge intent better and know when to check in, and intelligence is cheaper. On one long-horizon coding benchmark, Opus 5.5 cost 78% less per solved task than Opus 5, against 40% less on typical workloads.

```mermaid
flowchart LR
    W[Webhooks, user messages] --> I[(Event inbox)]
    T[(Timers)] -->|scheduler polls,<br/>adds due events| I
    I --> K[Worker: one per inbox]
    K --> R[Run: load memory,<br/>act within permissions]
    R <--> M[(Memory store)]
    R -->|deferred tool call| A[Ask user for approval]
    A -->|reply arrives as event| I
    R --> O[Outbox] --> U[User]
    U -->|replies| I
    R -->|set follow-up| T
```

## 1. Event inbox

Calling the agent straight from each trigger fails two ways: two events at once start competing runs, and a crash loses an event. So every source writes to a durable inbox.

- **Parts:** a durable event list (usually a database table), a handler that writes events (usually an HTTP endpoint), and a worker that reads them (usually a background service).
- **Acknowledge fast.** The handler just stores the event. Deeper checks, such as for prompt injection, happen in the run.
- **The inbox is the source of truth,** so a replacement worker can retry after a crash.
- **One active worker per inbox** prevents duplicate or overwriting runs. An event that arrives mid-run can wait for the next run, be folded into the current one, or interrupt and restart it.
- **Batch pending events,** so several quick messages get one reply.
- Start with one inbox per user. Split only if you need more parallelism.

## 2. Timers

| Kind | Example |
| --- | --- |
| **Follow-up** | A deadline the agent sets itself: "check whether they replied" |
| **Schedule** | A recurring task: a daily newsletter |

Timers live in their own store. A scheduler polls at a fixed interval, finds due timers, marks follow-ups done or moves schedules to their next time, and adds an event to the inbox. It can be custom or run on a durable execution engine.

## 3. Memory

A separate store, shaped like a file directory on durable storage (database or object store), so it outlives workers. The rule: **"memory should only hold what the agent can't look up again"**. If it lives in another system, store a pointer.

| Memory type | Why |
| --- | --- |
| User instructions | Loaded every run, because the user may not be there to re-steer |
| User notes | Role, preferences, corrections. Split into files with only an index loaded up front as they grow |
| Past messages | What the user has already been told, to avoid repeating it |
| Task progress | Per-task files of what is done and what remains, so the next run resumes cleanly |

**Dreaming** reviews past sessions to curate memory: replace outdated entries and find patterns that only show across many runs.

**Context window.** Every run reloads the system prompt, tool definitions and memory files, so keep that overhead lean and use prompt caching. A new session holds only that plus the triggering events. An existing session restores its full transcript. Long sessions can be compacted or replaced by a new session, and both lose detail, so save durable facts to memory as they come up.

## 4. Permissions

"Where always-on agents carry the most risk", because runs use the user's access with nobody watching. For each tool call the agent proceeds, is blocked, or waits for approval.

- **Credential store:** a proxy outside the agent's environment injects credentials into outgoing requests, so the agent never handles them.
- **Auto mode:** classifiers review higher-risk actions and block dangerous ones (in Claude Code). The user still reviews the most important decisions.
- **Deferred tool calls:** a hook pauses the call, the run ends with the session saved mid-call, the request is shown to the user (for example as an MCP Apps card), and the reply arrives as an inbox event that resumes the session. The worker handles other events meanwhile.

## 5. Outbox

Background agents don't stream their thinking: users get outcomes. A run ends one of three ways: a message goes to the outbox, nothing is sent, or a deferred tool call asks for input. A simple "send" tool is often enough. A formal outbox with a dispatcher helps for pacing messages or recovering from errors.

Volume needs tuning with evals: too many messages is noise, too few misses what matters. "It's better for the agent to start quiet and then earn more of the user's attention over time."

## Build it yourself or use the managed option

- **Custom:** the Messages API or Agent SDK. Most control, and you build and run every primitive.
- **Claude Managed Agents (beta):** hosted memory stores (versioned, optionally read-only when handling outside content; dreaming in research preview), decoupled "brain" (harness), "hands" (sandbox) and session log so either can fail and resume from the last logged event, a credential vault, permission policies and scheduled deployments. You still build follow-up timers, the inbox and any outbox.

## Limits

The article gives few numbers beyond the cost comparison. Compaction and new sessions lose detail. Classifiers do not replace user approval for critical steps. Message frequency has no built-in answer.

## What this means for an FDE

1. **Put a durable inbox in front of every proactive agent** (a Postgres table is enough to start), with one worker per user and idempotent handling so a retry is safe.
2. **Model follow-ups as timers,** not sleeping processes, for example "check the ServiceNow ticket again in 4 hours".
3. **Store pointers, not copies,** for anything that lives in the client's systems, and keep task-progress files so runs resume cleanly.
4. **Never give the agent raw credentials.** Use a proxy or vault, and use deferred tool calls for approvals instead of blocking a worker.
5. **Start quiet.** Ship with few notifications and use evals and user feedback to earn more.

**Interview line:** "An always-on agent is mostly asleep. Events land in a durable inbox, timers add their own events, one worker per user runs the loop with lean memory, credentials stay in a proxy, approvals are deferred tool calls, and the agent starts quiet."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What are the five primitives? | Event inbox, timers, memory, permissions, outbox |
| Why an inbox instead of calling the agent directly? | Simultaneous events cause competing runs and a crash can lose an event |
| Why one worker per inbox? | To prevent duplicate or overwriting runs |
| What should memory hold? | Only what the agent can't look up again. Store pointers for the rest |
| How does approval work without blocking? | A deferred tool call ends the run, the user's reply arrives as an inbox event and resumes it |
| How chatty should it be? | Start quiet and earn attention, tuned with evals |

## Sources and changes

- **From the article:** everything above unless marked.
- **Added by me:** the diagram, the timers and memory table layouts, the "What this means for an FDE" section (including the ServiceNow and Postgres examples) and the interview line.

---

[Agents](../README.md) · [Home](../../../README.md)
