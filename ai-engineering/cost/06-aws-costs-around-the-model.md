# AWS costs around the model: Bedrock modes, Lambda, Fargate, AgentCore, storage and logs

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Read first:** [API pricing](./02-api-pricing-and-discounts.md), [Amazon Bedrock](../cloud/amazon-bedrock/), [deploying an AI service](../production/deployment-and-cicd.md)

*Question this note answers: on AWS, which pricing mode should the model use, and what do the services around it (compute, storage, logs) add?*

## Why it matters to me

My production stack is Bedrock, Lambda, Fargate and AgentCore. An estimate that prices only tokens misses the compute that waits for the model, the logs every trace writes, and the choice between on-demand, batch and reserved capacity on Bedrock. Clients' AWS bills arrive per service, so my estimate should too.

All prices: AWS Price List API, **us-east-1, read 21 December 2026**. Other regions differ (Mumbai, ap-south-1, is priced separately), and prices change.

## 1. Bedrock pricing modes

| Mode | Price | Use it for |
| --- | --- | --- |
| On-demand (standard), global endpoint | Same as the provider's list: Claude Sonnet 5.5 $2.00 in / $10.00 out per MTok | Default |
| On-demand, regional (geo) endpoint | 10 percent more: Sonnet 5.5 $2.20 / $11.00 | Data must stay in a geography |
| Batch | 50 percent off on-demand | Nightly backlogs, re-classification, evals |
| Flex | 50 percent off standard (Bedrock pricing page) | Work that tolerates slower, lower-priority service |
| Priority | 75 percent premium (Bedrock pricing page) | Latency-critical paths |
| Reserved (provisioned throughput) | Per hour per 1,000 tokens per minute (TPM) of capacity | Guaranteed capacity for steady traffic |

**Reserved capacity is a capacity purchase, not a discount.** My arithmetic with the price list for Claude Sonnet 4.6 (global, 1-month term): $0.18 per hour per 1,000 input TPM.

```
1,000 TPM × 60 minutes = 60,000 tokens an hour = 0.06 MTok
0.06 MTok × $3.00 on-demand input price = $0.18 an hour
```

The reserved price equals on-demand at **100 percent use** of the reserved capacity. Output is the same ($0.90 per hour per 1,000 output TPM = 0.06 × $15). The 3-month term is 10 percent cheaper ($0.162 and $0.81). So reserve only when you need guaranteed throughput and can keep it busy; any idle minute makes it dearer than on-demand.

## 2. Compute that waits for the model

**Lambda** bills memory × duration, and **duration includes time spent waiting for the model's reply.**

- $0.0000166667 per GB-second (x86; Arm is cheaper) and $0.20 per million requests. Free tier: 400,000 GB-seconds and 1 million requests a month.

```
cost = runs × seconds × GB × $0.0000166667 + runs × $0.20 / 1M
```

| Workload | GB-seconds | Cost (before free tier) |
| --- | --- | --- |
| Triage: 60,000 runs × 3 s × 0.5 GB | 90,000 | $1.51 |
| Agent: 9,000 runs × 60 s × 1 GB | 540,000 | $9.00 |

Small next to the model bill, but an agent that waits 15 minutes hits Lambda's maximum run time; long agents belong on Fargate or AgentCore.

**Fargate** bills vCPU-hours and GB-hours for as long as a task runs.

- $0.04048 per vCPU-hour and $0.004445 per GB-hour.

```
FastAPI service, 2 tasks × (1 vCPU, 2 GB) all month:
2 × (1 × 0.04048 + 2 × 0.004445) × 730 = $72.08 a month
```

**AgentCore Runtime** bills consumption: $0.0895 per vCPU-hour and $0.00945 per GB-hour on its first rates (the price list also has v2 rates of $0.1276 and $0.0169). Read the AgentCore pricing page for how it counts time a session spends waiting on I/O before you estimate an agent there. Other AgentCore lines from the same price list: Gateway $0.000005 per API invocation, long-term memory retrieval $0.0005 per retrieval.

## 3. Storage and logs

| Line | Price | Watch for |
| --- | --- | --- |
| S3 Standard | $0.023 per GB-month (first 50 TB) | Raw documents, traces, exports. Small at most client sizes |
| CloudWatch Logs ingestion | $0.50 per GB (Standard class) | Logging full prompts and responses. A 77,000-token agent trace is about 300 KB of text; 9,000 a month is about 2.7 GB, about $1.35, but log every retry and debug line and it grows fast |
| OpenSearch Serverless | $0.24 per OCU-hour | See [vector databases](./04-embeddings-and-vector-db-costs.md) |
| Data transfer out | Charged per GB | Calls to a model or vector DB outside AWS |

## Worked example: the AWS bill for the ticket agent

From [worked examples](./03-worked-examples.md#example-3-ticket-resolution-agent-a-loop-with-tools): 9,000 tickets a month on Claude Sonnet 5.5 through Bedrock's global endpoint with caching.

| Line | Monthly |
| --- | --- |
| Bedrock tokens (Sonnet 5.5, cached) | $532 |
| Same on a regional endpoint (+10%) | $585 |
| FastAPI front end on Fargate (2 × 1 vCPU, 2 GB) | $72 |
| Agent runs on Lambda (9,000 × 60 s × 1 GB) | $9 (inside the free tier if nothing else uses it) |
| CloudWatch Logs (about 2.7 GB of traces) | $1.35 |
| Vector store, pgvector on the existing database | about $0 |
| **Total, global endpoint** | **about $615** |

The model is 87 percent of the bill. That is typical for LLM systems: compute and storage are rounding errors until volumes get large, so the effort goes into tokens.

**Interview line:** "On Bedrock I start on-demand on the global endpoint, add 10 percent if data must stay regional, move anything that can wait to batch at half price, and only buy reserved throughput for steady traffic I can keep busy, because the reserved price equals on-demand at full use. Around the model I price the compute that waits for it, Lambda or Fargate, and the logs every trace writes."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Bedrock global vs regional endpoint? | Regional costs 10 percent more |
| When is reserved throughput cheaper than on-demand? | Only when nearly fully used; 1-month reserved equals on-demand at 100 percent use |
| Does Lambda bill while waiting for the model? | Yes, duration includes the wait |
| Fargate cost formula? | Tasks × (vCPU × $0.04048 + GB × $0.004445) × hours |
| Typical share of the model in the total bill? | Most of it; compute and storage are usually small |

## Interview questions

1. The client asks for provisioned throughput "to save money". What do you tell them?
2. An agent runs for 20 minutes per task. Where should it run on AWS, and how does that change cost?
3. What logs would you keep for an LLM system, and how would you stop them becoming expensive?
4. Price the same system in ap-south-1. What do you need to check?

## Sources

- AWS Price List API offer files for us-east-1, read 21 December 2026: AmazonBedrock and AmazonBedrockFoundationModels (Claude, reserved TPM), AWSLambda, AmazonECS (Fargate), AmazonBedrockAgentCore, AmazonCloudWatch, AmazonS3, AmazonES
- [Amazon Bedrock pricing](https://aws.amazon.com/bedrock/pricing/), AWS (tiers: batch, flex, priority)
- The reserved-throughput comparison and the log size estimate are my arithmetic

---

[Up one level](./README.md) · [Next: presenting an estimate](./07-presenting-an-estimate.md) · [Tree](../learning-tree.md)
