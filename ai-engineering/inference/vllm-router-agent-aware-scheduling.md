# Agent-aware scheduling in vLLM-Router

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

My agents (EricaAgent on Bedrock AgentCore, LangGraph agents for ServiceNow ticket work) send the same long, growing prompt to the model every turn, with gaps while tools run. On a managed API that's the provider's problem and prompt caching hides it. If a client asks me to self-host an open model for agents, or when I serve several agents from local models on my PC build, the router in front of the GPUs decides whether each turn hits a warm KV cache or recomputes the whole prefix. This post shows what a router that knows about agent sessions does differently, with real numbers, and that's exactly the "how would you serve agents at scale?" question in FDE system design interviews.

**Source:** [Agent-aware scheduling in vLLM-Router](https://vllm.ai/blog/2026-12-28-vllm-router-agent-aware-scheduling), vLLM-Router Team, vLLM blog, 28 December 2026. Read in full from a stored copy dated 29 December 2026; the charts showed captions only. Picked for the daily AI engineering reading list, 30 December 2026.

**Read first:** [attention variants and mixture of experts](./attention-variants-and-moe.md) (what the KV cache is), [inference memory](./inference-memory-calculator.md), [splitting models across GPUs](./splitting-models-across-gpus.md) (replicas and data parallelism), [LLM inference techniques](./llm-inference-techniques.md) (prefix caching, prefill and decode, disaggregation)

*Question this note answers: why does a router built for single requests waste work on multi-turn agents, and what does an agent-aware router do instead?*

## Why per-request scheduling fits agents badly

- **Same text tokenised again and again.** Each turn resends a long, mostly unchanged prefix, so the CPU re-tokenises it, which delays the first token at high load.
- **Gaps between turns.** While a tool runs, the router can't see that the agent will be back, so its next turn competes with new work and its KV may be evicted.
- **Least-loaded isn't fastest.** The shortest queue may be on a replica without the cached prefix, so it recomputes. Routing only by longest prefix match overloads one replica.
- **Switching replicas loses the cache.** A turn's new KV stays where it was decoded. In the authors' simulation, rotating one session across four replicas raised uncached input tokens from 3.1% to 11.2%.

## What the router does

The post calls a session a **Program**, named by a Program ID sent with every turn (a main agent and its subagents can have separate IDs).

| Piece | What it does |
| --- | --- |
| Tokeniser cache | Two levels (exact match, then longest verified prefix), so only the new text is tokenised. Median frontend time fell from 58 to 70 ms to about 3.3 ms with mock workers |
| Admission control | One global queue for new and returning programs. A replica at its active-program limit admits no new ones. It estimates KV needed for this turn plus room to grow before letting a program in |
| Progress-TTL | After a turn, fits a log-normal curve to recent gaps between turns and holds the program's capacity for the time with the best expected payoff, capped at 10 s by default. Then the program pauses and frees its slot |
| KV-aware balancing | Workers publish KV events over ZeroMQ, the router keeps a prefix index per replica and scores each replica by extra work needed plus work already in flight, including tiered caches (GPU vs host memory) and attention types |
| Session affinity | A Program ID maps to one replica (or one decode replica when prefill and decode are split). It doesn't pin KV blocks, so reuse still needs the prefix to be resident |
| Fairness | Long-waiting requests get priority, a program at its consecutive-turn limit yields once, small prefills can go first with ageing so big ones don't starve |

Division of work: the **engine** owns physical KV blocks and eviction; the **router** owns only logical capacity.

## The numbers

Replay of AgentX Full (393 sessions, 98,827 requests) on DeepSeek-V4.1-Flash with vLLM 0.32.0. Baseline is vLLM-Router 0.1.15 with consistent hashing. One replay per point.

| Setup | Result vs baseline |
| --- | --- |
| H20-3e, colocated, 128 concurrent | Mean time to first token 21.23 s to 15.65 s; engine queueing 19.58 s to 8.52 s; throughput flat (+0.14%) |
| H20-3e, colocated, 64 concurrent | Throughput +5.51% |
| Ascend 910C, colocated, 64 concurrent | Throughput +25.47%; mean end-to-end 52.09 s to 38.31 s |
| H20-3e, prefill/decode split, 128 concurrent | Throughput +2.28%; mean time to first token 41.30 s to 37.64 s; end-to-end 8.86% lower |

Prefix hit rate was about 95% for both, so the gain is mostly from **queueing and admission**, not from more cache hits. On H20-3e the win is latency, not throughput.

## Turning it on

```bash
vllm-router --worker-urls ... --enable-program-scheduling --policy kv_aware
```

Then send the same `vllm_xargs.agentic_context.program_id` (for example `task-1:agent-1`) on every turn of one agent. Program scheduling was merged later in vLLM-Router PR #797.

## Limits of the evidence

- One replay per configuration, and the compared systems (Dynamo, SMG) differ in protocol, tokeniser cache and policy, so no single feature is isolated.
- Patched experimental builds; Ascend tested only colocated.
- Mixed results: time per output token was higher at 128 concurrent, Dynamo had lower median first-token time for follow-ups, SMG was faster at low load, and P99 was sometimes worse.
- The replica-switching simulation ignored eviction.

## What this means for an FDE

- **Send a session ID.** Whatever serving stack a client uses, pass a stable session or program ID per agent so the router can keep turns on one replica. It's free and the post shows why it matters.
- **Agents are a different workload.** Capacity plans for chat (independent requests) underestimate agents, whose tool gaps and growing context make admission and retention the real bottleneck.
- **Measure queueing, not just throughput.** Agent latency is dominated by waiting, so report time to first token and queue time by turn.

## Quick self-check

1. Why does rotating an agent across replicas raise uncached tokens even when every replica has prefix caching?
2. What does Progress-TTL trade off, and why a cap of a few seconds?
3. If prefix hit rate stayed at 95%, where did the 26% end-to-end gain on Ascend come from?
