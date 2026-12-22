# Monitoring cost once live, and cutting it

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Read first:** [API pricing](./02-api-pricing-and-discounts.md), [observability and cost attribution](../production/applied-ai-06-productionization-and-gotchas.md#observability-and-cost-attribution), [Observability](../observability/)

*Question this note answers: after go-live, how do I see where the money goes, and which changes cut it without breaking quality?*

## Why it matters to me

An estimate is a guess until the first bill. As the person who built the system, I'll be asked why the bill doubled, which use case is expensive and what can be cut. Every lever below maps to a term in the cost formula, so I can say in advance what each one should save and then check it.

## 1. Measure from the usage block, not from guesses

Every response reports what was billed. On Claude:

| Field | Term in the formula |
| --- | --- |
| `input_tokens` | Uncached input (after the last cache breakpoint) |
| `cache_creation_input_tokens` | Cache writes |
| `cache_read_input_tokens` | Cache reads |
| `output_tokens` | Output, thinking included |
| `output_tokens_details.thinking_tokens` | The thinking share of output |
| `server_tool_use` (for example `web_search_requests`) | Per-use tool fees |

Log these on every call with tags: **use case, agent or step, tenant, model, prompt version**. Tracing tools like Langfuse record tokens and cost per span already ([cost attribution](../production/applied-ai-06-productionization-and-gotchas.md#observability-and-cost-attribution)). Then build four views:

1. **Cost per business unit** (per ticket, per conversation), the number from the estimate, by day.
2. **Cost by use case and step**, to find the expensive part of an agent.
3. **Cache hit rate** = cache read ÷ (cache read + cache write + uncached input) for the cacheable prefix. A sudden drop usually means someone put a timestamp or user field into the prefix.
4. **Tokens per unit at the 50th, 95th and 99th percentile**, because one runaway agent loop can cost more than a thousand normal runs.

## 2. Guardrails that cap spending

- **Per-request caps:** `max_tokens` on output, a thinking budget or effort level, a maximum number of agent steps.
- **Per-tenant or per-use-case budgets** in the gateway, with a [circuit breaker](../production/applied-ai-06-productionization-and-gotchas.md#graceful-degradation) that stops a caller that keeps spending (the CEO's retrying SQL agent).
- **Billing alerts** at 50, 80 and 100 percent of the monthly estimate (AWS Budgets on Bedrock, the provider console's spend limits on direct APIs).
- **A monthly review** of actual against estimate, assumption by assumption: was it volume, tokens per unit or price?

## 3. Levers, ordered by what they usually save

Each lever changes one term. Check quality on the [evals](../evals/) after every change.

| Lever | Term it cuts | Typical effect | Risk |
| --- | --- | --- | --- |
| Smaller model for simple steps, or a [cascade or router](../production/concepts-at-scale.md#5-route-by-intent) | All prices | Haiku 5.5 is 20× cheaper than Sonnet 5.5 per token | Quality on hard cases |
| Lower effort or thinking budget | Output | In the agent example, 1,500 thinking tokens per call nearly tripled the cost | Accuracy on reasoning-heavy tickets |
| Prompt caching with a stable prefix | Input → cache read (0.05× to 0.1×) | Triage: $438 → $171 a month | Breaks if the prefix changes; 5-minute expiry |
| Batch for anything nobody waits on | Everything, 50 percent | Backlogs, nightly jobs, evals | Results arrive later |
| Trim tool results and retrieved chunks | Input that grows per step | Agent: halving results from 3,000 to 1,500 tokens saved 30 percent | Dropping the fact the model needed |
| Fewer agent steps (better plan, deterministic code for fixed steps) | Steps, which grow cost faster than linearly | 10 → 6 calls saved 34 percent | Less flexibility |
| Shorter outputs (JSON schema, word limit) | Output at 5× to 6× input | Big when answers are long | Clipped answers |
| Summarise or evict old history ([agent memory](../agents/05-memory/01-agent-memory.md)) | History growth | Turns quadratic growth into near linear | Summaries invalidate the cache and lose detail |
| Response caching for repeated questions | Whole calls | Depends on repeat rate | Stale answers |
| Self-host for very high steady volume | Token price → GPU hours | See [break-even](./05-self-hosting-vs-api.md) | Ops work, quality, idle GPUs |

The savings figures come from the [calculator](./cost_calculator.py) runs in this folder (agent expected case on Sonnet 5.5 with caching: $532 a month; 3,000-token results $755; 10 steps $801; 1,500 thinking $1,477).

## Worked example: the first bill is 3× the estimate

The agent was estimated at $532 a month; the first month costs $1,600. Work through the formula, term by term, with the usage logs:

1. **Volume:** tickets a month were 9,300, close to 9,000. Not it.
2. **Output tokens per ticket:** 8,500 instead of 1,300, and `thinking_tokens` is 7,000 of it. Someone raised the effort level during testing and never lowered it. That alone adds about $670 (7,200 extra output tokens × $10 per MTok = $0.072 per ticket, × 9,300).
3. **Cache hit rate:** 40 percent instead of near 100. A request ID was added to the system prompt, so every call writes a new cache entry. Move it after the cached prefix.
4. **p99 tokens per ticket:** a few tickets ran 30 steps. Add a step cap of 12 and escalate those to a human.

Fixing 2 and 3 brings the bill back near the estimate; 4 protects it from the next bad day. Then update the estimate's assumptions with the measured values.

**Interview line:** "Once live I log the usage block of every call tagged by use case, step and tenant, and watch cost per ticket, cache hit rate and the p99 of tokens per ticket. I cap output, thinking and agent steps, budget per tenant with alerts, and when the bill is off I walk the formula: volume, tokens per unit, cache rate, price. Then I cut in order: right model per step, effort level, caching, batch, trimming context, fewer steps, checking evals after each change."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Where does the real cost come from? | The usage block on every response, tagged and summed |
| How do you compute cache hit rate? | Cache reads ÷ (reads + writes + uncached input) on the cacheable part |
| Why watch the p99 of tokens per unit? | One runaway loop can cost more than thousands of normal runs |
| Cheapest lever that needs no code change? | Usually the model or effort level, if evals still pass |
| What silently breaks caching? | A dynamic field (timestamp, request ID, user name) inside the cached prefix |

## Interview questions

1. Design the cost dashboard for a multi-tenant agent platform. What are the first four charts?
2. The client wants a 50 percent cut without losing quality. Which levers do you try first, and how do you prove quality held?
3. How would you stop one tenant's runaway agent from using the whole month's budget?
4. Cache hit rate dropped from 95 to 20 percent overnight. What do you check?

## Sources

- [Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) and [Thinking pricing](https://platform.claude.com/docs/en/build-with-claude/thinking/pricing), Claude Platform docs (usage fields), read 21 December 2026
- [Pricing](https://platform.claude.com/docs/en/about-claude/pricing), Claude Platform docs (cost optimisation strategies, server tool usage fields)
- My [productionization notes](../production/applied-ai-06-productionization-and-gotchas.md) (circuit breakers, Langfuse cost attribution)
- The worked example's numbers are illustrative, built on this folder's calculator

---

[Up one level](./README.md) · [Back to the start](./01-counting-tokens.md) · [Tree](../learning-tree.md)
