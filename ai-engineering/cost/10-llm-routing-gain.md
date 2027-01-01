# 10. Where does LLM routing gain come from?

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

"Route each request to the cheapest model that can handle it" is one of the first cost ideas a client hears, and one I list in [monitoring and cutting cost](./08-monitoring-and-cutting-cost.md). This paper asks what a per-question router actually adds over something much simpler: picking one model per task type (say, one model for password resets and another for network incidents) at the same average cost. On most benchmarks it adds almost nothing. For a ServiceNow deployment, that means I should first try "one model per ticket category", measure it, and only build a router if it clearly beats that baseline. It is also a sharp interview answer when someone proposes routing to cut cost: "compared with what baseline?"

**Source:** [Where Does LLM Routing Gain Come From? A Recoverability Plateau in Query-Based Routing](https://arxiv.org/abs/2612.44314), Guanghui Wang, Peiyang He, Shun Ao and 11 co-authors, arXiv 2612.44314, submitted 28 December 2026. Extended version of an AAAI-27 paper, 41 pages, code at [guanghui0607/routing-gain-decomposition](https://github.com/guanghui0607/routing-gain-decomposition). **Only the arXiv abstract page was read** (stored copy dated 30 December 2026). The paper body and the code were not opened, so the method details below come from the abstract and my own explanation. Picked for the daily AI engineering reading list, 1 January 2027.

**Read first:** [statistics for evals](../evals/statistics-for-evals.md) (confidence intervals), [benchmarks and contamination](../evals/benchmarks-and-contamination.md), [monitoring and cutting cost](./08-monitoring-and-cutting-cost.md) (routing as a lever), [concepts at scale: route by intent](../production/concepts-at-scale.md#5-route-by-intent). Optional, later: [decision models](../inference/decision-models.md), which are one way to build a router.

*Question this note answers: when a router picks a model per question, how much of its gain over one fixed model is really from routing, and what baseline should you compare it to?*

## Five ways to pick a model

| Policy | What it does | Information it uses |
| --- | --- | --- |
| Best single model | One model for everything, the best one within budget | None |
| Fixed mixture | A fixed share of traffic to each model | None per question |
| Task policy | One model per task type, chosen on training data | The task label |
| Query router | A model chosen for each question | The question itself |
| Per-question oracle | The model that actually got each question right, at matched cost | The recorded answers (not possible in production) |

The paper's point: most published routers are compared with the first two. The fair baseline is the task policy, at the router's own average cost.

## The claims (from the abstract)

| Comparison on LLMRouterBench, same mean cost | Router's gain |
| --- | --- |
| vs best affordable single model | +9.28 points |
| vs fixed mixture | +4.51 points |
| vs task policy | +0.19 points (median over budgets); approx. 95% CI −1.18 to +1.56 over 8 splits × 3 fits |

- On RouterBench, FusionBench and SPROUT, the task policy matches or beats the router's average accuracy.
- Among fine-tuned encoders and ten published routers, the largest estimated gain over a task policy on LLMRouterBench is 1.15 points.
- The per-question oracle beats the task policy by 10 to 20 points at matched cost on all four benchmarks. So there is real headroom in choosing per question, but the routers tested capture very little of it.
- Equivalence testing: the data support "the difference is within 2 points"; at 1 point the test is inconclusive.
- Their recommendation: always report a router's gain over a training-selected task policy at the router's mean cost.

## Reading the numbers

- **+9.28 over one model sounds like a win, but most of it comes from knowing the task type.** Once the baseline knows the task, the router's extra is +0.19, and the confidence interval includes zero.
- **Equivalence testing, in my words:** an ordinary test asks "is there a difference?". An equivalence test asks "can we rule out a difference bigger than X?". Here they can rule out more than 2 points but not more than 1.
- **The 10 to 20 point oracle gap** is the prize for a router that truly understands which questions are hard. Today's routers don't reach it; a better signal per question might.

## What to be careful about

- I read only the abstract; the paper body, features and router details weren't checked.
- Results are on public routing benchmarks with recorded model outputs, not on a live enterprise workload with latency, fallbacks and tool calls.
- "Task" needs a label. In production you may have to infer it, and a wrong task label is itself a routing error.

## What this means for an FDE

- **For a ServiceNow deployment, start with a task policy:** the ticket's category or assignment group already exists, so map each to the cheapest model that passes its evals. That is a lookup table, not a new model.
- **Build a per-ticket router only if it beats that table** on your own eval set, at the same average cost, with a confidence interval that excludes zero.
- **When a vendor shows a router's savings,** ask whether the baseline was one model for everything or one model per task type.
- **Keep the oracle number as a ceiling:** run every model on a sample of tickets once; the gap between the best-per-ticket and the best-per-category tells you whether a router is worth exploring at all.

## Quick self-check

1. Why is "one model per task type" a stronger baseline than "the best single model"?
2. The router beats the task policy by 0.19 points with a 95% CI of −1.18 to +1.56. What do you tell the client?
3. What does the 10 to 20 point oracle gap tell you, and why can't you use the oracle in production?
4. Design the baseline you'd measure before proposing a router for EricaAgent.
