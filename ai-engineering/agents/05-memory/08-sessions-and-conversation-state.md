# Sessions and conversation state: where the chat history lives

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**You are here:** a deep dive in stage 5 of 8 in the [agents flow](../README.md#the-flow). Before this: [persistent agent patterns](./07-persistent-agent-patterns.md). Next: [user preferences and long-term memory](./09-user-preferences-and-long-term-memory.md).

*Question this note answers: an LLM forgets everything between calls, so who remembers the conversation, where, and how does each new request find it?*

## Why it matters to me

My ServiceNow ticket platform already has a natural conversation key: the ticket. When the bot answers a follow-up on INC0012345, it must load that ticket's earlier turns, not someone else's, and not resend 80 turns every time. EricaAgent on AgentCore has the same problem with a `sessionId` and an `actorId`. If I can say exactly where the state lives (client, my database, the provider, or a LangGraph checkpointer) and what each choice costs, I can answer the FDE question "how does your bot remember the conversation?" without hand-waving, and I can pick the right option for a hospital client who may forbid the provider from storing anything.

**Read first:** [Agent memory](./01-agent-memory.md) (eviction, summarization, external storage), [making agents robust](../04-keep-it-alive/01-making-agents-robust.md#checkpoint-and-resume) (checkpoints, idempotency), [sessions, cookies and CSRF](../../../system-design/auth/01-sessions-cookies-and-csrf.md) (the web meaning of "session", which is a different thing).

**Sources:** [OpenAI conversation state guide](https://developers.openai.com/api/docs/guides/conversation-state), [OpenAI Assistants migration guide](https://developers.openai.com/api/docs/assistants/migration), [LangGraph persistence](https://docs.langchain.com/oss/python/langgraph/persistence), [LangSmith double texting](https://docs.langchain.com/langsmith/double-texting), [Claude prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching), [AgentCore Memory organization](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-organization.html). Read 23 December 2026.

```mermaid
flowchart LR
    A[Words: session, conversation, thread, turn] --> B[Where state can live]
    B --> C[What one turn does]
    C --> D[Keeping history small]
    D --> E[Two requests on one conversation]
```

## 1. The words

The model API is stateless. Every call sends everything the model should see. "Session" is a word your application invents on top. Teams use the same words for different things, so fix them at the start of a design.

| Word | What it usually means | Lifetime | Example key |
| --- | --- | --- | --- |
| **Turn** | One user message and the reply to it (which may involve several model calls and tool calls) | Seconds | `turn_id`, or the message's `seq` |
| **Request** | One HTTP call to your API. One turn is usually one request | Seconds | `request_id` (also used as the idempotency key) |
| **LLM call** | One call to the model provider. An agent turn can make ten of them | Seconds | Provider's response id, e.g. `resp_...` |
| **Conversation / thread** | An ordered list of turns that the user sees as one chat. Survives logouts and device changes | Days to years | `conversation_id`, LangGraph `thread_id` |
| **Session** | Overloaded. Either a conversation (Langfuse, AgentCore) or one sitting of activity (analytics: ends after 30 minutes idle) or a login (web auth cookie) | Minutes to hours | `session_id` |
| **User / actor** | Who the state belongs to. Preferences and long-term memory hang off this, not off the conversation | Account lifetime | `user_id`, AgentCore `actorId` |
| **Tenant** | The customer organisation in a B2B product. Every row carries it | Contract lifetime | `tenant_id` |

Rule I follow: **conversation state belongs to the conversation, preferences belong to the user, and the web login session is only for auth.** Mixing them is how one user's preferences end up in a shared support thread.

## 2. Where the state can live

| Option | How it works | Good | Bad | Use when |
| --- | --- | --- | --- | --- |
| **Client holds it** | The browser or app keeps the messages and sends the whole list each time | Server stays trivial, nothing to store | Client can edit history (prompt injection by forging an assistant turn), payload grows every turn, lost when the tab closes, no cross-device | Demos, single-page tools, offline apps |
| **Your server, your database** | Server stores messages keyed by `conversation_id`, rebuilds the prompt each turn | You own retention, deletion, audit, model choice; can switch providers | You build storage, trimming, concurrency control | Almost every production app, and anything regulated |
| **Provider stores it** | OpenAI Responses API: pass `previous_response_id`, or create a Conversation object and pass its id | Less code, the provider replays reasoning items for you | Lock-in, provider holds user data, and you still pay for every earlier input token | Prototypes, or when the provider's retention terms are acceptable |
| **Framework checkpointer** | LangGraph saves the whole graph state after each step under a `thread_id` (`PostgresSaver` in production) | Resume after a crash, human-in-the-loop pauses, time travel | Stores far more than messages (tool state, intermediate values); checkpoints pile up | Agents with multi-step graphs and interrupts |
| **Managed agent memory** | AgentCore Memory: `CreateEvent` with `sessionId` and `actorId` for short-term; strategies extract long-term records | AWS manages it, IAM controls access | Another service and its limits to learn | EricaAgent and other AgentCore agents |

Facts worth quoting from the docs:

- OpenAI: "each text generation request is independent and stateless." Response objects are kept **30 days by default**; Conversation objects are **not** subject to that 30-day limit. `store: false` turns storage off. With `previous_response_id`, "all previous input tokens for responses in the chain are billed as input tokens." Provider-side state saves code, not money.
- OpenAI's older Assistants API (threads, runs) was shut down on **26 August 2026**; the migration path is the Responses and Conversations APIs. Any tutorial that builds on Assistants threads is out of date.
- Anthropic's Messages API keeps no conversation. You send the history every call and use prompt caching so the repeated prefix is cheap.
- LangGraph: a checkpointer is thread-scoped short-term state; a Store is cross-thread long-term memory. "Most applications use both." Keep `thread_id` under 255 characters for `PostgresSaver`, and prune old checkpoints, because they grow latency and storage.

**My default:** my own database is the source of truth for messages, even when I also use a checkpointer or provider state. Then deletion, audit and a model switch are all things I control.

## 3. What one turn does

```mermaid
sequenceDiagram
    participant C as Client
    participant API as Stateless API pod
    participant R as Redis (hot)
    participant DB as Postgres (truth)
    participant L as LLM
    C->>API: POST /conversations/{id}/messages + Idempotency-Key
    API->>R: lock conversation (SET NX, 60 s)
    API->>R: seen this Idempotency-Key? (return stored reply if yes)
    API->>R: load summary + last N messages (miss: read DB)
    API->>L: system + tools + profile + summary + recent + new message
    L-->>API: stream reply
    API-->>C: stream tokens (SSE)
    API->>DB: insert user + assistant messages in one transaction
    API->>R: append to hot list, store reply under Idempotency-Key, unlock
    API->>API: publish "turn completed" event (summariser, memory, cost)
```

Three ids travel with the turn: `conversation_id` (which history), `request_id` (this attempt, for idempotency and logs) and `trace_id` (to find every span later; see [tracking every LLM request](../../observability/tracking-every-llm-request.md)).

## 4. Keeping the history small

The history grows every turn, and every turn resends it. Pick a policy per product, not per call.

| Policy | How | Keeps prompt caching? | Risk |
| --- | --- | --- | --- |
| Last N messages | Send only the last 10 to 20 messages | Breaks the cache each time the window slides | Loses early facts (the patient's allergy in turn 2) |
| Token budget | Drop oldest until under, say, 8,000 tokens | Same | Same |
| Rolling summary | A background job summarises everything older than the last N into one stored summary, refreshed every K turns | Good if the summary is updated rarely and sits before the recent messages | Lossy; needs a task-specific summary prompt that keeps ids, numbers, decisions |
| Server compaction | Claude compaction, OpenAI `context_management` / `/responses/compact` do it for you | Provider-managed | Less control over what is kept |
| External memory | Facts go to a store and come back by retrieval ([next note](./09-user-preferences-and-long-term-memory.md)) | Yes, the prefix stays stable | Needs a retrieval step |

Layout that keeps the cache warm: put what rarely changes first (tools, system prompt), then the user profile, then the conversation summary, then the recent messages, then the new message. Anthropic builds cache prefixes in the order tools, system, messages, and a change at one level invalidates that level and everything after it. Editing an early message (for example to redact it) throws away the cache for the whole conversation.

## 5. Two requests on the same conversation

Users double-click, retry on a flaky network and type a second message while the first is still streaming. Without a rule, two pods read the same history, both answer, and both write `seq = 41`.

| Strategy | What happens to the second message | Where I've seen it |
| --- | --- | --- |
| **Reject** | 409 "still answering", client waits | Simple APIs |
| **Enqueue** | Runs after the first finishes | LangSmith Agent Server's default |
| **Interrupt** | Stops the first run, keeps its last checkpoint, starts again with the new input | Chat UIs where a correction should win |
| **Rollback** | Stops the first run and discards it entirely | When the first input was a mistake |

Mechanics underneath any of them:

- **Per-conversation lock** in Redis (`SET lock:{conversation_id} {request_id} NX EX 60`) or a queue partitioned by `conversation_id` so one worker owns a conversation at a time.
- **Optimistic concurrency** in the database: a `version` column on the conversation, `UPDATE ... WHERE version = :seen`, and a unique `(conversation_id, seq)` key (or sequence numbers handed out by that same update) so a duplicate write fails loudly instead of forking history.
- **Idempotency key** per user message: the client generates it once and resends it on retry. The server stores the finished reply under that key, so a retry returns the same answer and is billed once.

## How it maps to my work

| My system | Conversation key | User key | Where state should live |
| --- | --- | --- | --- |
| ServiceNow ticket assistant | Ticket `sys_id` (one conversation per ticket, shared by everyone on it) | The engineer's ServiceNow user | My Postgres; the ticket's own work notes stay the record of truth for humans |
| EricaAgent (AgentCore) | AgentCore `sessionId` | `actorId` | AgentCore Memory events, with my own copy if audit needs it |
| Hospital FDE client | Encounter or chat id | Clinician id, never the patient as "user" | Client's own database in their region; provider storage off (`store: false` or a stateless API) |

**Interview line:** "The model is stateless, so the app owns state. I keep messages in my own database keyed by conversation id, with a hot copy in Redis, rebuild a cache-friendly prompt each turn from a stable prefix plus a rolling summary plus recent messages, and protect each conversation with a lock and an idempotency key so retries and double-sends don't fork the history."

## Interview question

*Your chatbot works in the demo. In production, users report that sometimes the bot answers the same question twice and the history shows duplicate messages. What is happening and how do you fix it?*

Answer outline: client retries or double-sends reach two stateless pods; both load the same history and both write. Fix with a client-generated idempotency key stored with the reply, a per-conversation lock or single-writer queue, and a unique `(conversation_id, seq)` constraint; choose reject, enqueue or interrupt for a genuine second message.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Does the model remember the last call? | No. Every call carries the whole context |
| Session vs conversation? | Pin it down per design; I use conversation for chat history and user for preferences |
| Does `previous_response_id` save tokens? | No. Earlier input tokens are still billed; it saves code |
| How long does OpenAI keep response objects? | 30 days by default, unless `store: false` |
| Checkpointer vs store in LangGraph? | Checkpointer: per thread, short term. Store: across threads, long term |
| What breaks prompt caching in a chat? | Changing anything early: system prompt, profile block, an old message, a sliding window |
| How do you stop duplicate replies? | Idempotency key, per-conversation lock, unique sequence number |

## Sources and changes

- **From the sources:** OpenAI's three ways to manage state, the 30-day retention and billing quotes, the Assistants shutdown date, LangGraph's checkpointer vs store split and the 255-character note, the four double-texting strategies, the Claude cache prefix order, AgentCore's `sessionId` and `actorId`.
- **Added by me:** the vocabulary table, the options table and its "use when" column, the turn sequence, the history policy table, the lock and idempotency mechanics, the mapping to my work, the interview line and question.

---

[Agents](../README.md) · [Home](../../../README.md)
