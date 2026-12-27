# Session 6: Productionization and gotchas

**Source:** Applied AI cohort, session 6

**Read first:** [Agents](../agents/), [Evals](../evals/evals.md). See the [learning path](../learning-tree.md#the-learning-path).

Graceful degradation, prompt caching, observability and cost attribution, the design of a natural language workflow engine (Razorpay's Agent Studio), and four open brainstorms on what breaks in production.

## Graceful degradation

Agentic loops run long, hit rate limits, and depend on providers that go down or run out of credit. The system should keep working.

- **Model cascade:** an ordered list per use case (for example Opus, then Sonnet, then another provider). Each model needs its own prompt version, and evals must pass on each. Many teams start with a hard dependency on one provider, then move to multi-provider, like single cloud to multi cloud, for availability, cost and performance. Prompt and tool registries made this practical.
- **Circuit breaker:** stop a misbehaving caller. Example: a self-serve analytics agent that writes SQL for a data warehouse got a hard query from a CEO and kept retrying an expensive query. Tag every call with an agent or use case ID so you can observe which agent misbehaves and shut it off. For user-facing flows, show a friendly unavailable message and pause the pipeline (like a flash sale that closes when stock runs out).
- **Retries:** cap them. Exponential backoff alone is not enough, because clients that were rate limited together retry together (retry storm). Add jitter.
- **Respect rate-limit headers** (GitHub, and now LLM providers return remaining requests and tokens). An LLM gateway such as LiteLLM can enforce limits. If headers are missing, poll your remaining quota and stop deliberately.

**Interview line:** "I define a model cascade with per-model prompts and evals, put circuit breakers per agent, and retry with a cap, backoff and jitter while honoring provider rate-limit headers."

## Prompt caching

Not response caching (reusing an LLM answer for a repeated query). Prompt caching is provider-side: the provider stores the attention (KV cache) state of a long unchanging prefix, so the next call skips recomputing it.

- **Savings example:** a 50,000 token system prompt at 100 requests per hour is 5 million input tokens per hour. With a 10% miss rate only 10 requests recompute it, so about a tenth of the tokens are processed at full price. (A simplification: cache reads are billed at a lower rate, not free. On Anthropic a cache read costs about one tenth of normal input.)
- **Pays when:** the system prompt is large and stable, or the conversation is long and the full history is resent each turn (a marketing agent with 25 to 30 exchanges saw about 30 to 40% savings).
- **Demo (Gemini explicit cache):** create a cache from the system instruction, pass it to generate\_content, and read cached\_content\_token\_count from usage metadata. Over 20 calls the cost fell about 27% (the output was long, so the saving would be higher with short answers). Cache storage and reads are billed, and there is a TTL.
- **The prefix must be identical.** Changing "principal" to "senior" in the system prompt invalidated the cache. Never put dynamic fields (date and time, user persona) before the cached part. Put dynamic content at the end. A date alone can be fine (it changes once a day), a timestamp is not.
- **TTL:** Anthropic's default is 5 minutes (one hour optional). The instructor said Gemini's maximum is one hour.
- **Control:** with the Gemini API you choose what is cached (for example the system prompt plus the first 6 messages, before summarization starts). Claude Code and the Agent SDK decide for you. Summarizing history invalidates the cache.
- **Token types and how they are billed** (Rutvik's Sept 4 session). Input tokens (your prompt), output tokens (the answer), cache write (first time the prefix is stored) and cache read (a later hit). On Anthropic a cache write costs more than normal input (about 1.25x for the 5-minute TTL, about 2x for the one-hour TTL) and a cache read costs about 0.1x (a 90% discount). Output costs several times input. OpenAI does not price a write above normal input and allows a much longer TTL (the session said up to a day). **Why a read is cheap:** the provider already computed the attention state for that prefix and kept it on its server, so no recomputation. **Why a write costs more:** it pays for computing and holding that state. Each hit within the TTL resets the timer (a rolling window). Prices change often, so check the provider's pricing page for the real numbers (my note, since the lecture figures were spoken from memory and partly garbled).
- **Other token facts from the session:** a tokenizer differs per model and lab, so counts differ. Rough rule: English text has about 1.3 to 1.5 tokens per word. Output tokens cost more because generation is sequential, one token at a time. The cache sits outside the context window count. Rate limits use both requests per minute and tokens per minute, because one 200,000 token request and a thousand tiny ones stress the system differently. Prompt caching helps RAG when a long system prompt repeats: after the first request the next 999 reuse it.
- Related tool: Headroom is a local proxy that compresses context, keeps the original in a store the model can look back into by tool call, and reorders prompts to improve cache hits (it adds latency).

**Interview line:** "Prompt caching reuses a stable prefix. I keep the system prompt static, put dynamic content last, and watch the cached token count to confirm savings."

## Observability and cost attribution

- **Langfuse:** install the SDK, initialize it, and it patches the LLM client calls. It records every call, arguments, response, latency, tokens (including cache tokens) and cost, in nested spans. ClickHouse is the backend (Langfuse was acquired by ClickHouse). Dashboards show cost by model and by agent or use case. Paid versions have an LLM as a judge eval.
- **Trace analysis:** export a trace (JSON or JSONL) and give it to Claude to analyze correctness, tool order, sycophancy or prompt injection attempts.
- **Standards:** OpenTelemetry GenAI semantic conventions (gen\_ai.\* attributes, such as agent id) let you switch providers. Some of the older conventions have moved or been deprecated. OpenLLMetry is a superset to avoid lock-in to one SDK. Another team sends events over Kafka into a Databricks observability setup.
- **Sampling and retention:** you can sample (0 to 1), but ideally capture everything. Storage is bulky, so keep about 30 days and archive to a data pipeline.
- **Cost attribution:** the provider returns cost and usage in each response, so Langfuse only records it. Razorpay uses it to bill merchants for their custom agents.

**Interview line:** "I instrument with OpenTelemetry-compatible tracing, tag every call with agent and use case, and use traces for cost, debugging, and offline analysis of tool order and attacks."

## System design: natural language workflow engine (Agent Studio)

A user writes a plain text instruction (for example "every hour, sum all payments and email me a report"). The system turns it into a workflow and runs it reliably with checkpoint and resume.

**Creation flow:**

1. User submits text, the API server stores it in Postgres as a draft workflow, then publishes to Kafka. Everything after that is async, and state updates in the database feed a live dashboard.
2. A consumer asks an LLM to break it into steps. There is no clarifying-question flow. The system shows its best workflow and flags concerns, and the user edits it in natural language (updating a workflow is the same flow as creating one).
3. **Guardrail first:** if the request is outside the domain (book me a flight), reject it before it reaches Kafka.
4. **Feasibility:** a step is feasible if a tool exists for it in the tool registry. Treat even an LLM call as a tool, so a workflow is a series of tool calls (including branching and human steps). Missing tool means flag it to the user.
5. Validate in a sandbox with sample data. The workflow stays in draft until the user approves.

**Step representation (design debate):**

- Fixed schemas per step make it testable, but if every step is fixed you could just write an Airflow DAG and you lose the model's flexibility. GoHighLevel style systems use triggers and actions (Mongo schemas), and the LLM maps text to them.
- **Razorpay's choice:** each step is a title, instructions (a prompt) and potential tools. Merchants are not technical and write vaguely, so each step runs as its own Claude Agent SDK loop. All steps share one message history, so a later step can use an earlier step's output.

**Execution loop:**

- messages = \[\]. For each step, run the step's agent loop with the history, then extend the history with that step's conversation. No branching or looping yet (they had no use case), but these could be more tool calls.
- **Checkpoint and resume is simple:** store a workflow execution row, a step execution row and the messages snapshot after each step. To resume, load the last completed step and history. No need for Temporal, Airflow or Agno.
- Long histories bloat, so summarize, or pass only the last k messages to steps that do not need the full history (an email step).
- Limits: kill a run after 1,000 messages. Triggers are events (an abandoned cart event from Kafka) or time based (cron), and a scheduler sits outside the workflow.
- **Cost:** AI at both build time and run time is expensive. Plan: analyze Langfuse traces to find steps that can become deterministic (they estimated more than 80% for some workflows) and store code or a task name per step. A task name mapped by a switch (like Celery) avoids storing source code in the database. Spend was under 500 dollars per day, and merchants pay a premium. Missing detail: running a step alone loses prior step context.
- **Blast radius:** a bad workflow affects one merchant and runs on that merchant's own connectors, so non-determinism is acceptable. A shared platform used by all customers would favor fixed schemas. Generated code with bash access was avoided for security.
- Example use case: abandoned cart on Shopify, then an AI agent calls the customer and negotiates a discount.

**Connector layer (tools):**

- A registry of internal, external and third-party tools. Users authorize them with OAuth or API keys.
- The LLM outputs an operation and arguments, and calls your own /invoke endpoint. The agent never calls the third party directly. Benefits: you refresh tokens on 401, show connector health, keep credentials out of the agent runtime, and keep IP allowlisting working even if the agent runs elsewhere (for example managed agents).
- Tools like Composio and Nango offer hundreds of connectors with the same invoke pattern, but Razorpay built a small connector layer (7 tools) to keep credentials and avoid noise.
- Dynamic client registration (DCR, an OAuth extension) lets a client register itself and get its client ID and secret at runtime per user, which MCP servers increasingly expect.

**Interview line:** "I model a workflow as steps, each a prompt plus tools, run as agent loops over a shared history. Persist the history after every step for checkpoint and resume, route all tool calls through a connector layer, and later turn stable steps into deterministic code."

## Production gotchas (brainstorm)

**1. A long-running conversation loop (bloated context)**

- *Why:* one giant loop for planning and subtasks, no success criteria, ping-pong between agents, reasoning steps, huge tool results, large tool definitions, many fine-grained or sequential tool calls, a chatty or unhappy customer, retry loops on a tool schema error.
- *Effects:* higher cost and latency, hallucination and lost in the middle, instruction drift, goal drift (a subtask becomes a rabbit hole), context poisoning (a bad tool result or a wrong detour stays in history), loss from eviction, lossy repeated summaries.
- *Fixes:* isolate subtasks in sub-agents with their own context, set limits on turns, time, tokens and cost, summarize or evict, drop bad tool results, rewind to a checkpoint before the poison (Claude has a rewind), tighter tool schemas.

**2. A negotiation agent (discount or refund, chat or voice)**

- *Risks:* sycophancy (a poor-me story), persistent pressure wears it down, starting too weak (offering the maximum first) or being too rigid and rude, drifting from the goal, **false promises** (saying 20% when the cap is 15%), leaking strategy or customer tier or criteria, a customer gaming it by learning which path gives the maximum, screenshots of a bad reply on social media, doctored evidence.
- *Fixes:* hard caps in the backend, separate what the agent may say from what it may commit, a defined opening offer and concession steps, **a max number of negotiation turns (for example three offers) and walk-away criteria** (voice calls cost money), do not put sensitive strategy or tier into the context, an empathy and tone eval, and tool-order checks.

**3. Retry loops and agent swarms hitting your databases**

- *Effects:* retries bloat the database and telemetry, ghost latency from long timeouts, connection exhaustion, memory and CPU growth, lock contention, agents starving real user traffic (shared transactional database), the same query with different parameters repeated, higher cost.
- *Fixes:* connection pooling and a proxy with an agent-specific pool, read replicas for agents, isolate agent traffic (separate replicas or a multi-master setup), caching, capped retries, per-agent database roles with least privilege and quotas, and a circuit breaker that disables the offending agent while the rest of the system stays up.

**4. A meeting scheduling agent**

- *Risks:* revealing the user's meetings (who, what), false availability after a long conversation (confusing times such as 10, 11, 12), a stale slot (suggested time gets booked by someone else before confirmation), infinite ping-pong, prompt injection through meeting subjects, a spammer blocking many slots, two people with the same name.
- *Fixes:* the agent only ever sees free or busy, never titles or guests (mask at retrieval, so nothing can leak), say "let me try to book it" and re-check the slot at booking time, offer several slots per message, summarize after each rejected option, a session timer and exit criteria with a handoff, rate limits, and identify people by email.

**Interview line:** "For any agent I list how it can fail (loop, drift, leak, overload, stale state), then bound it with limits, isolation, least privilege and checks at the action layer, not only in the prompt."

## Other notes from the close of the course

- Enterprises will lean towards deterministic system design with small amounts of agentic intelligence.
- A conversational agent that answers one question per turn re-calls tools. A per-session tool call cache avoids duplicates.
- Idea: an API to inject a critical message as a system-priority message (rather than a user message) was mentioned by a participant for a recent model release. Not verified.
- Future topics the instructor plans to add: deployment (workers, spot instances) and security (should an agent run as a system user or impersonate the user, RBAC).

## Claude 5.6 gotchas (added 23 Dec 2026)

Opus 5.6 and Sonnet 5.6 came out on 21 December 2026. These behaviours can break a client's integration when they switch model IDs:

- **Thinking is always on.** Both models use adaptive thinking that cannot be turned off; you set its depth with effort (default `medium`). Anthropic's announcement says a request that turns thinking off returns an error, so code that sends a "thinking disabled" setting for older models has to drop it. Thinking tokens bill as output, so budget for them.
- **Some requests are quietly answered by an older model.** Safety classifiers send certain requests to an earlier model instead of failing them:
  - Biology: Opus 5.6 falls back to Opus 5, Sonnet 5.6 to Sonnet 5.5.
  - Cryptography and some advanced math: Opus 5.6 to Opus 5.5, Sonnet 5.6 to Sonnet 5.5.
  - LLM pretraining research: Opus 5.6 to Opus 5.5 (Sonnet 5.6 has no such classifier).
  - Cybersecurity classifiers also apply, but the announcement names no fallback model; harmful images are blocked, not redirected.
- **Structured output can fail with a new stop reason** (added 27 Dec 2026). In rare cases a response with structured outputs (JSON schema) or strict tool calls stops with `schema_enforcement_failed`: the output did not match the schema. Models up to 5.5 never return it, so old code that assumes a schema match will break. Anthropic's migration guide says: use JSON only when the stop reason is `end_turn` and run tool calls only at `tool_use`; on `schema_enforcement_failed`, discard the response and retry a limited number of times; read the JSON from the last `text` block; and update to the latest SDK. On Amazon Bedrock the same failure comes back as an error, not a stop reason, so handle both.
- **Sonnet 5.6 defaults to `medium` effort** (added 27 Dec 2026). A request that sets no effort ran at `high` on Sonnet 5.5 and runs at `medium` on Sonnet 5.6, at the same price per token. Opus 5.5 already defaulted to `medium`, so only Sonnet changes. If a client's quality depends on the old default, set `high` explicitly, or test several levels with their evals.

*Why it matters for a client:* evals and quality numbers measured on 5.6 may not hold for these topics, so a pharma, security or research client should test their own prompts in those areas. Log the model that actually answered each request, not the one you asked for, if the API reports it.

Also new: Opus 5.6 needs 30-day data retention unless the organization is eligible for zero data retention; on the Claude API a request that does not meet this gets a 400 error.

Sources (read 23 Dec 2026): Anthropic, [Introducing Claude Opus 5.6 and Claude Sonnet 5.6](https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6); Claude Platform docs, [Claude Opus 5.6](https://platform.claude.com/docs/en/models/opus-5-6/overview) and [Claude Sonnet 5.6](https://platform.claude.com/docs/en/models/sonnet-5-6/overview). Read 27 Dec 2026 for the stop reason and effort default: Claude Platform [release notes](https://platform.claude.com/docs/en/release-notes/overview) (21 Dec 2026), [Sonnet 5.6 migration guide](https://platform.claude.com/docs/en/models/sonnet-5-6/migration-guide) and [Effort](https://platform.claude.com/docs/en/build-with-claude/effort).

## Interview questions

| Question | Short answer |
| --- | --- |
| How do you handle a provider outage? | A model cascade with per-model prompts and evals, circuit breakers, and capped retries. |
| Why add jitter to backoff? | Without it, clients throttled together retry together and cause a retry storm. |
| What is prompt caching? | Provider caching of a stable prompt prefix's KV state. Keep the prefix static, put dynamic content last. |
| Prompt caching vs response caching? | Prompt caching saves compute on the same prefix. Response caching reuses a finished answer. |
| What breaks a prompt cache? | Any change to the prefix: edited system prompt, timestamps, persona, summarizing history. |
| What do you trace in an LLM system? | Each call's inputs, outputs, tokens, cache hits, latency and cost, tagged with agent and use case. |
| Why OpenTelemetry GenAI conventions? | Vendor-neutral spans, so you can switch backends without re-instrumenting. |
| How does a natural language workflow engine work? | The LLM plans steps, each step is a prompt plus tools run as an agent loop, history is checkpointed per step. |
| Why route tool calls through your own connector layer? | Credential refresh, connector health, IP allowlisting, central logging, no secrets in the agent. |
| How do you cut the cost of an LLM workflow? | Find stable steps from traces and make them deterministic code. Trim history for steps that do not need it. |
| How do you stop a negotiation agent from over-promising? | Backend caps, separate say vs commit, max turns, walk-away criteria, evals. |
| How do you protect a shared database from agents? | Pooling, read replicas, per-agent roles, quotas, and a circuit breaker. |
| How do you stop a scheduling agent leaking calendar details? | Return only free or busy from the retrieval layer, so sensitive fields never enter the context. |
| What breaks when a client moves to Claude 5.6? | Requests that turn thinking off now error, some biology, cryptography, math and pretraining requests are answered by an older model, structured output can stop with `schema_enforcement_failed`, and Sonnet's default effort drops from `high` to `medium`. |

---

[Production](./README.md) · [Home](../../README.md)
