# Coding agent ROI: cost per merged PR

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

As an FDE, after the cost estimate comes the harder question from the client's engineering lead: "we spend this much on coding agents, was it worth it?" This article gives a method I can reuse: tie agent spend to merged pull requests, per type of work, and look hard at the spend that never ships. LangChain found that about half of its own Claude Code spend never landed in a PR, which is a number worth quoting. Two of its figures come from Accenture research, about how few companies can price a business outcome and how often an expensive model is used when a cheaper one would do, which gives me something to talk about from my own employer's side. The same thinking applies to my ServiceNow ticket AI work: cost per resolved ticket is the ticketing version of cost per merged PR.

**Source:** [5 Questions Engineering Leaders Should Ask to Drive ROI](https://www.langchain.com/blog/engineering-leaders-roi), Alexander Lunev, LangChain blog, 29 December 2026. Read from a stored copy dated 30 December 2026. The text loaded in full; the header image did not, and the article links to Menlo VC, Accenture and Amazon sources that I did not open, so their figures here are as LangChain reports them. Picked for the daily AI engineering reading list, 31 December 2026.

**Read first:** [monitoring and cutting cost](./08-monitoring-and-cutting-cost.md), [tracking every LLM request](../observability/tracking-every-llm-request.md) (you can't attribute spend you didn't record), [presenting an estimate](./07-presenting-an-estimate.md)

*Question this note answers: how do I show a client whether their coding agent spend paid off, and where it was wasted?*

## The idea in one paragraph

Total spend and tokens per engineer say nothing about value. LangChain's answer is to measure spend against an outcome. The ideal unit is **cost per completed task**, but the closest one you can measure today is **cost per merged pull request**, because a merged PR is shipped code. The catch is that agent spend and PRs live in different systems, so you have to join them, and you have to do it **per task type** (feature, bug fix, investigation), not as one average. The author calls the metric "directional": good for spotting waste and outliers, not a precise value.

## The five questions

| Question | What to do |
| --- | --- |
| 1. Where did the money go? | Split spend by work type: features, bug fixes, investigation, and spend with no identifiable outcome |
| 2. What did a merged PR cost? | Cost per merged PR within each task type |
| 3. How much was wasted? | Spend with nothing to show: closed or rejected PRs, threads tied to no work. LangChain classifies this into useful investigation versus no-return work, and checks whether it supports roadmap work or personal projects |
| 4. Are people using the right model? | Match model to task. Org-level default models are the practical lever now; LangChain is testing automatic routing per task |
| 5. Where is spend concentrating? | Attribute by team, repo, user and agent; compare teams doing similar work and review outliers, such as one PR that cost over $1,000 |

## Numbers worth remembering

All as the article states them.

| Figure | Source |
| --- | --- |
| About half of LangChain's Claude Code spend never lands in a PR, mostly investigation such as exploring a repo or Q&A | LangChain, internal |
| Coding is among the largest enterprise AI expenses, "reaching $34B in 2026" | Menlo VC |
| "Only 35% of companies can compute cost per business outcome", even for their largest AI use case | Accenture |
| Of over 9,000 tasks, about 90% didn't need a frontier model, and 54% of requests ran on a more expensive model than needed | Accenture |
| Two teams with similar work, one shipping as much as the other at three times the cost | LangChain example |
| Token counts, adoption and lines changed are flawed targets, because outcomes are delayed and hard to isolate | Amazon's guidance to its engineers, 27 October |

## How I'd compute it

The article gives no formula, so this is my own framing of what it describes:

```
cost per merged PR (task type T) = agent spend on threads linked to merged PRs of type T
                                   ÷ number of merged PRs of type T

no-PR share = agent spend linked to no merged PR ÷ total agent spend
```

To link the two systems you need a key that both share: a branch name, a PR number or a ticket ID recorded in the agent's trace metadata. With traces in LangSmith or any request log (see [tracking every LLM request](../observability/tracking-every-llm-request.md)), the join is one query. Without that key, attribution is guesswork, which is likely why so few companies can do it.

Report both numbers. A low cost per merged PR with a high no-PR share can mean engineers are using the agent mainly to explore, which may be fine; the classification in question 3 tells you which.

## How it fits with what I already know

- [Monitoring and cutting cost](./08-monitoring-and-cutting-cost.md) tells me how much each request cost; this tells me whether a group of requests was worth it.
- Question 4 is the same lever as model routing in that note: default to the cheaper model, escalate when the task needs it.
- The bounded-task point (well-specified tasks cost less than open-ended exploration) matches what [loop engineering](../agents/07-harness/05-loop-engineering.md) says about giving an agent a clear finish line.

## Using it with a client

1. Before rollout, agree the unit: merged PRs for coding agents, resolved tickets for a ServiceNow agent.
2. Make sure every agent run records the key that links it to the outcome.
3. After a month, show spend by task type, cost per outcome, the no-outcome share and the top outliers.
4. Turn the outliers into coaching: LangChain compares prompts from its cheapest and most expensive PRs.

## Limits

- One company's numbers, from a vendor that sells tracing and agent tooling.
- A merged PR isn't a measure of quality or business value; the article lists output quality and business outcomes as later steps.
- Investigation spend can be valuable even though it produces no PR, so the no-PR share is a prompt for a closer look, not a waste figure.
