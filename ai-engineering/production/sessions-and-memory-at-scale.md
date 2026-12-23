# Sessions and memory at scale: a worked design for 1 million users

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

*Question this note answers: how does a chat assistant track every request and keep each user's history and preferences when it has a million users, many servers and several model providers?*

## Why it matters to me

This is the system design round I am most likely to get as an FDE: "design ChatGPT-style memory" or "your POC works for 20 users; take it to a whole company". My ServiceNow platform is the same shape with tickets as conversations, and a hospital client is the same shape with stricter rules. This note puts the earlier notes together with numbers, a schema and the trade-offs, so I can draw it on a whiteboard in 40 minutes and defend each box.

**Read first:**
- [Sessions and conversation state](../agents/05-memory/08-sessions-and-conversation-state.md) and [user preferences and long-term memory](../agents/05-memory/09-user-preferences-and-long-term-memory.md) (phase 3)
- [Tracking every LLM request](../observability/tracking-every-llm-request.md)
- [Personal data, retention and deletion](../safety/personal-data-retention-and-deletion.md) *prerequisite*
- System design background: [scaling and load balancing](../../system-design/03-scaling-and-load-balancing.md) (stateless servers, sticky sessions), [scaling databases](../../system-design/05-scaling-databases.md) (partitioning), [caching](../../system-design/06-caching.md), [queues and streams](../../system-design/07-queues-and-streams.md)

**Sources:** [OpenAI conversation state](https://developers.openai.com/api/docs/guides/conversation-state), [OpenAI prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching), [Claude prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching), [LangGraph persistence](https://docs.langchain.com/oss/python/langgraph/persistence), [LangSmith double texting](https://docs.langchain.com/langsmith/double-texting), [DynamoDB constraints](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Constraints.html) and [partition key design](https://docs.amazonaws.cn/en_us/amazondynamodb/latest/developerguide/bp-partition-key-design.html), [Mem0 paper](https://arxiv.org/abs/2504.19413). Read 23 December 2026. The traffic numbers below are my assumptions for practice, not from a source.

```mermaid
flowchart LR
    A[Requirements and numbers] --> B[Architecture]
    B --> C[Schema]
    C --> D[Scaling concerns]
    D --> E[Failures and degradation]
    E --> F[Interview questions]
```

## 1. Requirements and back-of-envelope numbers

**Functional:** multi-turn chat with history across devices; per-user preferences and long-term memory; every request traceable with cost; users can view and delete history and memories; B2B tenants are isolated.

**Non-functional:** time to first token under 1.5 s at p95 (excluding the model's own time is not allowed; users feel all of it); no lost or duplicated messages; survives a provider outage in degraded form.

| Assumption | Value |
| --- | --- |
| Registered users | 1,000,000 |
| Daily active (20%) | 200,000 |
| Conversations per active user per day | 3 |
| Turns per conversation | 6 |
| **Turns per day** | 200k × 3 × 6 = **3.6 M** |
| Average turns per second | 3.6 M ÷ 86,400 ≈ **42/s** |
| Peak (5x, business hours) | ≈ **210 turns/s** |
| LLM calls per turn (tools add some) | 1.4 → ≈ **5 M calls/day, ~290/s peak** |
| Concurrent model streams at peak (3 s each) | ≈ 870 open connections to providers |

| Storage | Working | Size |
| --- | --- | --- |
| Messages | 3 rows per turn (user, tool, assistant), ~4 KB per turn with indexes | 3.6 M × 4 KB ≈ **14 GB/day, ~5 TB/year** |
| Hot history in Redis | ~600k conversations/day × (last 20 messages + summary ≈ 22 KB), 24 h TTL | ≈ **13 GB** |
| Profiles | 1 M × 2 KB | ≈ **2 GB** |
| Memory items | 1 M users × 40 items = 40 M items; 1,024-dim float32 embedding 4 KB + 0.5 KB text | ≈ **180 GB** (≈ 60 GB with int8 vectors) |
| Trace metadata | 5 M spans × 1 KB | ≈ 5 GB/day |
| Trace content | 5 M × ~22 KB context; 100% vs 10% sample | 110 GB/day vs **11 GB/day** |

| Model cost (illustrative prices: $3 per million input tokens, $15 per million output, cache reads at 0.1x; check the current price page) | Per day |
| --- | --- |
| Input: 5 M calls × 5,600 tokens = 28 B tokens; 40% uncached at $3/M | ≈ $33,600 |
| Cached input: 60% at $0.30/M | ≈ $5,000 |
| Output: 5 M × 350 = 1.75 B tokens at $15/M | ≈ $26,000 |
| **Total** | **≈ $65k/day, ≈ $0.32 per daily active user** |

What the numbers say: **the model is almost all of the cost and almost all of the latency.** Message storage, Redis and Postgres are rounding errors next to it. So the design effort goes into keeping the prompt small and cacheable, and into handling 870 slow concurrent streams, not into exotic databases. Also, 28 B input tokens a day is about 20 M tokens per minute on average and roughly 100 M at peak, far above a default provider quota: plan for raised limits, provisioned throughput or several providers and regions.

## 2. Architecture

```mermaid
flowchart TB
    U[Web / mobile client] -->|HTTPS, SSE stream| G[API gateway<br/>auth, request_id, rate limit per user and tenant]
    G --> A[Chat API pods<br/>stateless, async, autoscale on open streams]
    A <--> R[(Redis cluster<br/>hot history, locks, idempotency, profile cache, rate limits)]
    A <--> P[(Postgres<br/>conversations, messages, profiles)]
    A <--> V[(Memory index<br/>pgvector or OpenSearch, filtered by user)]
    A --> LG[LLM gateway<br/>routing, retries, fallbacks, price table]
    LG --> M1[Provider A]
    LG --> M2[Provider B / Bedrock]
    A -->|turn.completed| Q[[Queue / stream<br/>partitioned by conversation_id]]
    Q --> W1[Summariser worker]
    Q --> W2[Memory extractor worker]
    Q --> W3[Cost ledger and analytics]
    W1 --> P
    W2 --> V
    W2 --> P
    A -. OTel spans .-> O[Collector: redact, sample] --> T[(Trace store<br/>Langfuse / ClickHouse)]
```

How one turn flows (the detailed sequence is in [sessions and conversation state](../agents/05-memory/08-sessions-and-conversation-state.md#3-what-one-turn-does)):

1. Gateway authenticates, sets `request_id`, applies a token-bucket limit per user and per tenant.
2. A pod takes the conversation lock and checks the `Idempotency-Key`.
3. It loads, in parallel: profile (Redis), summary and last N messages (Redis, Postgres on a miss), top-k memories (vector index filtered by tenant and user).
4. It builds the prompt in cache order: tools and system prompt, profile, summary, recent messages, retrieved memories, new message.
5. The LLM gateway picks the model, streams the reply, retries or falls back, and returns usage.
6. The pod writes the user and assistant messages in one transaction, updates Redis, stores the reply under the idempotency key, releases the lock and publishes `turn.completed`.
7. Workers update the rolling summary every K turns, extract memories with the add, update, delete or ignore step, and write the cost ledger.

## 3. Schema (Postgres)

```sql
-- One row per chat
CREATE TABLE conversations (
  conversation_id  uuid PRIMARY KEY,
  tenant_id        uuid NOT NULL,
  user_id          uuid NOT NULL,
  title            text,
  summary          text,            -- rolling summary of messages up to summary_upto_seq
  summary_upto_seq int  NOT NULL DEFAULT 0,
  last_seq         int  NOT NULL DEFAULT 0,
  version          int  NOT NULL DEFAULT 0,   -- optimistic concurrency
  created_at       timestamptz NOT NULL DEFAULT now(),
  updated_at       timestamptz NOT NULL DEFAULT now(),
  deleted_at       timestamptz
);
CREATE INDEX ON conversations (tenant_id, user_id, updated_at DESC);  -- "my chats" list

-- Every message, partitioned by month so retention is DROP PARTITION, not DELETE
CREATE TABLE messages (
  conversation_id uuid NOT NULL,
  seq             int  NOT NULL,
  tenant_id       uuid NOT NULL,
  role            text NOT NULL CHECK (role IN ('user','assistant','tool','system')),
  content         jsonb NOT NULL,          -- text, tool calls, citations
  request_id      uuid,                    -- idempotency key of the user turn
  trace_id        text,
  model           text,
  input_tokens    int, cached_tokens int, output_tokens int,
  cost_usd        numeric(12,6),
  created_at      timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (conversation_id, seq, created_at)
) PARTITION BY RANGE (created_at);
CREATE UNIQUE INDEX ON messages (conversation_id, request_id, role, created_at) WHERE request_id IS NOT NULL;
-- A partitioned table's unique keys must include created_at, so (conversation_id, seq) alone can't be
-- enforced here. Hand out seq numbers in the same transaction instead:
--   UPDATE conversations SET last_seq = last_seq + 2, version = version + 1
--   WHERE conversation_id = $1 AND version = $2 RETURNING last_seq;
-- Zero rows updated means another request got there first: reload and retry, or reject.

-- Structured preferences: always loaded
CREATE TABLE user_profiles (
  user_id    uuid PRIMARY KEY,
  tenant_id  uuid NOT NULL,
  prefs      jsonb NOT NULL DEFAULT '{}',   -- {"language":"en","answer_style":"bullets"}
  version    int  NOT NULL DEFAULT 0,
  updated_at timestamptz NOT NULL DEFAULT now()
);

-- Free-text memories: retrieved per request
CREATE TABLE memories (
  memory_id      uuid PRIMARY KEY,
  tenant_id      uuid NOT NULL,
  user_id        uuid NOT NULL,
  text           text NOT NULL,
  embedding      vector(1024),
  source         text NOT NULL CHECK (source IN ('stated','inferred')),
  from_message   uuid,                     -- provenance
  created_at     timestamptz NOT NULL DEFAULT now(),
  last_used_at   timestamptz,
  deleted_at     timestamptz              -- tombstone; a job hard-deletes within 24 h
);
CREATE INDEX ON memories (tenant_id, user_id) WHERE deleted_at IS NULL;
-- Row-level security on every table: tenant_id = current_setting('app.tenant_id')::uuid
```

A design point that is easy to miss: **each user has only about 40 memories.** Filter by `(tenant_id, user_id)` with the B-tree index and compute cosine similarity over those 40 rows exactly. That beats a global approximate (HNSW) index over 40 M vectors: it is exact, it can't leak across users, and deletion is immediate. A global ANN index only pays off for shared knowledge (the RAG corpus), not for per-user memory.

**DynamoDB version** (if the client is all-in on AWS, like EricaAgent):

| Table | Partition key | Sort key | Notes |
| --- | --- | --- | --- |
| `Conversations` | `USER#<tenant>#<user>` | `CONV#<updated_at>#<conversation_id>` | Lists a user's chats newest first |
| `Messages` | `CONV#<conversation_id>` | `SEQ#<000041>` | One item per message; `expires_at` attribute for TTL deletion |
| `Profiles` | `USER#<tenant>#<user>` | `PROFILE` | |

Limits to respect: an item is at most **400 KB**, so never store a whole conversation in one item; a partition serves about **3,000 read units and 1,000 write units per second**, which no single conversation comes near, but a design keyed only by tenant would. TTL deletes happen in the background, not at the exact second.

## 4. Scaling concerns

| Concern | Decision and why |
| --- | --- |
| **Stateless servers vs sticky sessions** | API pods keep nothing between requests; all state is in Redis and Postgres. Any pod can serve any turn, so deploys, autoscaling and pod crashes don't lose chats. Sticky routing is only a latency optimisation (e.g. hash `conversation_id` to a pod with a local cache) and must never be needed for correctness. WebSocket connections are sticky by nature, so keep the socket layer thin and the state outside it |
| **What to autoscale on** | Open streams or in-flight LLM calls, not CPU. Pods mostly wait on the model; use async I/O so one pod holds hundreds of streams |
| **Hot state** | Redis list per conversation (`LPUSH` + `LTRIM` to 20) with a 24 h TTL; Postgres is the truth. A Redis loss means slower reads, not lost data |
| **Partitioning** | Messages: by time (monthly partitions) for retention, with `conversation_id` in every key. Tenants: shared tables with row-level security for most, a separate database or region for big or regulated tenants. The queue: partition by `conversation_id` so one worker sees a conversation's events in order |
| **Concurrency on one conversation** | Redis lock plus `version` check plus unique `(conversation_id, seq)`. Choose reject, enqueue (LangSmith's default) or interrupt for a second message while one is streaming |
| **Idempotency** | Client sends `Idempotency-Key` per user message; server stores the finished reply under it for 24 h; a retry returns it without a second LLM call or charge |
| **Prompt caching** | Stable prefix first; per-user and per-turn content last. Anthropic caches live 5 minutes by default (1 hour at a higher write price) and are isolated per organisation and workspace. OpenAI routes by a hash of the prefix plus `prompt_cache_key`; above about 15 requests per minute for one prefix and key, traffic can overflow and miss, so spread busy prefixes across several keys with a stable mapping |
| **Provider limits** | ~100 M tokens per minute at peak: raised quotas, provisioned throughput, several regions and providers behind the LLM gateway, and a per-tenant token budget so one customer can't starve the rest |
| **Provider-side state** | Not the source of truth. `store: false` (or a stateless API) where the client forbids provider retention. Using `previous_response_id` doesn't cut cost, since the earlier input tokens are still billed |
| **Long conversations** | Rolling summary every K turns by a worker, plus memory items; the request path never waits for summarisation |
| **History list and search** | "My chats" from the `conversations` index; full-text search over titles and summaries in OpenSearch, filtered by tenant and user |

## 5. Failures and graceful degradation

| What fails | What the user sees | How |
| --- | --- | --- |
| Primary model provider | Slightly different model, maybe slower | LLM gateway falls back to a second provider or region |
| Redis | Slower first token | Read history and profile from Postgres; locks fall back to the `version` check |
| Memory index | Answer without long-term memories | Skip retrieval after a short timeout; log it |
| Summariser backlog | Longer prompts, higher cost | Cap recent messages by tokens until the worker catches up |
| Trace backend | Nothing | Async exporter drops or buffers spans; never blocks the reply |
| Pod dies mid-stream | Client reconnects and retries with the same idempotency key | Lock expires (60 s); the retry either gets the stored reply or re-runs once |

## 6. How it maps to my work

- **ServiceNow ticket AI:** the ticket is the conversation (`sys_id`), shared by several engineers; preferences belong to each engineer and to the assignment group. Volume is lower than this design, so a single Postgres with Redis is enough; the interesting parts are idempotency (ServiceNow webhooks retry) and tracing per ticket.
- **EricaAgent:** AgentCore Memory replaces my `messages` and `memories` tables (`sessionId`, `actorId`, built-in preference strategy); I still need idempotency, cost per request and deletion across the copies AgentCore doesn't own (traces, logs).
- **Healthcare FDE lane:** a silo per hospital, region-locked, provider retention off, content tracing redacted, memory limited to clinician preferences, and the deletion job from the [personal data note](../safety/personal-data-retention-and-deletion.md).

## 7. FDE interview questions

**1. "Walk me through what happens between a user pressing Send and seeing the first token, for a returning user in a long conversation."**
Gateway auth and rate limit, lock and idempotency check, parallel loads (profile, summary plus last N, top-k memories), cache-ordered prompt, LLM gateway stream, then persist, release lock, publish event. Name the ids: request, trace, conversation, user, tenant.

**2. "Why not just use the provider's conversation feature and skip your own database?"**
Lock-in, retention and deletion you don't control, no cross-provider fallback, harder audit; and it doesn't cut token cost because earlier input is still billed. Fine for a prototype; in production keep your own store as the truth.

**3. "A user says 'forget that I'm diabetic'. What exactly happens, and how do you prove it?"**
Explicit forget handled immediately: delete the memory item and its embedding, profile fields derived from it, cached profile, and summaries mentioning it (regenerate); traces and logs per their redaction and retention; record erasure confirmed per store; an eval that asks about it in a new conversation.

**4. "Two hundred tenants share the system. How do you guarantee tenant A never sees tenant B's memories, including through caches and traces?"**
Tenant from the token; row-level security; vector search filtered in the query; namespaced cache keys with separators; provider caches are per organisation anyway; trace access control; a CI leakage eval; silos for regulated tenants.

**5. "Your bill doubled with 10% more traffic. Where do you look?"**
Input tokens per request (history growth, retrieval size), calls per turn (agent loops), cache hit rate (a prompt change broke the prefix), model mix (fallbacks), retries without idempotency. All visible in traces.

**6. "Do you need sticky sessions?"**
No for correctness, because servers are stateless; maybe for latency (local cache) or for WebSockets. State lives in Redis and Postgres, so any pod can serve any turn.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What dominates cost and latency? | The model calls, not storage |
| How big is per-user memory? | Tens of items, so filter by user and score exactly |
| Why monthly partitions for messages? | Retention becomes dropping a partition |
| What do you autoscale chat pods on? | Open streams or in-flight LLM calls |
| What protects against duplicate turns? | Idempotency key, lock, unique sequence number |
| What makes prompt caching work in chat? | A stable prefix; per-turn content last |

## Sources and changes

- **From the sources:** OpenAI's retention and billing facts and caching overflow note, Claude's cache lifetimes and isolation, LangGraph's checkpointer guidance, the double-texting strategies, DynamoDB's 400 KB item and per-partition limits, Mem0's update operations.
- **Added by me:** all traffic and size assumptions and the arithmetic, the architecture, the schema, the exact-scan memory point, the scaling and failure tables, the mapping to my work and the interview questions.

---

[Production](./README.md) · [Home](../../README.md)
