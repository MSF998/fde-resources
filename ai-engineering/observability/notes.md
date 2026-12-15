# Observability

**Source:** FDE course, technical session 13

**Date:** 2026-07-31 | **Track:** Technical | **Session:** 13

## Key Concepts

- Open Telemetry
  - tokens consumed

- trace - api call of my app
- span - chain.invoke()
  - process within a trace

- langsmith
  - trace - one chain.invoke()

- Instrumentation
  - code wrapped around a function that records what came in and what came out.

The 5-layer monitoring model
When something's wrong, don't guess — walk layers in this order:

1. Dependency — check first, this is where symptoms show. Latency + error rate per external thing: LLM call, each tool, the chain itself. P50/P99 per component. In your code: LLM latency, check_inventory latency, create_order latency, send_confirmation latency — each separately.

2. Trajectory — the path the trace took. llm_calls_per_trace, tool_calls_per_trace, repeated-tool-call rate. Catches "nothing got individually slower, we're just doing more work per request." This is where you'd catch the repeated_inventory incident: dependency layer shows check_inventory latency is normal, but trajectory shows it got called 4× instead of 1×.

3. Decision — for each tool, was it right to call it at all. Needs eval (LLM-as-judge), not just counts — covered later.

4. Input — how much data enters each layer, in chars/tokens. campaign_agent_input_size, chain_input_size, llm_input_tokens. Catches context bloat. This is exactly your memory_explosion incident: \_bloated_history() in [order_chat.py](e:\FDE Resources\tech\sameer\langsmith\distributor-agent-core\order_chat.py) prepends 80 junk messages before the real conversation — dependency layer might look fine (LLM itself isn't "slow"), but input-layer tokens-per-trace would be huge.

5. Outcome — is each layer's output the right shape, not just "did it error." Your confirmation_failure incident (send_confirmation raises RuntimeError("SMTP unavailable")) shows up here differently than at dependency: the tool call fails cleanly (an error span), but premature_order is worse — create_order succeeds with no error at all, yet business-wise it's wrong (retailer said "not yet"). Root-level status stays green. Only outcome-layer inspection (or eval) catches it.

### Diagnose by layer

From the Thursday quiz. Start from the symptom, pick the layer, then say what to compare. The figures are illustrative.

| Symptom | Layer | What to inspect |
| --- | --- | --- |
| A campaign request suddenly costs much more, but latency and tool activity are unchanged | Input | Input tokens per trace and LLM input tokens per trace. A bloated prompt or history is the usual cause |
| Trace P99 jumps (for example 7 seconds to 24 seconds) | Dependency first, then trajectory | The slowest trace is the whole chain, not only the LLM. Compare P99 and error rate per component. Then check LLM calls and tool calls per trace to see if it simply does more work |
| P99 jumps but the execution shape barely changes | Dependency | Per-component P99 and error rate, to find the one tool or call that got slower |
| One tool (for example "send for approval") is called far more often | Decision | Compare runs by tool and tool usage rate before and after the change |
| Everything is green in LangSmith, but approval calls returned "not sent" | Outcome | A custom success-rate metric, such as the share of approval calls that really sent. Status codes do not catch this |

Habit: ask "is the LLM the only thing that could be slow?" It is not. Prompts, tools and the chain all add time.

## Questions / Gaps

- Instrumentation, trace, span, run — telemetry vocab
- 5-layer monitoring model (dependency/trajectory/decision/input/outcome)
- LangSmith custom dashboard metrics (ratio charts)
- Offline evaluation: now in [evals](../evals/evals.md#running-evals-in-langsmith)
- Online evaluation
- LLM-as-judge + rubrics
