# Self-hosting an open model behind a coding agent: what it took and what it saved

**Source:** [Migrating our Claude Code traffic from Opus to self-hosted GLM](https://www.anyscale.com/blog/migrating-claude-code-traffic), Kunling Geng, Xing Fang, Seiji Eicher and colleagues, Anyscale, 10 December 2026. Found via The Daily Diff (tdd.cat), 2026-12-15.

**Read first:** [Production architecture: what is still missing](../production-architecture-layers.md#8-what-is-still-missing) (the AI gateway), [Amazon Bedrock: model selection](../cloud/amazon-bedrock/model-selection.md#key-concepts), [Claude Code as a harness](../agents/harness-engineering/claude-code.md), [Prompt caching](../observability/applied-ai-06-productionization-and-gotchas.md#prompt-caching).

Anyscale's AI coding bills were rising, so it moved a large share of its engineers' Claude Code text traffic from Claude Opus 5.5 to a self-hosted open-weight model, GLM-5.3, while keeping Opus for images, documents, explicit requests and fallbacks. The post is useful because it is honest on both sides: the open model is clearly weaker on hard tasks, self-hosting only wins on cost above about 29 percent GPU utilisation, and most of the engineering work went into keeping prompt caches warm.

## The architecture

```mermaid
flowchart LR
    CC[Claude Code, unmodified] --> L[Launcher sets gateway URL]
    L --> GW[LiteLLM gateway, rule-based router]
    GW -->|session pinned in Redis, 24 h| R[Ray Serve LLM, KV-aware router]
    R --> G1[GLM-5.3 replica: 8x B200, vLLM]
    R --> G2[GLM-5.3 replica: 8x B200, vLLM]
    GW -->|images, documents, explicit ask, errors, too long| O[Claude Opus 5.5 via the user's own login]
```

| Piece | Choice |
| --- | --- |
| Client | Claude Code, unchanged, pointed at the gateway by a launcher |
| Gateway | LiteLLM with rule-based routing. Each session's backend is pinned in Redis for 24 hours, renewed on each message, to keep caches warm |
| Serving | Ray Serve LLM with vLLM 0.31.0 on Anyscale Services |
| In-cluster routing | KVAwareRouter sends a session to the replica that already holds its prefix |
| Model | GLM-5.3 in NVFP4 (4-bit) weights, FP8 KV cache, 1M-token context |
| Hardware | NVIDIA B200 nodes, 8 GPUs each, tensor parallelism 8 with expert parallelism |

## Quality: real gap, narrowed by workflow

| Benchmark | GLM-5.3 | Opus 5.5 |
| --- | --- | --- |
| Humanity's Last Exam (with tools) | 62.5 | 67.7 |
| AutomationBench | 48.2 | 40.0 |
| Artificial Analysis Intelligence Index | 32 | 59 |
| Arena Agent Index rank | #35 | #2 |
| Internal eval, 50 real tasks (mean judge score) | 6.3 / 10 | 8.5 / 10 |

The internal eval used tasks from engineers' real Claude Code sessions, graded blind by three Claude judges, which the authors note may favour Opus. Their reading: GLM handles routine software engineering well, while hard system design and multi-system bugs still favour Opus. Many engineers keep Opus as the main agent and use GLM for subagents.

## The engineering work

**1. KV cache capacity.** GLM uses multi-head latent attention (MLA), whose KV cache is copied to every GPU under tensor parallelism. One 8-GPU replica held only about 1.84M unique tokens, and about a dozen active sessions caused evictions within minutes. Turning on **decode context parallelism** (DCP=8) in vLLM shards the cache across GPUs instead, raising capacity to about 15.5M tokens per node (7.6x in a single-image test). In a 40-session, 90-minute test (together with doubling concurrent sequences and a vLLM upgrade):

| Metric | Before | After |
| --- | --- | --- |
| Prompt cache hit rate | 31 to 73 percent | 91 to 96 percent |
| Time to first token, p50 | 53 to 135 s | 1.0 to 3.8 s |
| Completed requests | baseline | 2.2x |

CPU KV offload (up to 1.3 TiB per replica) stayed on for longer sessions.

**2. Routing that silently was not cache-aware.** vLLM emitted KV events in 512-token blocks (64 × DCP), but the router expected 64-token blocks and dropped them: 25,101 dropped events, while the router still reported it was in KV mode and was really routing on load only. Fixing the block size brought dropped events to 0, with 26 percent more requests processed and 35 percent more output tokens per second in a 120-session A/B test. The fix went upstream to Ray. Further tuning: a higher prefill load weight cut p90 time to first token from 13.1 s to 7.2 s, and raising concurrent sequences from 48 to 96 cut it from 29.9 s to 7.8 s at 96 sessions, with median inter-token latency up only 3.4 ms.

**3. Load testing like the real client.** A closed-loop generator imitated Claude Code (quota probes, MCP handshakes, status polls, agent loops, 29 edge cases) from 5 to 200 sessions on two replicas. Targets: p90 time to first token at most 10 s, median inter-token latency at most 50 ms.

- Inter-token latency went from 25 ms at 5 sessions to 68 ms at 200 per chunk of about 2.3 tokens (about 11 to 30 ms per token), under target.
- Time to first token rose sharply around 190 sessions.
- Multi-token prediction with 3 draft tokens instead of 5 gave 10.9 percent more output throughput and 14 percent lower median inter-token latency.
- Gateway overhead was 3 ms at p50.

**4. Making the model fit the client.**

- **Permission checks:** Claude Code's auto mode runs two safety checks (about 2K and 10K tokens). GLM at default settings spent its budget reasoning and timed out. Low reasoning effort for both brought them to 1 to 2 s while still flagging dangerous actions.
- **Effort levels:** Claude Code has five (low, medium, high, xhigh, max), GLM has three. The gateway maps them (medium to high, xhigh to max) and sends the result as reasoning effort.
- **Images and documents:** GLM is text only, so any request with image or document blocks, even inside tool results, goes to Opus. After the user's next prompt, old images are replaced with a text placeholder so one screenshot does not pin a session to Opus.

## Cost

| Per million tokens | Opus 5.5 | GLM-5.3 API (list) | Self-hosted GLM-5.3 |
| --- | --- | --- | --- |
| Cache read | $0.20 | $0.26 | GPU-hours |
| Uncached input | $4.00 | $1.40 | GPU-hours |
| Output | $20.00 | $4.40 | GPU-hours |
| **Effective blended** | **$0.58** | **$0.35** | **$0.17** |

- The blend assumes a 95 percent cache-hit rate and 142 input tokens per output token, based on public Claude Code traces (117:1 to 269:1). Coding agents are input-heavy, so cache-read price dominates.
- Self-hosting: $5.50 per GPU-hour (one-year reserved), 96 concurrent sessions and 64.3 output tokens per second per GPU, at 100 percent utilisation, gives about $0.17. That is up to 3.4x cheaper than Opus (71 percent less).
- **Break-even:** above about 29 percent utilisation against Opus list prices, and about 48 percent against the GLM API.
- Anyscale estimates 5 to 10 busy hours per weekday (15 to 30 percent of the week), which straddles the Opus break-even. Planned fixes: scheduled scaling (new replicas take minutes to load), scaling to zero nights and weekends (about two-thirds fewer GPU-hours), and running background agents and evals off-peak.

## Limits the authors state

- The quality gap is real on hard, frontier tasks, and the internal judges are Claude models.
- Cost depends on high utilisation and on cache entries not timing out.
- Benchmarks mix vendor-reported and independent figures.
- Capacity numbers come from replayed traces, not live traffic.

## What this means for an FDE

1. **Do the break-even before recommending self-hosting.** Blended price per million tokens (with the client's cache-hit rate and input to output ratio) against GPU-hour cost at realistic utilisation. Office-hours usage often lands near break-even.
2. **Route, do not replace.** A gateway that sends routine text to a cheaper model and hard, multimodal or failed requests to a frontier model keeps quality where it matters.
3. **Pin sessions and route by cache.** For agent workloads, prompt cache hit rate drives both cost and time to first token. Verify the cache-aware router is really using cache events, since it can fail silently.
4. **Size the KV cache for concurrent long sessions,** and check how the model's attention type behaves under tensor parallelism.
5. **Load test with the real client's traffic shape** (probes, handshakes, tool loops), with explicit latency targets.
6. **Map client features explicitly:** reasoning effort levels, safety checks that need low latency, and modalities the open model lacks.

**Interview line:** "Anyscale cut coding-agent cost up to 3.4x by routing Claude Code text traffic to self-hosted GLM through a LiteLLM gateway, keeping Opus for hard and multimodal requests. The wins came from cache hit rate: session pinning, KV-aware routing and sharding the KV cache. But self-hosting only beats the API above about 29 percent utilisation, so I always do the break-even first."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Why keep Opus at all? | Images and documents, explicit requests, fallbacks, and hard tasks where GLM scores lower |
| What was the biggest performance fix? | Sharding the MLA KV cache with decode context parallelism: about 1.84M to 15.5M cached tokens per node |
| Why pin sessions to a backend? | To keep the prompt cache warm, which drives cost and time to first token |
| What silent failure did they find? | The router dropped KV events due to a block-size mismatch and fell back to load-only routing |
| When does self-hosting pay off here? | Above about 29 percent utilisation versus Opus list prices |
| How were Claude Code's effort levels handled? | The gateway mapped five levels onto GLM's three |

## Sources and changes

- **From the article:** everything above unless marked.
- **Added by me:** the diagram, the grouping into tables, the "What this means for an FDE" section, the interview line and the Q&A. The article's cache-write row ($5.00 for Opus, none for GLM API) is left out of the cost table for brevity.
- The page suggests readers replicate the setup with an Anyscale agent skill; that is the vendor's own tooling and was not used.

---

[AI engineering](../README.md) · [Home](../../README.md)
