# API pricing: input, output, cache and batch

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Read first:** [Counting tokens](./01-counting-tokens.md), [prompt caching](../production/applied-ai-06-productionization-and-gotchas.md#prompt-caching)

*Question this note answers: once I know the tokens, how do I turn them into dollars, and which discounts change the answer?*

## Why it matters to me

My Accenture work runs on Bedrock, the client asks in rupees per month, and the provider bills in dollars per million tokens across five different token types. If I can't say which of those five dominates, I can't say whether caching, batch or a smaller model is the lever, and I lose the room the moment someone asks "what if we switch to Haiku?".

**Prices change often.** Every figure below was read from the provider's own price list on **21 December 2026** (Gemini 4 and Helium on 27 December). Re-read the page before you quote a client.

## 1. The five token prices

Providers quote **USD per million tokens (MTok)**. One request can be billed at up to five rates:

| Token type | What it is | Price relative to input (Anthropic) |
| --- | --- | --- |
| Input | Tokens you send that are not cached | 1× |
| Output | Tokens the model writes, thinking included | 5× |
| Cache write (5 minutes) | First time a prefix is stored | 1.25× |
| Cache write (1 hour) | Same, longer life | 2× |
| Cache read (hit) | A later request reuses the prefix | 0.1× on most models; 0.05× on Opus 5.5, Sonnet 5.5, Opus 5.6 and Sonnet 5.6; 0.025× on Fable 5.1 and 5.2 |

**The formula for one call:**

```
cost = (input × P_in + cache_write × P_write + cache_read × P_read + output × P_out) ÷ 1,000,000
```

Anthropic's usage fields map straight onto it: `input_tokens` is only the uncached part after the last cache breakpoint, so total input = `cache_read_input_tokens + cache_creation_input_tokens + input_tokens`.

## 2. Prices on 21 December 2026 (Claude 5.6 added 23 December, Gemini 4 27 December)

**Anthropic (Claude API).** Amazon Bedrock's global endpoints in us-east-1 charge the same per-token prices (from the AWS price list API); regional endpoints cost 10 percent more.

| Model | Input | 5-min cache write | Cache read | Output | Batch in / out |
| --- | --- | --- | --- | --- | --- |
| Claude Opus 5.6 | $4.00 | $5.00 | $0.20 | $20.00 | $2.00 / $10.00 |
| Claude Sonnet 5.6 | $2.00 | $2.50 | $0.10 | $10.00 | $1.00 / $5.00 |
| Claude Opus 5.5 | $4.00 | $5.00 | $0.20 | $20.00 | $2.00 / $10.00 |
| Claude Sonnet 5.5 | $2.00 | $2.50 | $0.10 | $10.00 | $1.00 / $5.00 |
| Claude Haiku 5.5 (prompt up to 100K tokens) | $0.10 | $0.125 | $0.01 | $0.50 | $0.05 / $0.25 |
| Claude Haiku 5.5 (prompt over 100K) | $0.50 | $0.625 | $0.05 | $2.50 | $0.25 / $1.25 |

Opus 5.6 and Sonnet 5.6 came out on 21 December 2026 at the same list prices as 5.5 (the 5.6 rows come from each model's overview page; the main pricing page did not list them yet). **Fast mode on Opus 5.6** costs $8 input and $40 output per MTok, for up to 2.5× speed. Anthropic's announcement says it is on Google Cloud now, with Claude Platform support "coming soon". I did not check Bedrock prices for the 5.6 models.

**OpenAI** (standard tier; batch and flex are half).

| Model | Input | Cached input | Output |
| --- | --- | --- | --- |
| gpt-6.3-astra | $8.00 | $0.40 | $40.00 |
| gpt-6.2-sol | $2.00 | $0.10 | $10.00 |
| gpt-6.1-terra | $1.00 | $0.05 | $5.00 |
| gpt-6-luna | $0.10 | $0.01 | $0.50 |
| gpt-5.4-mini | $0.75 | $0.075 | $4.50 |

**Google Gemini** (paid tier, prompts up to 200K tokens; batch is half).

| Model | Input | Cache read | Output (incl. thinking) | Cache storage |
| --- | --- | --- | --- | --- |
| Gemini Carbon (`gemini-4-carbon`) | $4.00 | $0.20 | $20.00 | none listed |
| Gemini Neon (`gemini-4-neon`) | $3.00 | $0.15 | $15.00 | none listed |
| Gemini Hydrogen (`gemini-4-hydrogen`) | $1.50 | $0.075 | $7.50 | none listed |
| gemini-3.1-pro-preview | $2.00 ($4.00 over 200K) | $0.20 | $12.00 ($18.00 over 200K) | $4.50 per MTok per hour |
| gemini-3.5-flash | $1.50 | $0.15 | $9.00 | $1.00 per MTok per hour |
| gemini-3.1-flash-lite | $0.25 | $0.025 | $1.50 | $1.00 per MTok per hour |
| Gemini Helium (`gemini-helium`, from 18 Dec 2026, 1M-token context) | $1.50 | $0.075 | $7.50 | not checked |

**Gemini 4** (Carbon, Neon, Hydrogen) is on the price list as of 27 December 2026. Caching is implicit only, reads cost 0.05× input, and no storage fee or long-prompt tier is listed. Batch and Flex are half price; Priority is 1.8× standard (Carbon $7.20 / $36.00). **From 12 January 2027, cache writes on every Gemini 4 model cost 1.25× the base input rate of your service tier** (Carbon standard: $5.00 per MTok written). Until then a write costs nothing extra. The page says you can opt out of cache writes ahead of time. The Gemini 4 Live audio models have their own per-minute prices and are left out here.

Gemini Helium is now on the price list too (27 December), with the same prices as Gemini Hydrogen: cache read $0.075, batch $0.75 / $3.75. The list does not group it with Gemini 4, so the 12 January cache-write charge is not stated for it. Google calls it a fast model for high-volume work. Same input price as gemini-3.5-flash, but output is $7.50 against $9.00, so output-heavy calls get cheaper.

Three pricing shapes to notice:

- **Cache writes can cost extra.** Anthropic charges 1.25× (5-minute) or 2× (1-hour) input to write a cache, and from 12 January 2027 Gemini 4 charges 1.25× too. OpenAI's table has no write price (writes cost ordinary input). Gemini 3.x charges **storage per hour** for an explicit cache, on top of reads; Gemini 4 lists no storage fee.
- **Long prompts can change the rate.** Haiku 5.5 charges 5× above 100K tokens of prompt (the whole request, cache hits included). Gemini 3.1 Pro charges more above 200K. Claude 4.6 and later models other than Haiku 5.5 bill the full 1M context at the standard rate.
- **Tools can have their own fees.** Anthropic's web search costs $10 per 1,000 searches plus the tokens of the results. Claude Managed Agents add $0.08 per session-hour of running time.

## 3. Discounts and premiums

| Lever | Effect | Catch |
| --- | --- | --- |
| **Prompt caching** | Cache reads at 0.025× to 0.1× of input | Prefix must be identical, at least 512 to 4,096 tokens depending on the model (512 on the 5.5 models), and the 5-minute cache expires if traffic pauses |
| **Batch API** | 50 percent off input and output (Anthropic, OpenAI, Gemini, Bedrock) | Results are asynchronous; not for a user waiting on a screen |
| **Flex** | OpenAI, Bedrock and Gemini 4 list it at half the standard price | Slower, lower priority |
| **Priority** | Bedrock lists it at a 75 percent premium, Gemini 4 at 80 percent | Paid for predictable latency |
| **Data residency** | Anthropic's US-only inference and OpenAI's regional processing add 10 percent; Bedrock regional endpoints add 10 percent | Often a compliance requirement, so price it in from the start |
| **Volume deals** | Negotiated case by case | Not something to assume in an estimate |

Discounts stack: Anthropic says caching multipliers stack with batch and data residency.

**When does caching pay?** Anthropic's page: the 5-minute cache saves money after one read, the 1-hour cache after two. Check with Sonnet 5.5 and a 2,500-token prefix:

| Calls in the window | No cache | 5-min cache |
| --- | --- | --- |
| 1 | 2,500 × $2.00 = $0.0050 | 2,500 × $2.50 = $0.00625 (worse) |
| 2 | $0.0100 | $0.00625 + 2,500 × $0.10 = $0.0065 |

## Worked example: price the triage call

From [counting tokens](./01-counting-tokens.md#worked-example-one-servicenow-triage-call): prefix 2,500, ticket 400, output 150, one call per ticket, 2,000 tickets a day (60,000 a month).

**Sonnet 5.5, no caching:**

```
input  2,900 × $2.00 / 1M = $0.0058
output   150 × $10.00 / 1M = $0.0015
per ticket                  $0.0073  → × 60,000 = $438 a month
```

**Sonnet 5.5, prefix cached, 95 percent of calls hit** (5 percent miss when traffic pauses for more than 5 minutes and pay a write):

```
hit:  2,500 × $0.10 + 400 × $2.00 + 150 × $10 = $0.00255
miss: 2,500 × $2.50 + 400 × $2.00 + 150 × $10 = $0.00855
per ticket = 0.95 × 0.00255 + 0.05 × 0.00855   = $0.00285 → $171 a month
```

**Haiku 5.5:** $0.000365 per ticket ($21.90 a month) without caching, $9.26 with it. The model choice moves the bill 20×; caching moves it about 2.5×. Which model is good enough is an [evals](../evals/) question, not a pricing one.

**Backlog with batch:** classifying 200,000 old tickets on Sonnet 5.5 batch, no caching: 200,000 × (2,900 × $1 + 150 × $5) / 1M = **$730**.

The [calculator](./cost_calculator.py) reproduces every number here (`python cost_calculator.py`).

**Interview line:** "Cost per call is input, cache writes, cache reads and output, each times its own rate. Output is 5 to 6 times input, cache reads are a tenth or less, batch halves everything. So I first find which term dominates, then pick the lever: a smaller model, caching for a big stable prefix, batch for anything nobody is waiting on, and a cap on output."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| How many token prices can one Claude call have? | Up to four: input, cache write, cache read, output (thinking is output) |
| When does a 5-minute cache write pay off? | After one cache read |
| What does batch give? | 50 percent off input and output, results later |
| Which providers charge to write a cache? | Anthropic (1.25× or 2×), and Gemini 4 from 12 Jan 2027 (1.25×) |
| Bedrock vs Claude API price for the same model? | Same on global endpoints; regional endpoints cost 10 percent more |
| Why read the price page before every quote? | Prices change often and differ 10× between generations (Haiku 5.5 input $0.10, Haiku 4.5 $1.00) |

## Interview questions

1. The client's system prompt is 8,000 tokens and traffic is 3 requests an hour. Will prompt caching save money? Which TTL would you pick?
2. Walk me through the cost of one request given its `usage` block.
3. Which workloads in a ServiceNow deployment could go to the Batch API?
4. The client must keep data in India or the US. How does that change your estimate?

## Sources

Read on 21 December 2026, except the two 5.6 sources (23 December 2026) and the Gemini price list for Gemini 4 and Helium (27 December 2026).

- [Pricing](https://platform.claude.com/docs/en/about-claude/pricing), Claude Platform docs
- [Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching), Claude Platform docs (minimum lengths, usage fields)
- [Introducing Claude Opus 5.6 and Claude Sonnet 5.6](https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6), Anthropic (list prices, fast mode), and the [Opus 5.6](https://platform.claude.com/docs/en/models/opus-5-6/overview) and [Sonnet 5.6](https://platform.claude.com/docs/en/models/sonnet-5-6/overview) overview pages (cache and batch prices)
- [Pricing](https://developers.openai.com/api/docs/pricing), OpenAI API docs, and the [gpt-6.2-sol model page](https://developers.openai.com/api/docs/models/gpt-6.2-sol)
- [Gemini Developer API pricing](https://ai.google.dev/gemini-api/docs/pricing), Google AI for Developers (now opens Google AI Studio's [pricing page](https://aistudio.google.com/docs/pricing); Gemini 4 prices and the 12 January 2027 cache-write notice)
- [Gemini Helium: fast AI for high-volume workloads](https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-helium/), Google, 18 December 2026 (Helium context window)
- [Amazon Bedrock pricing](https://aws.amazon.com/bedrock/pricing/), and the AWS Price List API offer files for AmazonBedrock and AmazonBedrockFoundationModels, us-east-1, published 11 and 18 December 2026

---

[Up one level](./README.md) · [Next: worked examples](./03-worked-examples.md) · [Tree](../learning-tree.md)
