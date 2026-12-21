# Presenting a cost estimate to a client

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Read first:** [Worked examples](./03-worked-examples.md), [costing and pricing](../../consulting/costing/notes.md), [governance and ROI](../../consulting/roi/notes.md)

*Question this note answers: how do I turn my arithmetic into an estimate a client can approve, without promising a number I can't keep?*

## Why it matters to me

My consulting notes list "token costs exploding beyond estimates" as one of the ways margins erode. A single number on a slide becomes a promise; a range with named assumptions becomes a plan the client can check. As an FDE I will present these to people who sign budgets in rupees and who will remember the number, not the caveats.

## 1. Five rules

1. **Show assumptions before the total.** Every number comes from volume × tokens × price. List each one with its source (client data, my prototype, my guess) so the client can correct the inputs instead of arguing with the output.
2. **Give a range, not a point.** Low, expected and high, each a coherent scenario, not ± a percentage.
3. **Name the driver.** Say which one or two assumptions move the total most (a sensitivity table). That is what the client should help you pin down.
4. **Use a unit cost.** "₹X per ticket" can be compared with what a human-handled ticket costs; "$532 a month" can't. Link it to value ([ROI notes](../../consulting/roi/notes.md)).
5. **Date the prices and say what's excluded.** Prices change; write the date read and the currency rate used. List what is not in the number (people, support, one-off build).

## 2. Building the three scenarios

Vary the assumptions that are genuinely uncertain, together:

| Assumption | Low | Expected | High | Why it's uncertain |
| --- | --- | --- | --- | --- |
| Tickets a day sent to the agent | 200 | 300 | 500 | Depends on how many the triage step routes |
| Tool calls per ticket | 4 | 6 | 10 | Unknown until we see real tickets |
| Tokens per tool result | 1,000 | 1,500 | 3,000 | KB articles vary in length |
| Thinking tokens per call | 0 | 0 | 1,500 | Depends on the effort level we need to pass evals |

All three use Claude Sonnet 5.5 with incremental caching. The [calculator](./cost_calculator.py) prints them (`example_scenarios`):

| Scenario | Per ticket | Per month |
| --- | --- | --- |
| Low | $0.040 | $239 |
| Expected | $0.059 | $532 |
| High | $0.298 | $4,474 |

The high case is about 19 times the low case, because steps, result size and thinking multiply each other and steps grow cost faster than linearly. That spread is honest; hiding it is how estimates "explode" later.

## 3. Sensitivity: what moves the total

Change one assumption at a time from the expected case ($532 a month) and record the monthly cost:

| Change | Monthly | Change from expected |
| --- | --- | --- |
| 1,500 thinking tokens per call (instead of 0) | $1,477 | +178% |
| 500 tickets a day (instead of 300) | $887 | +67% |
| 10 tool calls (instead of 6) | $801 | +51% |
| 3,000-token tool results (instead of 1,500) | $755 | +42% |

So for this agent the effort level (thinking) is the biggest single driver, then volume. Put the top two in bold on the slide and ask the client for the data that pins them down: which effort level passes the evals, and how many tickets the triage step will route.

## 4. Currency and dates

Providers bill in USD. Convert at the day's rate and write the rate and its date next to the rupee figure, for example "at ₹X per USD on [date]". Note that tax and the client's own negotiated discounts are not included unless you know them.

## 5. The estimate template

Copy this into the proposal.

```
COST ESTIMATE: <system name>                       Prices read: <date>
Currency: USD, converted at <rate> on <date>      Region: <region / endpoint type>

1. What the system does per unit
   Unit: <one ticket / one conversation>
   Model calls per unit: <n>      Model: <model, endpoint, pricing mode>

2. Assumptions                        Low      Expected   High     Source
   Units per month                   <>       <>         <>       <client data / guess>
   Input tokens per unit             <>       <>         <>       <prototype count>
   Output + thinking tokens per unit <>       <>         <>       <prototype count>
   Cache hit rate                    <>       <>         <>       <traffic pattern>

3. Monthly cost                       Low      Expected   High
   Model tokens                      <>       <>         <>
   Embeddings and vector store       <>       <>         <>
   Compute (Lambda / Fargate / GPU)  <>       <>         <>
   Logs, storage, other              <>       <>         <>
   Total                             <>       <>         <>
   Cost per unit                     <>       <>         <>

4. What moves it most: <assumption 1>, <assumption 2>
5. Not included: build effort, support, client's existing infrastructure, taxes
6. How we will control it: per-unit budget, alerts at <x>%, monthly review against actuals
7. Prices change; this estimate is re-checked at <milestone>
```

## Worked example: the ticket agent on one slide

From [worked examples](./03-worked-examples.md#example-3-ticket-resolution-agent-a-loop-with-tools) and [AWS costs](./06-aws-costs-around-the-model.md#worked-example-the-aws-bill-for-the-ticket-agent), Sonnet 5.5 on Bedrock with caching, prices read 21 December 2026:

> **Expected: about $615 a month for 9,000 tickets, about $0.07 per ticket** (model $532, compute and logs about $83).
> Range: **$239 to $4,474 a month** for the model. It depends most on **how much reasoning the model needs** to resolve tickets correctly and **how many tickets are routed to it**. We'll measure both on 200 real tickets in week 2 and re-issue the estimate.
> Not included: build effort, support, taxes. Prices change; re-checked at go-live.

Then put the per-ticket cost next to the client's current cost per ticket handled by an L1 engineer.

**Interview line:** "I never give a client one number. I show the assumptions with their sources, low, expected and high scenarios, the one or two drivers that move it most, a cost per business unit, the date the prices were read, and what's excluded. Then I tell them which data from them would narrow the range, and when we'll re-estimate from real usage."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Why a range, not a number? | Inputs like steps per ticket are unknown until real data; the range shows that honestly |
| What is a sensitivity table? | Change one assumption at a time and record the cost, to find the drivers |
| Why a unit cost? | It compares directly with the cost of the current process |
| What goes next to a rupee figure? | The exchange rate and the date it was read |
| What should never be left out? | The date prices were read and what's excluded |

## Interview questions

1. A CFO asks, "What will this cost a month?" Answer in under a minute.
2. Your estimate was $600 a month and the first bill is $2,000. Walk through how you find out why.
3. How do you set the low and high scenarios without making the range useless?
4. How do you price a fixed-price engagement when token costs are uncertain? (See [costing](../../consulting/costing/notes.md).)

## Sources

- My [costing and pricing](../../consulting/costing/notes.md) notes (margin erosion, fixed price vs time and materials)
- Numbers from the worked examples in this folder, prices read 21 December 2026
- The rules and template are my own synthesis, not from a single source

---

[Up one level](./README.md) · [Next: monitoring and cutting cost](./08-monitoring-and-cutting-cost.md) · [Tree](../learning-tree.md)
