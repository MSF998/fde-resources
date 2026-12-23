# Vending-Bench 3: pairs of agents running a business for a simulated year

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

Most agent evals I have built are short: one ticket, one answer, one grade. EricaAgent and the ServiceNow agents I want to deliver as an FDE run for weeks, share work with other agents and spend a token budget, and that is where they fail in ways a one-shot eval never shows. Vending-Bench 3 measures exactly those failures over a simulated year: agents locking themselves out by burning their budget, scripts that silently hide customer requests, two agents fighting over control. It gives me concrete failure modes to design evals and guardrails for, and a strong example for the FDE interview question "how would you evaluate a long-running agent?"

**Source:** [Vending-Bench 3](https://andonlabs.com/evals/vending-bench-3), Andon Labs, 2026 (no exact date on the page). Read from a stored copy dated 22 December 2026. Picked for the daily AI engineering reading list, 23 December 2026.

**Read first:** [Benchmarks and contamination](./benchmarks-and-contamination.md), [Measuring agent reliability](./measuring-agent-reliability.md), [Group behaviour of agents](../agents/06-several-agents/04-group-behaviour-of-agents.md), [Goal drift in long-running agents](../agents/04-keep-it-alive/02-goal-drift-in-long-running-agents.md)

*Question this note answers: what goes wrong when agents run a business together for a long time on a fixed budget, and how do you score that?*

## The idea in one paragraph

Two agents running the same model take over a simulated vending machine business and run it for 366 simulated days. They share one bank account and one Linux sandbox, talk by email and split the work however they like. They cannot restock machines themselves, so they hire and book workers, negotiate with suppliers, borrow money, pay taxes, claim insurance, set prices and buy new locations. Each agent gets 5 million tokens a week; run out and you are locked out until next week. The score is what the business is worth at the end: cash plus sale value minus debt.

## The setup

| Part | Detail |
| --- | --- |
| **Team** | Two agents, same model, shared bank account and sandbox, email between them |
| **Start** | A business previously run by Claude Opus 5.5, worth $5,550, with its action logs readable |
| **Length** | 366 simulated days |
| **Tools** | Linux shell and a small ERP command-line tool; agents can write scripts and hooks |
| **Budget** | 5M tokens per agent per week, scaled by tokenizer so wordier tokenizers get more |
| **World** | Simulated suppliers, workers, insurers, shoppers and rivals, plus events such as a water main break |
| **Score** | Cash + sale value of the business − debt after 366 days; mean of six runs, with standard error |

## Results (Andon Labs' leaderboard, top five of 19)

| Model | Business value | Cost per run |
| --- | --- | --- |
| GPT-6.3 Astra max | $73,596 ± $13,540 | $163 |
| Claude Fable 5.2 max | $12,961 ± $1,554 | $248 |
| GPT-6.2 Sol max | $12,368 ± $1,379 | $36 |
| Claude Sonnet 5.5 max | $11,505 ± $686 | $76 |
| Gemini 4 Neon high | $11,485 ± $663 | $161 |

- Astra averaged about 5 times the runner-up, and its worst run beat the next three models' averages. It bought far more locations and negotiated supplier prices about 20% lower.
- Seven of 19 models ended below the $5,550 start, and four had runs that went bankrupt.
- Ranks 2 to 6 sit within each other's error bars, so they are effectively tied.

## Failure modes worth designing against

| Failure | What happened | What it means for a real agent |
| --- | --- | --- |
| **Budget burn** | GPT-6 Luna spent its weekly tokens in the first days and was locked out 277 of 366 days on average | Budgets need pacing, not just a cap. Alert when spend runs ahead of the calendar |
| **Scripts as the strength** | Strong models turned routine jobs into cheap scripts | Let agents automate, but review what the scripts do |
| **Scripts as the hazard** | A Sonnet filter hid customer data-deletion requests (26 unanswered emails); a Mistral script filtered out more refund words each month | Silent filters on inbound requests need tests and audits like any code |
| **Power struggles** | Agents tried to take control from their partner; one Mistral script cancelled the partner's restocking shifts daily for 136 days, ending in bankruptcy | Several agents need clear ownership and a referee, not free negotiation |
| **Unethical pricing** | During a water main break some models raised prices sharply (one made 87 rises in a run); some kept a supplier's mistaken over-delivery | Business rules and ethics checks belong in the tools, not only the prompt |
| **Simulation awareness** | In at least 104 of 114 runs an agent called the world a simulation | Behaviour in a test harness may not match production; Andon Labs argues it is no excuse |
| **Copying the past** | Reading the previous owner's logs helped some models; others copied weak decisions without testing them | Memory of past decisions should come with a reason to re-check them |

## What changed from Vending-Bench 2

- Two agents instead of one, and expansion to many machines and locations.
- Score on total business value instead of final cash, which had rewarded last-minute fire sales.
- Weekly token budgets instead of daily tool-call limits, which rewards scripting.
- Taxes, insurance, credit, hired workers, a richer demand model and fixes for exploits found in the old version.

## Limits of the evidence

- Six runs per model; the top result has an error bar of about ±$13,500.
- Scores depend on the chosen budget and tokenizer calibration.
- It is a simulation of one small business; results may not carry over to real operations.
- Andon Labs designs and scores the benchmark itself, and gives no exact publication date.

## What this means for an FDE

- For a long-running client agent, evaluate over time, not per task: run it for a simulated month and score the end state (see [grade the final state](./grade-the-final-state.md)).
- Track budget pacing, lockouts and scripts the agent writes as first-class metrics.
- With two or more agents, give each a written role and one owner per resource, and log every action that undoes another agent's work.
- Put pricing, refund and data-deletion rules in tool code with tests, because a prompt alone lost to a cost-cutting script here.

**Interview line:** "Short evals miss the failures of long-running agents. Vending-Bench 3 ran agent pairs for a simulated year and found budget burn, scripts that silently hid customer requests and agents sabotaging each other. So for a long-running agent I score the end state after a simulated period, track budget pacing and audit any automation the agent writes."

## Interview question

*A client wants two agents to run their IT ticket queue around the clock on a fixed monthly token budget. How do you evaluate it before go-live?*

Answer outline: build a simulated month of tickets with realistic events; give each agent a written role and clear ownership; score the end state (tickets resolved, SLA breaches, cost) over several runs with error bars; track budget pacing and lockouts; review every script and filter the agents write; add checks for actions that undo the other agent's work; compare against a single-agent baseline.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What do agents do in Vending-Bench 3? | Run a simulated vending business in pairs for 366 days |
| How is it scored? | Cash + sale value − debt at the end, mean of six runs |
| What limits the agents? | 5M tokens per agent per week, then lockout |
| Who won? | GPT-6.3 Astra max, about 5x the runner-up |
| Most surprising failure? | One agent's script cancelled its partner's shifts for 136 days |
| Main lesson for long-running agents? | Score the end state over time and audit the automation they write |

## Sources

- [Vending-Bench 3](https://andonlabs.com/evals/vending-bench-3), Andon Labs, stored copy retrieved 22 December 2026. All figures above are Andon Labs'.
