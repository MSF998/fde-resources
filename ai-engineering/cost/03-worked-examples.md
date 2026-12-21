# Worked examples: triage bot, RAG chatbot, agent

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Read first:** [Counting tokens](./01-counting-tokens.md), [API pricing](./02-api-pricing-and-discounts.md)

*Question this note answers: how do I estimate the monthly model bill for the three shapes of system I am most likely to scope?*

## Why it matters to me

These are the three systems I build or will be asked to scope as an FDE: a one-shot classifier on ServiceNow tickets, a RAG chatbot over a knowledge base, and an agent that resolves tickets with tools. Each has a different cost shape, and the same model can be cheap in one and expensive in another. Redo each table by hand once, then use the [calculator](./cost_calculator.py).

All prices are from 21 December 2026 (see [API pricing](./02-api-pricing-and-discounts.md)). Token sizes are my working assumptions; on a real project, replace them with counts from a prototype.

## The method, every time

1. **Volume:** requests per month (per day × 30).
2. **Tokens per request:** split into stable prefix, variable input, output, thinking. For chats and agents, add the growth from history.
3. **Price per request:** the formula from [API pricing](./02-api-pricing-and-discounts.md#1-the-five-token-prices).
4. **Monthly cost** = price per request × volume. Then add embeddings, vector database and compute ([embeddings and vector DBs](./04-embeddings-and-vector-db-costs.md), [AWS costs](./06-aws-costs-around-the-model.md)).
5. **Unit cost:** divide by the business unit (per ticket, per conversation). This is what the client compares with the cost of a human.

## Example 1: ServiceNow ticket triage (one call per ticket)

**Assumptions:** 2,000 tickets a day, 60,000 a month. Prefix 2,500 tokens, ticket 400, output 150, no tools, no thinking.

| Option | Per ticket | Per month |
| --- | --- | --- |
| Sonnet 5.5, no caching | $0.0073 | $438 |
| Sonnet 5.5, prefix cached, 95% hits | $0.00285 | $171 |
| Haiku 5.5, no caching | $0.000365 | $21.90 |
| Haiku 5.5, prefix cached, 95% hits | $0.000154 | $9.26 |

**By hand, Haiku without caching:** 2,900 × $0.10 / 1M + 150 × $0.50 / 1M = $0.00029 + $0.000075 = $0.000365.

**What dominates:** input. The prefix is 86 percent of the input, so caching and model choice are the levers. Output is small because the answer is a fixed JSON shape.

**Shape:** cost is linear in volume. Double the tickets, double the bill.

## Example 2: IT helpdesk RAG chatbot (a conversation)

**Assumptions:** 15,000 conversations a month, 3 turns each. Per turn: system prompt 1,200 tokens (cached), 5 retrieved chunks × 400 = 2,000 tokens (new each turn), question 50, answer 300. Old chunks are dropped from the history; only old questions and answers are kept.

| Turn | Sent | Calculation |
| --- | --- | --- |
| 1 | 3,250 | 1,200 + 2,000 + 50 |
| 2 | 3,600 | + 350 of history (one question and answer) |
| 3 | 3,950 | + 700 of history |
| **Total** | **10,800 in, 900 out** | |

**Sonnet 5.5 by hand:** system 3 × 1,200 = 3,600 cached at $0.10; the other 7,200 input at $2.00; output 900 at $10.00.

```
3,600 × 0.10 + 7,200 × 2.00 + 900 × 10.00 = 360 + 14,400 + 9,000 = 23,760 → $0.0238 per conversation
× 15,000 = $356 a month
```

Haiku 5.5: $0.0012 per conversation, **$18 a month**. Query embeddings for 45,000 questions are about $0.05 a month: negligible.

**What dominates:** the retrieved chunks (resent every turn) and output. Levers: fewer or shorter chunks (rerank and keep 3 good chunks instead of 5 average ones; see [two-stage search and re-ranking](../rag/retrieval.md#42-two-stage-search-and-re-ranking)), shorter answers, and keeping old chunks out of history. If you kept every turn's chunks in the history, turn 3 would carry 6,000 tokens of chunks instead of 2,000.

**Shape:** linear in conversations, roughly quadratic in turns per conversation.

## Example 3: ticket resolution agent (a loop with tools)

**Assumptions:** 300 tickets a day routed to the agent (9,000 a month). Prefix 5,300 tokens (2,000 system prompt, 10 tools × 300 tokens, 286 provider tool prompt, rounded). Task 800 (the ticket and user context). 6 tool calls, each 150 tokens of output and 1,500 tokens of result (KB snippets, CMDB records). Final answer 400. So 7 model calls.

**Input by hand,** using the agent formula from [counting tokens](./01-counting-tokens.md#3-growth-history-and-agent-loops) with s = 6, P + T = 6,100, o + r = 1,650:

```
(s + 1)(P + T) + (o + r) × s(s + 1)/2 = 7 × 6,100 + 1,650 × 21 = 42,700 + 34,650 = 77,350 input tokens
output = 6 × 150 + 400 = 1,300 tokens
```

One ticket sends 77,350 tokens to resolve a 800-token ticket. The tool results alone are 34,650 of them.

| Option | Per ticket | Per month |
| --- | --- | --- |
| Sonnet 5.5, no caching | $0.168 | $1,509 |
| Sonnet 5.5, incremental caching | $0.059 | $532 |
| Sonnet 5.5, caching, 1,000 thinking tokens per call | $0.129 | $1,162 |
| Opus 5.5, caching, 1,000 thinking tokens per call | $0.258 | $2,324 |

**Incremental caching** means each call reads everything the previous call sent from the cache and writes only the new tool call and result. By hand, Sonnet 5.5:

```
first call writes 6,100                         → 6,100 × 2.50  = 15,250
6 later calls read 6 × 6,100 + 1,650 × 15       → 61,350 × 0.10 = 6,135
6 later calls write 6 × 1,650                   → 9,900 × 2.50  = 24,750
output 1,300                                    → 1,300 × 10    = 13,000
total 59,135 per million                        → $0.059 per ticket
```

Cache writes are now the largest term: each new tool result is written once at 1.25× and then read cheaply. Thinking at 1,000 tokens per call adds 7,000 output tokens, which more than doubles the cached cost. (This assumes thinking blocks are dropped between calls; if they stay in the context they are also billed as input.)

**What dominates:** steps × tool result size, then thinking. Levers: fewer steps (a better plan, or deterministic code for steps that never change), trimming tool results before they go back to the model, lower effort or thinking budget, and a cheaper model for simple steps.

**Shape:** linear in tickets, quadratic in steps. A runaway loop of 20 steps costs about 6 times a 6-step run, so a step cap is a cost control as well as a safety control.

## Compare the three

| | Triage | RAG chat | Agent |
| --- | --- | --- | --- |
| Calls per unit | 1 | 3 | 7 |
| Input tokens per unit | 2,900 | 10,800 | 77,350 |
| Sonnet 5.5 cost per unit (best option above) | $0.0029 | $0.024 | $0.059 |
| Main lever | Model choice, caching | Chunks and answer length | Steps, tool results, thinking |

**Interview line:** "I size three shapes differently. A classifier is one call, cost linear in volume, so caching and model choice dominate. A RAG chat resends context each turn, so chunk count and answer length dominate. An agent resends everything each step, so cost grows with the square of steps, and caching, trimming tool results and capping steps matter most. Then I divide by the business unit and compare with the human cost per ticket."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Why does the agent cost over 20× the triage call on the same model? | 7 calls, each resending a growing history: 77,350 vs 2,900 input tokens |
| What is incremental caching? | Each call reads the previous call's prompt from cache and writes only the new part |
| Why drop old chunks from chat history? | They are resent every turn; keeping them multiplies chunk tokens by the turn count |
| Biggest cost term in a cached agent? | Cache writes of new tool results, then thinking (output) |
| What unit should the client see? | Cost per ticket or per conversation, not per month alone |

## Interview questions

1. Estimate the monthly cost of a 4-turn RAG chatbot with 10,000 users who each ask 5 questions a month. State every assumption.
2. The agent's tool results are 5,000 tokens instead of 1,500. Recompute the uncached input per ticket.
3. When would you not use the agent and keep the one-shot classifier?
4. How would you show the client the cost difference between Haiku and Sonnet without implying Haiku is good enough?

## Sources

- Prices: see [API pricing](./02-api-pricing-and-discounts.md#sources), read on 21 December 2026
- [Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching), Claude Platform docs (how cached and uncached tokens are reported)
- [Thinking pricing](https://platform.claude.com/docs/en/build-with-claude/thinking/pricing), Claude Platform docs
- Token sizes are my assumptions, not from a source

---

[Up one level](./README.md) · [Next: embeddings and vector databases](./04-embeddings-and-vector-db-costs.md) · [Tree](../learning-tree.md)
