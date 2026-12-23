# Tracking every LLM request: ids, traces, sessions and cost

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

*Question this note answers: when a user says "the bot gave me a wrong answer yesterday afternoon", how do I find that exact request, everything the model saw, what it cost, and every other request in the same conversation?*

## Why it matters to me

On the ServiceNow platform the first question in every escalation is "show me what the bot did on INC0012345". If my logs only hold "200 OK, 3.2 s", I can't answer. I need one trace per user request with the prompt, the retrieved KB articles, each tool call, the tokens and the cost, all findable by ticket and by user. For EricaAgent on AgentCore the traces go to CloudWatch through OpenTelemetry, so knowing the standard attribute names means I can move the same data to Langfuse or LangSmith later. In healthcare, the same trace is an audit record and a privacy risk at once, so I need to know what to log, what to redact, and for how long.

**Read first:** [Observability notes](./notes.md#key-concepts) (trace, span, the five layers), [observability and cost attribution](../production/applied-ai-06-productionization-and-gotchas.md#observability-and-cost-attribution), [sessions and conversation state](../agents/05-memory/08-sessions-and-conversation-state.md) (the ids). After this: [self-hosting observability](./self-hosting-observability.md) and [self-hosted Langfuse](./self-hosted-langfuse.md) in phase 12.

**Sources:** [OpenTelemetry GenAI semantic conventions, OpenAI spans](https://github.com/open-telemetry/semantic-conventions-genai) (status: Development), [Langfuse sessions](https://langfuse.com/docs/observability/features/sessions), [OpenAI prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching), [Claude prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching). Read 23 December 2026.

```mermaid
flowchart LR
    A[The ids] --> B[One trace per request]
    B --> C[Standard attribute names]
    C --> D[Cost per request]
    D --> E[Volume, sampling, redaction]
```

## 1. The ids

| Id | Made by | Lives on | Used for |
| --- | --- | --- | --- |
| `request_id` | Your API gateway (or the client as an idempotency key) | Every log line, response header `X-Request-Id`, the stored message | Matching a user's complaint to logs; retry safety |
| `trace_id` | OpenTelemetry SDK, propagated in the W3C `traceparent` header | Every span of that request, across services and queues | Seeing the whole request as one tree |
| `span_id` | OpenTelemetry SDK | One operation: an LLM call, a retrieval, a tool call, a DB query | Timing and attributes of one step |
| `conversation_id` / `session_id` | Your app | Every trace of the conversation | Replaying a whole chat |
| `user_id`, `tenant_id` | Your auth layer | Every trace | Cost per customer, abuse, per-user debugging |
| Provider response id | The provider (`resp_...`, `msg_...`) | The LLM span | Raising a ticket with the provider |

Generate the `request_id` once, at the edge, and pass it everywhere, including into background jobs the request starts (put `traceparent` on the queue message too). A trace that stops at the queue hides the summariser and memory jobs that cost money.

## 2. One trace per request

```text
trace 4bf9...  POST /conversations/c_81/messages   user=u_42 tenant=t_7 conversation=c_81   2.9 s  $0.0081
├─ span auth + rate limit                     4 ms
├─ span load profile (redis hit)              2 ms
├─ span load history (redis miss -> postgres) 18 ms
├─ span retrieve memories (pgvector, k=8)     35 ms
├─ span chat claude-sonnet-5-6               2.6 s   in=6,120 (cached 4,800) out=410
│  └─ event tool_call search_kb
├─ span tool search_kb                        140 ms
├─ span chat claude-sonnet-5-6               0.4 s   in=6,700 (cached 6,100) out=95
└─ span persist turn (postgres)               9 ms
   link -> trace 77aa... memory-extractor job (async)
```

What each LLM span should hold: model asked for and model that answered, token counts (input, output, cached), latency and time to first token, finish reason, the provider response id, the prompt template name and version, and the cost. Content (the actual messages) is useful but sensitive; see section 5.

## 3. Standard attribute names

The OpenTelemetry GenAI conventions give vendor-neutral names, so the same spans work in Langfuse, LangSmith, Datadog, CloudWatch or your own ClickHouse. They are still marked **Development**, so names can change; pin the version your library emits.

| Attribute | Meaning |
| --- | --- |
| Span name `{gen_ai.operation.name} {gen_ai.request.model}` | e.g. `chat gpt-5.6`; span kind `CLIENT` |
| `gen_ai.provider.name` | `openai`, `anthropic`, `aws.bedrock`, ... |
| `gen_ai.request.model` | Model you asked for |
| `gen_ai.response.id` | Provider's id for this completion |
| `gen_ai.conversation.id` | Your conversation id. Set it only when you really have one; the spec says not to substitute UUIDs, trace ids or hashes |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Token counts (output includes reasoning tokens) |
| `gen_ai.usage.cache_read.input_tokens` | Input tokens served from the prompt cache |
| `gen_ai.input.messages`, `gen_ai.output.messages` | **Opt-in.** The spec warns these are "likely to contain sensitive information including user/PII data" |

Tool-specific equivalents: Langfuse groups traces into a session when you set `sessionId` (a US-ASCII string under 200 characters; longer ones are dropped) and attributes users with `userId`; LangSmith uses thread metadata; AgentCore Memory uses `sessionId` and `actorId`. Map your `conversation_id` to whichever one the tool reads.

## 4. Cost per request

Cost is computed, not measured: tokens from the response's `usage` block times your price table.

```text
cost = uncached_input × input_price
     + cache_read_tokens × input_price × read_multiplier
     + cache_write_tokens × input_price × write_multiplier
     + output_tokens × output_price
```

- Read multipliers and write premiums differ by provider and model (for example Claude: 5-minute cache writes at 1.25x, 1-hour writes at 2x, reads at 0.1x or less depending on the model; OpenAI shows reused tokens in `usage.input_tokens_details.cached_tokens`). Keep the price table in config with an effective date, never hard-coded in the tracer.
- Roll up from span to trace (request), conversation, user, tenant and feature. Store the rolled-up cost on the message row too, so a finance query doesn't need the trace store.
- Track the **cache hit rate** per route. A drop from 80% to 20% after a deploy usually means someone put a timestamp or the user's name at the top of the system prompt. OpenAI also notes that more than about 15 requests per minute for the same prefix and `prompt_cache_key` can overflow to other machines and miss the cache.

## 5. Volume, sampling and redaction

At scale the trace store is bigger than the chat store, because every LLM span repeats the whole context.

| Decision | My default |
| --- | --- |
| Metadata (ids, tokens, latency, cost, model, errors) | Keep for 100% of requests. It's small |
| Full prompt and response content | Keep for errors, flagged answers, low judge scores, and a 5 to 10% sample of the rest. Store large content once (object storage) and reference it, instead of copying it into every span |
| Redaction | Mask emails, phone numbers, IDs before export, in the collector, so no backend gets the raw values. In healthcare, content stays in the client's region or is off |
| Retention | Content 30 days hot, then archive or delete; metadata longer for cost and trend analysis. Deletion requests must reach traces too ([personal data note](../safety/personal-data-retention-and-deletion.md)) |
| Where tracing runs | Async exporter with a buffer; a slow trace backend must never slow the user's reply |

## How it maps to my work

- **ServiceNow:** `conversation_id` = ticket `sys_id`; tag spans with assignment group and ticket priority so I can answer "what does the bot cost per P1?" and "which KB articles did it cite on this ticket?".
- **EricaAgent:** AgentCore already emits OpenTelemetry to CloudWatch; I add `gen_ai.conversation.id` and user attributes, and export the same spans to Langfuse for content review.
- **Healthcare:** content capture off or redacted by default, region-locked trace store, and an access log on who opened which trace.

**Interview line:** "Every request gets a request id at the edge and an OpenTelemetry trace that follows it through queues. Each LLM call is a span with the GenAI attributes: model, tokens including cached tokens, response id, conversation id, and computed cost. I keep metadata for every request, sample content, redact in the collector, and roll cost up to user, tenant and feature."

## Interview question

*A client says their AI assistant's bill doubled this month but traffic only rose 10%. Using your tracing, how do you find out why?*

Answer outline: compare cost per request by route and model; check input tokens per request (history growth, bigger retrieval), LLM calls per trace (an agent loop doing more steps), cache hit rate (a prompt change broke caching), model mix (a fallback to a bigger model), and retries. Each of these is a span attribute or a count per trace.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Request id vs trace id? | Request id is yours, for logs and idempotency; trace id is OpenTelemetry's, for the span tree. Often the same value |
| Which attribute links spans to a chat? | `gen_ai.conversation.id` (OTel), `sessionId` (Langfuse) |
| Are message contents recorded by default? | No. `gen_ai.input.messages` and `output.messages` are opt-in |
| How is cost per request found? | Usage tokens from the response times a dated price table, including cache reads and writes |
| What should never be sampled? | Ids, tokens, latency, cost and errors |
| Why can a trace store outgrow the chat store? | Each LLM span repeats the full context |

## Sources and changes

- **From the sources:** the GenAI span name format, attribute names and their requirement levels, the Development status and PII warning; Langfuse's `sessionId` rules; OpenAI's `cached_tokens` field and the 15 requests per minute overflow note; Claude cache price multipliers.
- **Added by me:** the ids table, the example trace tree, the cost formula, the sampling and redaction defaults, the mapping to my work, the interview line and question.

---

[Observability](./README.md) · [Home](../../README.md)
