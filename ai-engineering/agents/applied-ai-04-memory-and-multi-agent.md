# Session 4: Memory and multi-agent systems

**Source:** Applied AI cohort, session 4

**You are here:** stages 4 and 5 of 6 in the [agents flow](./README.md#the-flow). Before this: [building agents](./applied-ai-03-building-agents.md) (stages 2 and 3). Next: [harness engineering](./harness-engineering/) (stage 6).

**Read first:** [Building agents](./applied-ai-03-building-agents.md). See the [learning path](../learning-tree.md#the-learning-path).

Memory types, managing the context window and evolving memory (part 1), then multi-agent patterns: orchestrator and specialist, critic and refiner, mixture of agents, deadlock (part 2). The incident auto-remediation design now lives in [worked designs](../evals/worked-designs.md#system-design-incident-auto-remediation).

```mermaid
flowchart LR
    A["Part 1: Memory (stage 4)"] --> B["Part 2: Several agents (stage 5)"]
    A --> A1[Memory types]
    A --> A2[Managing the context window]
    A --> A3[Compression, retention and writing]
    A --> A4[Evolving memory]
    B --> B1[Multi-agent systems]
    B --> B2[Orchestrator and specialist]
    B --> B3[Critic, mixture, deadlock]
```

## Part 1: Memory (stage 4)

*Question this part answers: what should an agent remember, where, and how do I stop the context from overflowing?*

### Memory types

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

### Managing the context window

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

### Memory compression, weighted retention and writing

- **Structured summaries:** ask for a fixed output, for example decisions, open items, key numbers. This suits meeting notes or Jira tickets (create tickets only after human review). Hierarchical consolidation: extract per chunk (for example every 10 minutes), then merge at the end.
- **Weighted retention:** mimic human forgetting for preferences. Score decays exponentially with time (e to the minus x) and below a small threshold (for example 0.001) the memory is forgotten. A user who said "I like Java" and later "I like Go" should get Go. Frequently accessed memories decay slower (LFU-style), and critical events (marriage, a baby) or "remember this" never decay. Facts such as "New Delhi is the capital of India" do not decay, only preferences do. The instructor's untested idea: a PageRank-like weight for linked memories.
- **When to write memory:** persist only what changes future behavior, not every chat line. Noisy memory lowers the signal-to-noise ratio, makes retrieval irrelevant and contradictory.
- **Add, update or replace?** "I like pizza" then "I like burgers" is an add. "I used to like pizza, now burgers" is a replace.
- **Hygiene:** descriptive canonical keys (user\_id\_preference\_food, not pref), and tag each memory with the task or agent ID and the source conversation, so you can debug why something was written or replaced.

**Interview line:** "I only persist memories that change future behavior, give them canonical keys and provenance, and decay preferences over time while keeping facts and critical events."

### Evolving memory demo

An LLM reads each user message and outputs operations (ADD, UPSERT, DELETE) on a memory graph of subject, relation, object triples. Examples: "I am an engineer in Bangalore" creates two facts. "I moved to Bangalore" upserts a location. "Principal engineer at Razorpay" upserts the job. "I code in Python" then "I use Rust" correctly adds both.

- The prompt is prescriptive: when to ADD, when to UPSERT (single-valued relations like lives\_in or works\_as), when to DELETE, and a fixed uppercase relation vocabulary so duplicates are easy to detect. Output is JSON (in production, a Pydantic schema).
- It is error prone. "Also meeting Prati" removed an existing meeting, and one test did nothing. Evals are needed.
- Limit relations with an enum so the model cannot invent new ones. Store the source message for debuggability. Use an RDF-style subject-object-verb output rather than asking for a Cypher query.
- In the demo memory was a plain list. In production use a graph database. Recall is a graph query that the LLM writes, given your node types, ID format and relation list.
- In production this runs as an async stream (Kafka or CDC consumer), not inside the agent loop, so it is not a tool call, and it can use a cheaper model, batches of 5 to 10 messages, or classic NER (spaCy) when the input is clean English. LLM calls on every message are costly, and memory startups have been called out for it.

**Interview line:** "Memory extraction is an LLM that emits add, upsert and delete operations on a constrained schema, run asynchronously on batches with a cheap model, and evaluated, because it makes mistakes."

**Next:** part 2, what changes when several agents share the work.

## Part 2: Several agents (stage 5)

*Question this part answers: when is one agent not enough, and how do agents work together without going wrong?*

Before reading further, the pattern names (workflow, parallel, loop, review and critique) are explained in [agentic patterns](./agentic-patterns.md#5-agent-design-patterns). The protocols agents use to talk (A2A, AG-UI, MCP) are in [Agentic AI](./notes.md#2-agentic-protocols).

### Multi-agent systems

Treat agents like microservices: each has one job, its own tools, context, and even its own model. The cost is complexity, tokens and a handoff problem.

- **Use multi-agent when** the task splits into independent parallel sub-tasks, different models suit different parts (planning on Opus, execution on Sonnet, multilingual on another), you want tool isolation (a metrics agent has no log tools) or clear responsibilities (refund, shipping, Go reviewer, Java reviewer).
- **Agents vs skills:** skills inside one agent work if the agents share tools. Use separate agents when you need role-based access control or isolation. Skills need an agent SDK that runs the loop for you.
- **Handoff** is not a tool call to an external system. The orchestrator starts a sub-agent that runs its own agentic loop (a Python subprocess, a goroutine, or a separate worker) and returns only its final output. The orchestrator should not peek at the sub-agent's internals.

**Interview line:** "I split into agents for parallelism, specialization or tool isolation, and I treat each as a microservice that returns one final result."

### Orchestrator and specialist pattern

An orchestrator plans and splits the task, hands sub-tasks to specialist agents, collects their outputs into its own context, and decides what next. Examples: ticket triage (payment agent, refund agent) and incident triage (metrics, logs and code agents run in parallel).

**Demo (deep research on why Pluto stopped being a planet):**

- A planner agent returns a Pydantic schema: 2 to 3 sub-tasks, each with a title, description and agent type (web search or self-knowledge), complementary and non-overlapping.
- Each sub-task runs through the same function with different system instructions. asyncio.gather runs them in parallel (scatter and gather, like WaitGroup.wait or joining threads).
- A critic agent reviews the reports for gaps and conflicts, then a synthesizer writes the final report.

**Across machines:** write sub-tasks to a shared database and have workers poll for tasks, or use a durable engine (Temporal, Airflow DAGs, n8n, Agno, DBOS). A2A handoff was not yet mature (buggy, hype died down). Waiting for all sub-tasks should be a plain polling loop in code, not an LLM tool call that burns tokens.

**Deterministic vs agentic orchestration:** use the LLM for intelligence, not orchestration. If you know the flow, code it in a workflow engine. A flow that is deterministic (identify the language, then pick one of a fixed set of agents) is fine, but an agent that spawns 10 or 1,000 others has no predictable SLO. Start with skills and an agent SDK in the MVP, then convert stable parts to deterministic workflows when cost and scale demand it. Agent SDK runs can be much slower and costlier.

**Interview line:** "An orchestrator emits a structured plan, sub-agents run in parallel with their own contexts, and I gather results. If the flow is known I put it in a workflow engine, not in an LLM loop."

### Critic and refiner, mixture of agents, deadlock

- **Critic and refiner:** one agent critiques the output (factual accuracy via web search, format, query performance), another fixes it. Each can be a full loop. Use where correctness matters more than speed, since it costs tokens and time. The same idea as the fact-checking system from session 1. People tend to ignore AI code review comments if the critic does not add value.
- **Mixture of agents:** run the same task on several agents or models (for example three deep-research agents), then a synthesizer merges the best parts. Expensive. Evals tell you whether it is worth it.
- **Deadlock:** agent A hands off to B and B hands back to A forever. Example: the refund agent says "if damaged, confirm fault with shipping", and the shipping agent says "if refund requested, confirm approval with refund agent first". Different teams own each prompt. Fixes: cap iterations, set convergence criteria (block a third repeat, or default to a decision), or run a supervisor that polls the delegation table and detects cycles deterministically or by asking an LLM. Make prompts unambiguous.

**Interview line:** "I cap every loop and add cycle detection or a supervisor for any agents that can delegate to each other, and use critic loops only where correctness justifies the cost."

**Next:** [harness engineering](./harness-engineering/), the system around all of this. To see a multi-agent design in full, read [incident auto-remediation](../evals/worked-designs.md#system-design-incident-auto-remediation).

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What types of agent memory are there? | In-context, external key-value, vector, episodic, semantic (aggregated episodes) and procedural (learned behavior) |
| Eviction vs summarization? | Eviction is cheap but risky without a deterministic workflow. Summarization is general but lossy and costs a call |
| How do you stop a summary from losing key details? | A task-specific summary prompt, and a recall eval for critical facts |
| How do you decide what to store in memory? | Only what changes future behavior. Avoid noise that lowers retrieval precision |
| How do you handle preferences that change? | Upsert single-valued relations, decay preferences over time, keep facts and critical events |
| Why not call an LLM for every message to extract memory? | Cost. Batch it, use a cheaper model or NER, and run it asynchronously |
| Why multi-agent? | Parallelism, specialization, tool isolation and ownership. Like microservices |
| Agents vs skills? | Skills within one agent if tools are shared. Agents when you need isolation or access control |
| How do agents hand off across machines? | Shared state in a database with polling workers, or Temporal, Airflow or n8n. A2A is immature |
| LLM orchestration or a workflow engine? | The LLM for intelligence, the engine for orchestration when the flow is known, for predictability and cost |
| What is a deadlock in agents and how do you fix it? | Agents delegate to each other forever. Cap iterations, convergence rules, or a supervisor with cycle detection |
| When use critic and refiner or mixture of agents? | When correctness justifies the extra tokens and latency, and evals show a gain |

The two incident-system questions (sizing, and staying safe in an outage) moved with the design to [worked designs](../evals/worked-designs.md#quick-qa).

## Notes

- **Restructured** into two parts to match the agents flow: memory (stage 4) and several agents (stage 5). The content is the session's. Headings keep their names, so existing links still work.
- **Moved out:** the incident auto-remediation design now lives in [worked designs](../evals/worked-designs.md#system-design-incident-auto-remediation), with a flow diagram I added.
- **Left out:** the "Next session preview" paragraph, which only listed the topics of later sessions (evals, a code reviewer, self-updating docs). They have their own notes.
- **Added by me:** the stage map, the context-strategy table (a summary of the bullets below it) and the pointers to agentic patterns and protocols.
- **Gap:** the A2A handoff was called immature in the session. I did not check the current state of the protocol.

---

[Agents](./README.md) · [Home](../../README.md)
