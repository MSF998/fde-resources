# Self-hosting vs the API: GPU hours, throughput and break-even

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Read first:** [API pricing](./02-api-pricing-and-discounts.md), [GPU memory and precision](../inference/gpu-memory-and-precision.md), [inference memory](../inference/inference-memory-calculator.md)

*Question this note answers: when is running an open model on my own GPUs cheaper than paying per token, and how do I prove it before buying anything?*

## Why it matters to me

Clients, and Accenture architects, often say "just host Llama ourselves, it'll be cheaper". Sometimes it is, often it isn't, and the answer is arithmetic: the GPU bills by the hour whether or not anyone uses it, while the API bills only for tokens. I want a two-line break-even I can do on a whiteboard.

Prices are from the AWS price list (us-east-1, Linux, on-demand), read on **21 December 2026**.

## 1. What a GPU costs

**A GPU bills for every hour it runs, not every hour it works.** AWS counts a month as 730 hours.

| Instance | GPUs | GPU memory | Per hour | All month |
| --- | --- | --- | --- | --- |
| g6.xlarge | 1 × NVIDIA L4 | 24 GB | $0.8048 | $587.50 |
| g5.xlarge | 1 × NVIDIA A10G | 24 GB | $1.006 | $734.38 |
| g6e.xlarge | 1 × NVIDIA L40S | 48 GB | $1.861 | $1,358.53 |
| p4d.24xlarge | 8 × A100 | 320 GB | $21.96 | $16,029 |
| p5.48xlarge | 8 × H100 | 640 GB | $55.04 ($6.88 per GPU) | $40,179 |

Which GPU you need comes from memory first: weights plus KV cache at your real context and concurrency must fit (see [inference memory](../inference/inference-memory-calculator.md)). An 8B model in BF16 is 16 GB of weights, so it fits a 24 GB card with a small cache; a 70B model needs several cards or 4-bit weights ([quantisation](../inference/quantisation-methods.md)).

## 2. Cost per token when self-hosting

```
cost per million tokens = hourly cost ÷ (tokens per second × 3,600 × utilisation) × 1,000,000
```

- **Tokens per second** is the whole GPU's throughput with batching, not one user's speed. Batching many requests is what makes a GPU efficient ([why decode is memory bound](../inference/gpu-memory-and-precision.md#4-bandwidth-arithmetic-intensity-and-the-two-bounds)). You can only get a real number from a load test with the client's prompt lengths on the real serving engine; formula estimates are an upper bound.
- **Utilisation** is the share of paid hours the GPU is busy. An internal tool used 9 hours a day on 22 weekdays is busy 198 of 730 hours, about 27 percent.

## 3. Break-even against the API

Turn the API price into one blended price per million tokens for your workload. With an input to output ratio of R to 1 and no caching:

```
blended = (R × input price + output price) ÷ (R + 1)
break-even tokens per month = GPU cost per month ÷ blended price × 1,000,000
```

With R = 10 (RAG and agents are input heavy):

- Haiku 5.5: (10 × $0.10 + $0.50) ÷ 11 = **$0.136 per MTok**
- Sonnet 5.5: (10 × $2.00 + $10.00) ÷ 11 = **$2.73 per MTok**

| One GPU all month | Break-even vs Haiku 5.5 | Break-even vs Sonnet 5.5 |
| --- | --- | --- |
| g6.xlarge, $587.50 | 4,308 MTok (1,639 tokens/s every second of the month) | 215 MTok (82 tokens/s) |
| g6e.xlarge, $1,358.53 | 9,963 MTok (3,791 tokens/s) | 498 MTok (190 tokens/s) |
| One H100, $5,022 | 36,831 MTok (14,015 tokens/s) | 1,842 MTok (701 tokens/s) |

Read the tokens/s column as: "to break even, the GPU must serve this many tokens per second on average, all day, all month". Two conditions must both hold: the GPU can serve that rate (load test), and the client really sends that much traffic. Against a small API model the bar is very high; against a frontier-priced model it is much lower.

**Things the break-even leaves out, all on the self-hosting side:**

1. **Two of everything.** One instance has no failover. Production usually means at least two, which doubles the GPU line.
2. **Idle hours.** Scaling to zero at night saves hours but adds cold starts of minutes while weights load.
3. **People.** Someone patches drivers, upgrades vLLM, watches the GPUs and answers the 2 a.m. page. Price that time; it often outweighs the GPUs.
4. **Quality.** The open model must pass the same [evals](../evals/) as the API model. If it fails more often, retries and human fixes cost money.
5. **Caching.** If the API workload caches well, its blended price is much lower than the no-cache figure above, and the break-even rises further.

**Good reasons to self-host anyway:** data that must not leave the client's network, a fine-tuned model ([serving fine-tuned models](../inference/serving-fine-tuned-and-quantised-models.md)), strict latency control, or very high, steady volume.

## Worked example: self-hosted 8B classifier vs Haiku for ticket triage

The triage bot from [worked examples](./03-worked-examples.md#example-1-servicenow-ticket-triage-one-call-per-ticket): 60,000 tickets a month, Haiku 5.5 costs $0.000365 per ticket without caching.

**Self-hosted:** a fine-tuned 8B model on two g6.xlarge for failover = 2 × $587.50 = **$1,175 a month**, before people.

**API:** 60,000 × $0.000365 = **$21.90 a month** ($9.26 with caching).

**Break-even volume:** $1,175 ÷ $0.000365 = 3.2 million tickets a month, about 107,000 a day. Below that, the API is cheaper on hardware alone.

**A real case for comparison:** Anyscale moved coding-agent traffic from Opus 5.5 to self-hosted GLM-5.3 and found self-hosting wins only above about 29 percent utilisation against Opus list prices ([self-hosting an open model](../inference/self-hosting-open-models.md#cost)). The comparison was against a frontier model on a very high, input-heavy volume, which is why it could pay.

**Interview line:** "A GPU bills by the hour and the API bills by the token, so I compute a blended API price per million tokens for the client's input to output ratio and cache rate, divide the monthly GPU cost by it, and turn that into tokens per second around the clock. Then I check two things: can the GPU serve that rate in a load test, and does the client have that much traffic. I add a second instance for failover and the engineering time before I recommend it."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Why can a GPU be expensive at low traffic? | It bills every hour it runs, used or not |
| Self-hosted cost per million tokens? | Hourly cost ÷ (tokens/s × 3,600 × utilisation) × 1M |
| Where does tokens/s come from? | A load test with real prompts and batching; formulas only give an upper bound |
| What is usually forgotten? | Failover instances, idle hours, people, and quality differences |
| When does self-hosting make sense? | Data must stay in-network, a fine-tuned model, strict latency, or very high steady volume |

## Interview questions

1. The client has 5,000 RAG questions a day. Their architect wants to host a 70B model. Walk through your answer.
2. How does prompt caching on the API change a self-hosting break-even?
3. Utilisation is 27 percent. What can you do to raise it?
4. Which costs of self-hosting don't show up on the AWS bill?

## Sources

- AWS Price List API, AmazonEC2 offer file for us-east-1 (Linux, shared tenancy, on-demand), read 21 December 2026
- Claude prices: [Pricing](https://platform.claude.com/docs/en/about-claude/pricing), Claude Platform docs, read 21 December 2026
- [Migrating our Claude Code traffic from Opus to self-hosted GLM](https://www.anyscale.com/blog/migrating-claude-code-traffic), Anyscale, 10 December 2026, as summarised in [self-hosting an open model](../inference/self-hosting-open-models.md)
- GPU model names per instance family (L4, A10G, L40S, A100, H100) are general knowledge; the price list gave GPU counts and memory

---

[Up one level](./README.md) · [Next: AWS costs around the model](./06-aws-costs-around-the-model.md) · [Tree](../learning-tree.md)
