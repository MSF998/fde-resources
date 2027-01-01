# Cost estimation

How to work out what an AI system will cost before building it: tokens per request, price per token, volume, and everything around the model. Every note has worked examples to redo by hand, and the [calculator](./cost_calculator.py) reproduces them.

**Read first:** [Tokens, IDs and decoding](../foundations/tokens-ids-and-decoding.md). The self-hosting note also leans on [GPU memory and precision](../inference/gpu-memory-and-precision.md) and [inference memory](../inference/inference-memory-calculator.md).

**Prices were read on 21 December 2026** from the providers' own price lists. They change often; check the pricing pages before you quote a client.

## The method in one line

```
monthly cost = volume × (input × input price + cache writes × write price
                         + cache reads × read price + output × output price)
               + embeddings + vector store + compute + logs
```

## Index

Read in this order.

| Open | What it covers |
| --- | --- |
| 1. [Counting tokens](./01-counting-tokens.md) | Words to tokens, what is inside one request, why chats and agents grow with the square of turns, thinking tokens |
| 2. [API pricing](./02-api-pricing-and-discounts.md) | Input, output, cache write and read prices, batch, flex, priority, data residency; prices for Claude, OpenAI, Gemini and Bedrock |
| 3. [Worked examples](./03-worked-examples.md) | A ServiceNow triage bot, a RAG chatbot and a ticket resolution agent, priced by hand |
| 4. [Embeddings and vector databases](./04-embeddings-and-vector-db-costs.md) | Embedding a corpus, vector storage size, four ways vector stores charge |
| 5. [Self-hosting vs the API](./05-self-hosting-vs-api.md) | GPU hours, throughput, utilisation and break-even |
| 6. [AWS costs around the model](./06-aws-costs-around-the-model.md) | Bedrock on-demand, batch and reserved; Lambda, Fargate, AgentCore, storage and logs |
| 7. [Presenting an estimate](./07-presenting-an-estimate.md) | Assumptions, low, expected and high scenarios, sensitivity, a template for proposals |
| 8. [Monitoring and cutting cost](./08-monitoring-and-cutting-cost.md) | Usage fields, dashboards, budgets, and the levers that cut cost |
| 9. [Coding agent ROI: cost per merged PR](./09-coding-agent-roi-cost-per-merged-pr.md) | Tying coding agent spend to merged PRs per task type, the share that never ships, model choice and outliers |
| 10. [Where LLM routing gain comes from](./10-llm-routing-gain.md) | A per-question router barely beats one model per task type at the same cost (+0.19 points, CI includes zero); the baseline to demand before building a router. Read after statistics for evals (phase 7) |
| [Cost calculator](./cost_calculator.py) | `python cost_calculator.py` prints every worked example; edit `PRICES` when prices change |

## Check yourself

Answer from memory, then open the notes.

1. A request has a 2,500-token system prompt, a 400-token ticket and a 150-token answer. What does it cost on Sonnet 5.5 with and without caching?
2. Why does a 10-step agent cost far more than 10 one-shot calls?
3. When does a 5-minute cache write pay for itself?
4. What has to be true for a self-hosted GPU to beat the API?
5. Why is Bedrock reserved throughput not a discount?
6. What do you show a client instead of a single monthly number?

## Related

- [Prompt caching](../production/applied-ai-06-productionization-and-gotchas.md#prompt-caching) and [cost attribution](../production/applied-ai-06-productionization-and-gotchas.md#observability-and-cost-attribution)
- [Self-hosting an open model behind a coding agent](../inference/self-hosting-open-models.md#cost), a real break-even
- [Costing and pricing](../../consulting/costing/) and [ROI](../../consulting/roi/) for the commercial side

---

[Up one level](../README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
