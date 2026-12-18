# Agent memory and the context window

**Source:** Applied AI cohort, session 4 (part 1)

**You are here:** stage 5 of 8 in the [agents flow](./README.md#the-flow). Before this: [making agents robust](./making-agents-robust.md). Next: [several agents](./multi-agent-systems.md).

**Read first:** [Agent loops](./agent-loops.md). See the [learning path](../learning-tree.md#the-learning-path).

*Question this note answers: what should an agent remember, where, and how do I stop the context from overflowing?*

```mermaid
flowchart LR
    A[Memory types] --> B[Managing the context window]
    B --> C[Compression, retention and writing]
    C --> D[Evolving memory demo]
```

## Memory types

Memory is the hottest topic, and it looks easy because it resembles CRUD plus retrieval. The hard part is deciding what to store, what to retrieve and when.

| Type | What it is | Typical store |
| --- | --- | --- |
| In-context (working) memory | Everything in the context window: system prompt, tool definitions, messages, file contents, reasoning. No retrieval needed | The prompt itself |
| External key-value | Named facts: user config, preferences, rate limit for a customer, key decisions. You need deterministic keys or tool schemas to fetch them | Redis, DynamoDB, Postgres |
| Vector memory | Semantic lookup over verbose text (incidents, past chats) by embedding similarity | Vector DB, pgvector, Elasticsearch |
| Episodic | Key facts and events extracted from conversations ("used to like pizza, now likes burgers"), tied to when they happened | Key-value, Postgres, graph DB |
| Semantic | Themes aggregated from many episodes (5 hotel chats that all ask for a pool means the user prefers a pool) | Same stores, a stronger signal than one episode |
| Procedural | What the agent did and which actions worked, to improve itself. Good behavior gets reinforced | Logs, a memory store |

- Do not push everything to a vector DB. Choose the lookup that fits: a key for a known fact, BM25 for keywords, cosine similarity for meaning, a graph query for relations.
- Large contexts cost money (every call resends them), suffer from lost in the middle, and break prompt caching if you edit the history.
- Lost in the middle: attention is strongest at the start and end. A paper found that pasting the prompt twice improved results, at double the input tokens. Evals are the real check that your context size is safe.

**Interview line:** "I pick the memory store per use case: keys for named facts, vectors for fuzzy recall, episodic extraction for decisions and events. I do not default to a vector DB."

## Managing the context window

What fills the context: system prompt, tool definitions, user messages, model replies, file contents, and intermediate reasoning. There is no one right strategy.

| Strategy | What it does | Use when | Risk |
| --- | --- | --- | --- |
| **Eviction** | Drop content you no longer need | The workflow is deterministic | Step 15 may need step 3's output. Hurts prompt caching |
| **Summarization (compaction)** | Compress older messages into a summary | General default: chat support, long research | Lossy, slower (an LLM call), and the prompt matters |
| **External storage** | Move content to disk or a database and retrieve it when needed | Facts must not be lost | Needs a retrieval step |

The table is my summary of the details below.

- **Eviction:** drop content you no longer need, such as reasoning once a decision is made, verbose tool output after it is used, or a refactored file. The risk is that step 15 may need step 3's output, and removing old messages hurts prompt caching. Safe when the workflow is deterministic. One real agent has 15 steps and only needs step 5's output after that, so the rest was dropped to save cost. A sliding window should never evict the system prompt or the original task. Keep the system prompt in its own array and concatenate it with the messages on each call.
- **Summarization (compaction):** compress older messages into a summary. It is general purpose and usually safer than eviction, but lossy, slower (an LLM call), and the prompt matters. Good for chat support and long research sessions. In Claude, /compact runs it, and you can add your own instruction after it.
- **External storage:** move content to disk or a database and retrieve it when needed (coding agents write temp files, for example). Store facts in a structured form or the raw conversation.
- Frontier labs default to summarization because they do not know what is safe to evict.

**Demo (database migration, 10 steps, artificial 2,000 token budget):**

- Summarization every 5 steps, eviction when the context hit 90 percent of the budget, and external storage in Chroma with semantic lookup per step.
- Recall test: ask for the exact rollback command from step 1. Eviction and summarization lost it. External storage retained it, and its context grew the least.
- The summary prompt was task specific (keep exact commands, numbers, table names, constraint names, breaking changes). A generic "summarize" would drop them. In this demo the prompt also said "extreme abbreviation, 100 words", which shrank about 1,000 tokens to 220 and made it deliberately lossy.
- The summary goes back in as a user-role message. Token counts can be estimates (a word count is fine), not an exact API call.
- Turn the recall check into an eval, so a later change to your context strategy does not silently lose critical facts.
- Chat APIs that handle one request at a time have no turn counter, so rolling summarization fits long-running and coding agents better.

**Interview line:** "I choose eviction when the workflow is deterministic, summarization with a task-specific prompt as the general default, and external retrieval when facts must not be lost. I add recall evals to catch regressions."

## Memory compression, weighted retention and writing

- **Structured summaries:** ask for a fixed output, for example decisions, open items, key numbers. This suits meeting notes or Jira tickets (create tickets only after human review). Hierarchical consolidation: extract per chunk (for example every 10 minutes), then merge at the end.
- **Weighted retention:** mimic human forgetting for preferences. Score decays exponentially with time (e to the minus x) and below a small threshold (for example 0.001) the memory is forgotten. A user who said "I like Java" and later "I like Go" should get Go. Frequently accessed memories decay slower (LFU-style), and critical events (marriage, a baby) or "remember this" never decay. Facts such as "New Delhi is the capital of India" do not decay, only preferences do. The instructor's untested idea: a PageRank-like weight for linked memories.
- **When to write memory:** persist only what changes future behavior, not every chat line. Noisy memory lowers the signal-to-noise ratio, makes retrieval irrelevant and contradictory.
- **Add, update or replace?** "I like pizza" then "I like burgers" is an add. "I used to like pizza, now burgers" is a replace.
- **Hygiene:** descriptive canonical keys (user\_id\_preference\_food, not pref), and tag each memory with the task or agent ID and the source conversation, so you can debug why something was written or replaced.

**Interview line:** "I only persist memories that change future behavior, give them canonical keys and provenance, and decay preferences over time while keeping facts and critical events."

## Evolving memory demo

An LLM reads each user message and outputs operations (ADD, UPSERT, DELETE) on a memory graph of subject, relation, object triples. Examples: "I am an engineer in Bangalore" creates two facts. "I moved to Bangalore" upserts a location. "Principal engineer at Razorpay" upserts the job. "I code in Python" then "I use Rust" correctly adds both.

- The prompt is prescriptive: when to ADD, when to UPSERT (single-valued relations like lives\_in or works\_as), when to DELETE, and a fixed uppercase relation vocabulary so duplicates are easy to detect. Output is JSON (in production, a Pydantic schema).
- It is error prone. "Also meeting Prati" removed an existing meeting, and one test did nothing. Evals are needed.
- Limit relations with an enum so the model cannot invent new ones. Store the source message for debuggability. Use an RDF-style subject-object-verb output rather than asking for a Cypher query.
- In the demo memory was a plain list. In production use a graph database. Recall is a graph query that the LLM writes, given your node types, ID format and relation list.
- In production this runs as an async stream (Kafka or CDC consumer), not inside the agent loop, so it is not a tool call, and it can use a cheaper model, batches of 5 to 10 messages, or classic NER (spaCy) when the input is clean English. LLM calls on every message are costly, and memory startups have been called out for it.

**Interview line:** "Memory extraction is an LLM that emits add, upsert and delete operations on a constrained schema, run asynchronously on batches with a cheap model, and evaluated, because it makes mistakes."

**Next:** [several agents](./multi-agent-systems.md): what changes when more than one agent shares the work.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What types of agent memory are there? | In-context, external key-value, vector, episodic, semantic (aggregated episodes) and procedural (learned behavior) |
| Eviction vs summarization? | Eviction is cheap but risky without a deterministic workflow. Summarization is general but lossy and costs a call |
| How do you stop a summary from losing key details? | A task-specific summary prompt, and a recall eval for critical facts |
| How do you decide what to store in memory? | Only what changes future behavior. Avoid noise that lowers retrieval precision |
| How do you handle preferences that change? | Upsert single-valued relations, decay preferences over time, keep facts and critical events |
| Why not call an LLM for every message to extract memory? | Cost. Batch it, use a cheaper model or NER, and run it asynchronously |

## Notes

- **Split out** of the old "Session 4: memory and multi-agent" note. This is the first half (memory). Headings keep their names.
- **Added by me:** the context-strategy table (a summary of the bullets below it).

---

[Agents](./README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
