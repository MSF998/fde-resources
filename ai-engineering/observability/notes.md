# Observability

**Source:** FDE course, technical session 13

**Read first:** [Agentic AI](../agents/01-what-an-agent-is/01-what-is-an-agent.md). See the [learning path](../learning-tree.md#the-learning-path).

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

### The default LangSmith dashboard and its limits

From the Tuesday monitoring session, using a "campaign copilot" agent (Gradio front end, FastAPI back end, a tool loop that calls an LLM, which asks for tools such as cluster context, trend search and send-for-approval).

**Shape of the trace.** One conversation turn is one trace (the root run, `campaign_agent`). Under it sit the chain, the tool loop, each LLM call and each tool call. Only code you have instrumented becomes a span, so unwrapped steps (loading history, rendering the prompt) are invisible. LangChain reports tokens and cost to LangSmith itself, so no price table is needed.

**What the default dashboard gives you:** trace count, trace latency (P50 and P99), trace error rate, LLM calls, cost and tokens (total and per trace), run count by tool, median latency by tool, error rate by tool. Everything is **aggregated over time** (per hour or per day), and "per trace" values are a total divided by the number of traces in that window, with P50, P90 and P99 taken across those windows. A dip on a chart often just means no one used the app.

| Gap | Why it hides problems |
| --- | --- |
| No LLM calls or tool calls **per trace** | A 45 second trace with LLM P99 of 4.5 seconds and tool latency of 2 seconds looks healthy, but may be five LLM calls and six tool calls in a loop |
| Median latency by tool | A tool that takes 25 seconds now and then does not move the median. Add P90 and P99 |
| No output size per tool call | A large tool result slows the next LLM call, but no chart shows it |
| Errors only at status level | A tool that "succeeds" with the wrong result is green |
| One user's journey | Use the **Threads** view (group by `thread_id` in metadata) for cost and time across a whole conversation |

You can group any chart by metadata such as model, prompt version, cluster ID or request type. That is the hook for A/B testing prompts and RAG settings later.

### Worked diagnoses

Both start from "the dashboard looks normal, so what is missing?"

| Problem | Reasoning | Root cause |
| --- | --- | --- |
| Trace latency is 40 to 50 seconds, but LLM and tool latency look normal | Dependency layer shows no single slow part, so go to trajectory. Compare slow traces with normal ones: LLM calls per trace 5.4 vs about 1.8, tool calls per trace 6.2, repeated-tool rate 48% vs 5% | **Trajectory expansion.** Nothing got slower, the request did more work (a loop of LLM call, tool call, LLM call...). The search-trends tool was the one repeated, found in the decision layer by runs per tool |
| Search tool looks healthy but some requests are slow | Median hides outliers, so add P90 and P99. If those are normal too, check **output size per tool call** and LLM input tokens per call | Either the external API has rare slow calls (their problem, but you must see it) or the tool returns so much text that the next LLM call is slow (input layer) |

Other causes raised by students and worth keeping: queued tool execution on a busy CPU (the span records execution time, not queue time), a guardrail step after the model, and a database call outside the traced steps.

**How to split slow from normal:** in the chart's filters, add a latency filter such as "greater than 10 seconds", and read the same per-trace metrics for both groups.

### Metric catalogue by layer

A starting list, not all of it needed. Create only the metrics that help diagnose your own application, and layer them by component (trace, chain, LLM, tool).

| Layer | Question | Example metrics |
| --- | --- | --- |
| Input | How much goes into each component? | Input size of the agent and of the chain (characters or words), LLM input tokens per call, input tokens per trace, input token cost per trace |
| Trajectory | What path did one request take? | Chain calls per trace, LLM calls per trace, tool calls per trace, tool calls per chain, repeated-tool rate (P90 and P99 for each) |
| Decision | Which components were chosen, and rightly? | Runs by tool (or by sub-agent in a multi-agent system). Whether the choice was right needs an eval: a golden dataset or an LLM judge |
| Dependency | How do the components we rely on behave? | P50 and P99 latency of the trace, chain, LLM and each tool, LLM and tool time per trace, error rate per dependency (failed calls divided by total calls in the window) |
| Outcome | Is each output in the right shape, and is the result good? | Trace failure and success rate, custom business metrics such as approval-send success, output validity per layer, and final answer quality (evaluation) |

Start diagnosis at **dependency** (that is where symptoms show), then trajectory, then decision, input and outcome as the clues lead. The session listed the layers in a different order (input, trajectory, decision, dependency, outcome) when building the metric catalogue. The order for investigating is the one in the model above.

### Building a derived chart in LangSmith

Clone the default dashboard rather than starting blank. Add a chart, choose the project, then pick a metric and filters. A **ratio** chart divides one filtered metric by another.

| Chart | Numerator | Denominator |
| --- | --- | --- |
| Input tokens per trace | Sum of input tokens, filtered to root runs (`is trace`) named `campaign_agent` | Run count with the same filter |
| Input tokens per LLM call | Sum of input tokens with run type LLM | Run count with run type LLM |
| Trace success rate | Count of traces with status success | Count of all traces. (1 minus the error rate gives the same number) |

Custom metrics that LangSmith cannot derive (such as approval-send success, or repeated-tool rate) must be recorded from your own code, with a decorator or an `observability.py` wrapper. That was left for the next session. LangSmith charts cannot be written as queries, so a team that wants query-driven dashboards sends the same telemetry to Prometheus and Grafana. Keep to about two dashboards: one for application health and one for AI process health.

### Practice project: the distributor agent

From the Saturday build day. A customer-service agent for retailers, built with FastAPI (the API) and Gradio (a test chat). It authenticates a retailer (ID plus the last four digits of the mobile number) with an `authenticate_retailer` tool, checks inventory, and places orders. Read the trace to understand it: each turn is one `order_agent` run, with LLM calls and tool calls under it, and the thread view shows the whole conversation.

**How the exercise works**

1. Create a new LangSmith project, put its API key and project name in `.env`, and set tracing to true. Use the new project's key, not the old one. If you get responses but no traces, check the project name and key first.
2. Run a deliberately broken version of the API (`problem_monitoring_1.py`, then `_2`).
3. Hit it with the Locust load tool: choose a number of users, a ramp-up rate and a run time. More users burn more tokens and can trigger LLM rate limits, so keep it small.
4. Open the dashboard and answer three questions: what is going wrong, how did you trace it, and which custom metrics would you create.
5. The instructor kept the answers back so students would reason from the layers. Replies were sent privately so others were not biased.

| Symptom given | What was injected | Layer and metric to watch |
| --- | --- | --- |
| Normal orders became much slower. Database and inventory dashboards look fine. Find the responsible layer and prove it | A memory explosion: the history is bloated with junk messages before each call (this is the `memory_explosion` incident above) | Input layer first: input tokens per trace and LLM input tokens. Trace P99 above 21 seconds in the dashboard. A student also found a built-in 4 second sleep, so check dependency latency too |
| The order service works, but the infrastructure team sees unusually high inventory traffic. Find where the duplicate work comes from | The inventory tool is called repeatedly (the `repeated_inventory` incident) | Trajectory layer: tool calls per trace and repeated-tool-call rate. Dependency latency would look normal |

Five scenarios exist in total. The rest were given as homework, with the exact custom metrics and the final dashboard to be sent later. Evaluation questions came as extra homework. A full hackathon on evaluation and monitoring was planned.

**Tips from the session**

- Monitoring is about spotting a failure and where it comes from, not about building a perfect agent.
- You will be asked about runs, traces and filters in interviews: "this is the problem, how would you evaluate or monitor it?" Be ready to name the filter and the field.
- Use a coding agent to help with setup, and spend the time on understanding the process.
- An LLM rubric judge you built earlier is evaluation, not monitoring. Keep them apart.

## Questions / Gaps

- Custom metrics from code (decorator or `observability.py`), such as repeated-tool rate and approval-send success: promised in the session, not yet covered
- Alerts: skipped in the session
- Decision-layer quality (was this tool call right?) needs evals: see [evals](../evals/evals.md#choosing-rubrics-four-layers-plus-tool-use)
- Offline evaluation: in [evals](../evals/langsmith-evals.md#offline-evaluation-dataset-target-evaluators). Online evaluation and LLM judges: in [evals](../evals/langsmith-evals.md#online-evaluation-with-an-llm-judge)
- Langfuse and Arize Phoenix were named as alternatives with the same concepts, but not demonstrated

## Notes

- **Corrected:** the instructor said "P90 is the average of" the values. P90 is the value below which 90% of observations fall, not an average. He also said "P150" for the median once, meaning P50.
- **Corrected:** the transcript is garbled where LangSmith is called open source. LangSmith is a commercial LangChain product. Langfuse is the open-source alternative, and Arize Phoenix is another.
- **Added:** the "Diagnose by layer" table, the metric catalogue and the chart recipes are organised from the session. The figures in the worked diagnoses (5.4 vs 1.8 LLM calls, 6.2 tool calls, 48% vs 5% repeated) are the instructor's illustrative numbers, not measurements.
- **Judgement call:** the instructor said a prompt instruction such as "do not delete anything" is not reliable for a coding agent. Deterministic hooks that block commands (for example `rm`) and read-only sandbox permissions on a data folder are the safeguards he recommended. This is an aside to the monitoring session and is not developed here.
- **Left out:** the setup chatter for the campaign copilot (email tool, `.env` values), and the housekeeping about recordings.

[Observability](./README.md) · [Home](../../README.md)
