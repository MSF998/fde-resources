# Taking an agent to production: seven questions to answer before you build

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

EricaAgent works as a demo but is stuck before production on Bedrock AgentCore, and my ServiceNow ticket agents at Accenture face the same serving problems this post lists: a long run cut off by a restart, a second message arriving while the first is still running, a ticket waiting days for approval, and credentials that must never sit where the agent can leak them. The seven questions are a checklist I can run against EricaAgent and AgentCore part by part (runtime, memory, gateway, identity), and they are the exact shape of the "how would you take this agent to production?" question in FDE interviews.

**Source:** [Everything you need to take an agent to production](https://www.langchain.com/blog/everything-you-need-to-take-an-agent-to-production), Ishaan Lal, LangChain blog, 23 December 2026. Read from a stored copy dated 24 December 2026; the article body was complete. Picked for the daily AI engineering reading list, 25 December 2026.

**Read first:** [durable execution for agents](../04-keep-it-alive/03-durable-execution-for-agents.md), [persistent agent patterns](../05-memory/07-persistent-agent-patterns.md), [sessions and conversation state](../05-memory/08-sessions-and-conversation-state.md), [production agent primitives](./12-production-agent-primitives.md)

*Question this note answers: what infrastructure does a long-running, stateful, multi-user agent need before real users touch it?*

## The idea in one paragraph

Building a capable agent locally is now easy and deploying it can be one command. The hard part is **serving** it: production agents are **long-running** (minutes or hours), **stateful** (they remember), **multi-user** (many people at once, each with their own context) and **act on live systems** with real credentials. The post asks seven questions, and each answer is a piece of infrastructure. It ends by pitching LangSmith Managed Agents as a runtime that provides most of it, but the questions stand on their own.

## The seven questions

| # | Question | What it calls for |
| --- | --- | --- |
| 1 | How do people and systems reach the agent? | One **adapter** per source (Slack, API, alerts, schedules) in front of a small API server. The server records where each conversation started so the reply goes back there. The agent itself sees only message, sender and conversation |
| 2 | What happens when a run is long or fails halfway? | **Queue and workers**: the server queues the message (Redis or SQS) and replies at once; workers do the work. **Checkpoint** progress to a database so another worker can resume after a crash. A run **waiting for approval** saves state, frees its worker and re-enters the queue when approval arrives. Every run gets a **run ID** with stored progress events so a client can reconnect. Every step must be **idempotent**, because a crash after an action but before the save runs it again |
| 3 | What happens when many people use it at once? | **One run per conversation** (conversations run in parallel, but never two runs on one history). A **follow-up policy** for a message that arrives mid-run: queue it, restart the run, or reject it. **Live users before background jobs** when capacity is short |
| 4 | What should it remember, and for whom? | **Short-term history** in a database, often beside the checkpoints. **Long-term memory** in a database, files or a vector store, split into **agent memory** (shared facts) and **user memory** (keyed by user ID). A scheduled clean-up job ("dreaming") merges and prunes it, and rules say what must never be stored, like passwords or customer records |
| 5 | Whose permissions does it use, and where do credentials live? | **Verified identity** (API keys, Okta or Auth0 tokens, Slack user matched to an account). Act **as the user** with stored, refreshed OAuth tokens, or **as the agent** with its own service account for shared resources, never one person's credentials for another. Keys live in a secrets manager and are attached outside the agent by a **tool gateway** that works out whose request it is, fetches the right credential and forwards the call |
| 6 | What can it run, and what needs a human? | **Sandboxes** (containers or light VMs, capped network and resources) for code. **Human approval** for sensitive tools. **Middleware** around the agent for policy in code, such as redacting personal data before the model sees it or capping model calls per request |
| 7 | How will you see what it did and improve it? | **Trace every run** (inputs, model and tool calls, outputs, timing, cost) with alerts on errors, slowdowns and cost spikes. **Online evals** grade live conversations; **offline evals** turn failed conversations into regression tests run before each change. Set these up before the first user |

The post's point about question 7: the first six are decisions you make before launch, and tracing and evals are how you check them.

## Mapping it to what I use

| Question | Bedrock AgentCore part | ServiceNow ticket agent example |
| --- | --- | --- |
| 1. Reaching it | Runtime endpoint behind your own adapters | ServiceNow webhook and a Teams or Slack adapter share one agent |
| 2. Long runs | Runtime sessions; your own queue if runs outlive a session | A resolution run waits days for a change approval without holding a worker |
| 3. Concurrency | One session per conversation | A user adds a comment to the ticket mid-run: queue or restart? |
| 4. Memory | AgentCore Memory (short-term events, long-term strategies) | Shared "known fixes" memory vs one engineer's preferences |
| 5. Credentials | AgentCore Identity and Gateway | The agent updates a ticket as the requesting engineer, not with a shared admin account |
| 6. Execution | Code interpreter sandbox | Closing or reassigning a priority-1 ticket needs a human yes |
| 7. Seeing it | AgentCore observability, plus your own evals | Every failed triage becomes a test case |

The table is my mapping, not the article's; the article only discusses LangSmith.

## Limits of the evidence

- It is a vendor post: the questions are sound, but the closing section sells LangSmith Managed Agents (Agent Server, Deep Agents harness, LangSmith Plus free until 31 December 2026).
- It gives no numbers, failure rates or case studies; it is a checklist, not a study.
- Restarting a run on a follow-up needs the agent to stop cleanly mid-task, including tool calls already in flight, and the post doesn't say how.

## What this means for an FDE

- When a client says "the agent works, now ship it", walk these seven questions. Each "we haven't decided" is an incident waiting to happen.
- Split intake from work early. A synchronous request that runs a 20-minute agent fails at the first restart or timeout.
- Make tool calls idempotent before adding retries or checkpoints, or resume will double-post comments and double-close tickets.
- Keep credentials out of the agent's context and sandbox entirely. A prompt injection can't leak a key the model never saw.
- Decide the follow-up policy with the client: it is a product choice (responsive vs simple), not just a technical one.

**Interview line:** "I separate receiving a message from doing the work: an API server queues it and replies, workers run the agent with a checkpoint after every step, and steps are idempotent so a resumed run doesn't repeat side effects. One run per conversation, a clear policy for mid-run messages, memory split into shared and per-user, credentials attached by a gateway outside the agent, sandboxes and approvals for risky actions, and tracing plus evals from day one."

## Interview question

*Your ServiceNow agent works in a demo. The client wants it live for 2,000 support engineers next month. What do you build?*

Answer outline: adapters for ServiceNow webhooks and chat feeding one API server; a queue and workers with checkpoints and idempotent ticket updates; one run per ticket conversation with a queue-on-follow-up policy; per-user and shared memory with rules against storing personal data; OAuth as the engineer through a tool gateway, never a shared admin key; approval for closing high-priority tickets; tracing, alerts, and failed tickets turned into offline eval cases before the first change.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Four traits that make production agents hard to serve? | Long-running, stateful, multi-user, act on live systems |
| Why a queue and workers? | The server replies at once and a crash doesn't lose the run |
| Why idempotent steps? | A crash after an action but before the checkpoint repeats the action |
| How does a run wait days for approval cheaply? | Save state, free the worker, requeue when approval arrives |
| Why one run per conversation? | Two runs on one history overwrite each other |
| Two kinds of long-term memory? | Agent memory (shared) and user memory (keyed by user ID) |
| What does a tool gateway do? | Works out whose request it is, fetches that credential and attaches it outside the agent |
| Online vs offline evals? | Online grades live traffic; offline replays failures before each change |

## Sources

- [Everything you need to take an agent to production](https://www.langchain.com/blog/everything-you-need-to-take-an-agent-to-production), LangChain blog, 23 December 2026, stored copy retrieved 24 December 2026. The seven questions and their answers are from the post; the AgentCore and ServiceNow mapping is my own.
