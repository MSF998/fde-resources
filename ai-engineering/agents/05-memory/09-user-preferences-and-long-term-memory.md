# User preferences and long-term memory: how an app remembers a person

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**You are here:** a deep dive in stage 5 of 8 in the [agents flow](../README.md#the-flow). Before this: [sessions and conversation state](./08-sessions-and-conversation-state.md). Next: [several agents](../06-several-agents/01-multi-agent-systems.md). The scaled-up version is [sessions and memory at scale](../../production/sessions-and-memory-at-scale.md) in phase 6.

*Question this note answers: the user said "always reply in bullet points" last week. How does a new conversation today know that, and what happens when they change their mind?*

## Why it matters to me

On the ServiceNow platform, preferences are real and boring: one assignment group wants Hindi and English summaries, a team lead wants the root cause first, an engineer hates being told to reboot. Today each new ticket starts cold. For EricaAgent, AgentCore Memory already offers a "user preference" strategy, and I should know what it does underneath before I trust it. In a healthcare FDE role the stakes are higher: a stored "fact" about a clinician or patient that the model only guessed, or one that survives a deletion request, is a compliance problem. This note is how I'd design the memory so it helps without guessing or leaking.

**Read first:** [Agent memory](./01-agent-memory.md#memory-types) (memory types), [memory controls](./02-memory-controls.md) (does "forget that" work), [memory vs cached context](./03-memory-vs-cached-context.md), [sessions and conversation state](./08-sessions-and-conversation-state.md).

**Sources:** [OpenAI: Memory and new controls for ChatGPT](https://openai.com/blog/memory-and-new-controls-for-chatgpt), [Claude memory tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool), [LangGraph stores](https://docs.langchain.com/oss/python/langgraph/stores), [AgentCore Memory organization](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory-organization.html) and [built-in strategies](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/long-term-configuring-built-in-strategies.html), [Mem0 paper (arXiv 2504.19413)](https://arxiv.org/abs/2504.19413), [EasyMem paper (arXiv 2612.50633)](https://arxiv.org/abs/2612.50633). Read 23 December 2026; EasyMem added 2 January 2027.

```mermaid
flowchart LR
    A[Two kinds of user memory] --> B[How the big products do it]
    B --> C[Write path: extract, dedupe, update]
    C --> D[Read path: inject into context]
    D --> E[Trust, conflicts and forgetting]
```

## 1. Two kinds of user memory

| | **Profile (structured preferences)** | **Memory items (free-text facts)** |
| --- | --- | --- |
| Example | `{"language": "en", "answer_style": "bullets", "timezone": "Asia/Kolkata"}` | "Works on the payments on-call rotation." "Prefers root cause before fix." |
| Shape | Fixed schema, a few KB per user | Many short notes, grows over time |
| Store | One row per user (Postgres JSONB, DynamoDB item), cached in Redis | Table with text + embedding (pgvector, OpenSearch) or files |
| Read | Always loaded, every request | Retrieved: top-k by similarity to the new message, or all if few |
| Write | Settings screen, or the model calls `set_preference` with a schema | Extraction job after the turn |
| Risk | Schema too rigid | Duplicates, contradictions, guesses stored as facts |

Most products need both. Anything the app's code acts on (language, units, notification channel) belongs in the profile, because code needs a key, not a sentence. Everything else is memory items.

## 2. How the big products do it

| Product or tool | What it does | What to copy |
| --- | --- | --- |
| **ChatGPT** | Two parts: *saved memories* (things you asked it to remember, or it chose to save, visible and deletable in settings) and *reference chat history* (insights drawn from past chats, since 10 April 2025). Temporary chats use no memory. "Deleting a chat doesn't erase its memories; you must delete the memory itself." | Show users what is saved, let them delete one item or everything, give a no-memory mode, and remember that memory is a separate copy from the chat |
| **Claude memory tool** | Client-side: the model asks to `view`, `create`, `str_replace`, `insert`, `delete`, `rename` files under `/memories`, and **your code** runs it against your storage. The docs tell you to block path traversal, cap file size and expire old files | Memory as files the model edits; the `/memories` prefix maps onto a per-user directory or keys you choose |
| **LangGraph Store** | Key-value items under a namespace tuple, e.g. `(user_id, "memories")`, with optional embedding search. `PostgresStore` for production | Namespacing by user. Watch out: a prefix search on `("alice",)` also matches deeper namespaces, so isolation depends on how you build them |
| **AgentCore Memory** | Short-term events per `sessionId` and `actorId`; long-term records extracted by built-in strategies (user preferences, semantic, session summaries, episodic) into namespaces such as `/strategy/{memoryStrategyId}/actor/{actorId}/` | Trailing slash in namespaces "prevents prefix collisions in multi-tenant applications" |
| **Mem0** | Extraction: an LLM reads the new message pair plus a conversation summary and the last 10 messages and proposes facts. Update: for each fact, fetch the 10 most similar existing memories and let the LLM choose **ADD, UPDATE, DELETE or NOOP** | The four-operation update step is the cleanest answer to "how do you avoid duplicates and stale facts". The paper reports 91% lower p95 latency and over 90% token savings than resending full history |

**Counterpoint: a memory product is not automatically better than plain retrieval.** The EasyMem paper ([arXiv 2612.50633](https://arxiv.org/abs/2612.50633), 31 Dec 2026) ran five published memory systems against simple retrieval of raw conversation turns. The memory systems did worse in 39 of 50 comparisons across ten settings and three open-weight model families, including 13 of 15 at the small 1.7B to 4B scale. These systems lean on a strong LLM to rewrite history, plan retrieval and reason, and a small local model can't do all of that well. EasyMem's fix keeps every turn word for word, adds anchors on the human turns, and moves storage, retrieval control and checking into plain code: date alignment, scoping to the right speaker and symbolic checks, with the model doing only a one-token routing choice. End to end with Qwen3-4B it reports 81.3% (LoCoMo) and 74.6% (LongMemEval-S).

What to take from it: before adding Mem0 or a similar extraction layer, measure it against raw-turn retrieval on my own traffic and model size. Keep the original turns as the source of truth, and do dates and "who said it" in code rather than asking the model.

## 3. Write path: extract, dedupe, update

Don't do this on the user's critical path. The reply streams first; memory is written by a worker that consumes the "turn completed" event.

```mermaid
flowchart TD
    A[Turn completed event] --> B{Anything worth keeping?<br/>cheap classifier or rules}
    B -- no --> X[Stop]
    B -- yes --> C[Extract candidate facts<br/>small model, JSON output, mark stated vs inferred]
    C --> D[For each fact: fetch top 10 similar memories for this user]
    D --> E{LLM decides}
    E -->|ADD| F[Insert]
    E -->|UPDATE| G[Rewrite existing, keep history]
    E -->|DELETE| H[Tombstone contradicted fact]
    E -->|NOOP| X
    F & G & H --> I[Invalidate profile cache, log change with source message id]
```

Rules that make it trustworthy:

- **Stated vs inferred.** Store a `source` field. "I'm vegetarian" is stated; "seems to like short answers" is inferred. Only stated facts change behaviour silently. Inferred ones can prompt a question ("Want shorter answers from now on?").
- **Keep provenance.** Each item points to the message it came from, so you can explain it, and delete it when that conversation is deleted if your policy says so.
- **Don't store what you mustn't.** Filter health, money, IDs and other sensitive categories before writing unless the product needs them and the user agreed. See [personal data, retention and deletion](../../safety/personal-data-retention-and-deletion.md).
- **Explicit beats implicit.** "Remember that..." and "forget that..." should be handled immediately and confirmed, not left to the nightly job. [Memory controls](./02-memory-controls.md) shows most agents fail "forget that".
- **Version the profile.** `UPDATE user_profile SET prefs = ..., version = version + 1 WHERE user_id = ... AND version = :seen` so two workers don't overwrite each other.

## 4. Read path: inject into context

Per request, after auth:

1. Load the profile (Redis, then the database on a miss). Tiny, always included.
2. Retrieve memory items: filter by `tenant_id` and `user_id` **in the query**, then top-k (5 to 10) by similarity to the new message. If a user has fewer than about 30 items, just include them all; retrieval adds failure modes.
3. Render them in a fixed block, after the system prompt and before the conversation:

```text
<user_profile>
language: English. Answer style: bullet points, root cause first. Time zone: Asia/Kolkata.
</user_profile>
<user_memories note="background, may be out of date; the user's current message wins">
- (stated, 2026-11-03) On the payments on-call rotation.
- (stated, 2026-12-01) Prefers ServiceNow links, not ticket numbers alone.
</user_memories>
```

- The profile block changes rarely, so it can sit inside the cached prefix. Retrieved memories change per message, so they go after the cache breakpoint, or you accept a cache miss.
- Tell the model the current message overrides memory. Otherwise it argues with the user using last month's preference.
- Use memory only when it changes the answer. Mentioning a remembered fact for no reason reads as surveillance.

## 5. Conflicts, drift and forgetting

| Problem | Fix |
| --- | --- |
| "Prefers pizza" and "now prefers burgers" both stored | Update step with DELETE/UPDATE, or keep both with dates and let the newest win |
| Preference was for one task only ("use bullets for this report") | Extraction prompt keeps scope; don't promote a one-off instruction to a standing rule |
| Memory grows forever | Cap items per user, expire unused ones (`last_used_at`), periodic consolidation job |
| User says "forget my address" | Delete the item, any profile field derived from it, its embedding, and cached copies; confirm. Deleting the chat alone is not enough |
| Shared conversation (a ticket many engineers touch) | Write preferences to the person who said them, never to the shared conversation |

## How it maps to my work

- **ServiceNow:** profile per engineer and per assignment group (language, summary format, escalation contacts); memory items only from stated preferences, with the ticket number as provenance. Group-level preferences need a group admin, not whoever said it last.
- **EricaAgent:** use AgentCore's user-preference strategy with namespace `/strategy/{memoryStrategyId}/actor/{actorId}/`, and check its extractions against my stated-vs-inferred rule in an eval.
- **Healthcare client:** memory keyed to the clinician, never inferred patient facts; sensitive categories off by default; deletion that reaches embeddings and backups.

**Interview line:** "I split user memory into a small structured profile that is always loaded and a set of memory items retrieved per request. A background worker extracts facts after each turn, checks them against similar existing memories and adds, updates, deletes or ignores them, keeping whether the user said it or the model inferred it. Retrieval is always filtered by tenant and user in the query, and 'forget' deletes every copy, embeddings included."

## Interview question

*Design "memory" for a support copilot used by 50,000 agents across 200 client companies. How do you store it, how does it get into the prompt, and how do you make sure company A's memories never show up for company B?*

Answer outline: profile row plus memory items with `tenant_id`, `user_id`, `source`, provenance and embedding; async extraction with the ADD/UPDATE/DELETE/NOOP step; read path loads profile and top-k items filtered by tenant and user inside the database query (row-level security or per-tenant index, never a post-filter); cache the profile; evals for recall and for cross-tenant leakage; deletion and expiry jobs.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Profile vs memory items? | Profile: fixed keys, always loaded. Items: free text, retrieved |
| When is memory written? | After the reply, by a worker, except explicit "remember" or "forget" |
| What are Mem0's four update operations? | ADD, UPDATE, DELETE, NOOP |
| Does a memory product always beat plain retrieval? | No. EasyMem found five memory systems lost to raw-turn retrieval in 39 of 50 comparisons, mostly on small models |
| Does deleting a ChatGPT chat delete its memories? | No. You delete the memory itself |
| Where does the Claude memory tool store data? | In your storage. The model only requests file operations |
| How do you keep tenants apart? | Tenant and user filter in the query, namespaces with a trailing separator, leakage evals |
| Why mark stated vs inferred? | Guesses shouldn't silently change behaviour or be shown back as facts |

## Sources and changes

- **From the sources:** ChatGPT's saved memories, chat history and deletion behaviour; the Claude memory tool commands and safeguards; LangGraph namespaces and the prefix-search caveat; AgentCore namespaces and its four built-in strategies; Mem0's extraction context (summary plus last 10 messages), top-10 lookup, four operations and headline results; EasyMem's 39-of-50 finding, its verbatim-turns-plus-code design and its Qwen3-4B scores.
- **Added by me:** the profile vs items table, the write and read pipelines, the rendered prompt block, the conflicts table, the stated-vs-inferred rule, the mapping to my work, the interview line and question.

---

[Agents](../README.md) · [Home](../../../README.md)
