# Persistent agents: six patterns from LangChain

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

EricaAgent and any ServiceNow agent I build should not only answer when tagged. It should watch a ticket queue, follow up on a ticket that has waited too long and remember what each team prefers. These six patterns are a ready design for that: a heartbeat instead of one cron job per ticket, goal files instead of a growing chat history, and a nightly memory merge that keeps what the user said apart from what the agent guessed. They also give me concrete words for the FDE interview question "how would you build an agent that works for days, not one request".

**Source:** [Patterns for building persistent agents](https://www.langchain.com/blog/patterns-for-building-persistent-agents), Nathan Drezner (LangChain blog), 19 December 2026. Picked for the daily AI engineering reading list, 21 December 2026.

**Read first:** [Always-on agents](./06-always-on-agents.md), [Agent memory](./01-agent-memory.md), [Goal drift in long-running agents](../04-keep-it-alive/02-goal-drift-in-long-running-agents.md), [Orchestrator pattern](../07-harness/10-orchestrator-pattern.md)

A **persistent agent** lives in a workspace such as Slack. It sees messages it was not tagged in, follows up on long tasks, runs recurring jobs, remembers context and hands work to subagents. The article shows six patterns as building blocks in LangSmith Managed Agents (the `mda` CLI and the `managed_deepagents` SDK). They combine; none of them is a fixed "mode".

## The six patterns

| Pattern | What it does | How it is built |
| --- | --- | --- |
| **1. Watch mode** | Reads every channel message, not only mentions, and replies only when it can help | `trigger_mode="all"` on the channel; `instructions.md` says when to speak; the agent outputs `[quiet]` when it has nothing to add. A scheduling tool sets one-time check-ins |
| **2. Goals** | Tracks a multi-step outcome across days | One file per goal at `/memories/user/goals/<slug>.md`: status (active, paused, completed, abandoned), outcome, done criteria, current state, next step |
| **3. Skills** | Packages repeated work, like a morning brief, once for a whole team | A shared skill with defaults; each person adopts it with their own schedule and settings, so fixes reach everyone |
| **4. Heartbeat** | Wakes the agent on a schedule to move goals forward | One hourly run per user, under that user's identity. `before_agent` middleware creates it on the first DM, so the model never has to remember to |
| **5. Dreaming** | Turns daytime notes into lasting memory | During the day the agent appends short notes to `buffer.md`, marking what the user said vs what it inferred. A nightly job merges durable notes into `AGENTS.md` and topic files |
| **6. Agent swarms** | Lets the agent keep talking while others work | An orchestrator starts async subagents (researcher, reviewer, a forked copy of itself) with `start_async_task`; they report back |

## Details worth remembering

- **One heartbeat, many goals.** A single hourly loop reads all goal files and advances each one. The alternative, a separate polling schedule per goal, multiplies runs and is hard to clean up. Recurring jobs (a daily brief) stay as scheduled tasks, not goals.
- **Protecting attention.** The heartbeat may make at most one unasked offer per 24 hours, only in working hours, and waits seven days after an offer nobody answered. Offers are logged in `proactivity.md`. Without limits like these a proactive agent becomes spam.
- **Dreaming keeps sources.** The nightly merge removes duplicates, leaves contradictions it is unsure of in the buffer and clears only notes it has saved. Querying traces can replace the buffer when you want to review whole conversations.
- **Identity follows the channel.** A check-in set in a channel belongs to the agent; one set in a DM belongs to the person who asked. Permissions come from that owner.
- **Subagents are not free.** The article says plainly that subagents don't always improve a workflow.

## How it maps to what I know

| Pattern here | Same idea elsewhere in this repo |
| --- | --- |
| Heartbeat | Timers in [always-on agents](./06-always-on-agents.md) |
| Goal files | File system as context in [making agents robust](../04-keep-it-alive/01-making-agents-robust.md#file-system-as-context), and the "always give a next step" fix in [goal drift](../04-keep-it-alive/02-goal-drift-in-long-running-agents.md#what-this-means-for-an-fde) |
| Dreaming | Writing and decaying memory in [agent memory](./01-agent-memory.md#memory-compression-weighted-retention-and-writing) |
| Swarms | [Orchestrator pattern](../07-harness/10-orchestrator-pattern.md), [one agent vs many](../06-several-agents/02-one-agent-vs-many.md) |

## Open questions the article leaves

How proactive an agent should be, whether subagents and dreaming will still be needed as models improve, and whether scheduled skills should become built in. The author argues that hard-coding these as modes would limit the system.

**Interview line:** "For an agent that runs for days I keep state in goal files, not in the chat. One heartbeat per user advances every goal, with hard limits on unasked messages. A nightly job merges the day's notes into long-term memory and keeps what the user said apart from what the agent inferred."

## Interview question

*You are building a ServiceNow agent that should chase stale tickets for a week. Why use one hourly heartbeat plus goal files rather than a cron job per ticket, and what stops it from pinging engineers too often?*

Answer outline: goal files hold status and next step outside the context window, so any run can pick up; one heartbeat scales with users, not tickets, and is easy to stop; attention limits (one unasked offer per day, working hours only, back off after no reply) and an offer log stop spam.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What does watch mode add? | The agent reads all channel messages and chooses when to speak, saying `[quiet]` otherwise |
| Where do goals live? | One markdown file per goal in user memory, with status, criteria, state and next step |
| Why one heartbeat? | It advances every goal in one run, instead of one schedule per goal |
| What is dreaming? | A nightly merge of buffered notes into long-term memory files |
| What does the buffer keep apart? | What the user said vs what the agent inferred |

## Sources and changes

- **From the article:** the six patterns, file names, the attention limits and the open questions.
- **Added by me:** the mapping table, the ServiceNow framing, the interview line and question.

---

[Agents](../README.md) · [Home](../../../README.md)
