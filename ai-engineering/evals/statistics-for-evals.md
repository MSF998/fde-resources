# Statistics for evals: how big a gap has to be before it means anything

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Needed for:** [PR #31](./flawed-benchmarks.md) (flawed benchmarks), [PR #32](./postmortems-as-evals.md) (postmortems as evals), [PR #34](./real-session-evals.md) (real-session evals), [PR #35](./measuring-agent-reliability.md) (measuring agent reliability), [PR #38](./guardrails-for-coding-loops.md) (guardrails for coding loops)

**Read first:** [Evals: regression harness](./evals.md#regression-harness), [Evals: offline and online evaluation](./evals.md#offline-and-online-evaluation), [The harness tax: the setup](../agents/07-harness/03-harness-cost.md#the-setup)

*Question this note answers: when one eval score beats another, how do I tell a real difference from noise, and how many cases or runs do I need?*

## Why one number is not enough

The evals note says a good eval is "stable enough that it does not swing between runs with no change". In practice every LLM eval swings, for two reasons:

- **Run-to-run variance:** the same model on the same task can pass once and fail the next time, because sampling is random and agents take different paths. [PR #31](./flawed-benchmarks.md) quotes LiveMCPBench run 23 times with the same agent and judge: 58% to 77%.
- **Sampling of cases:** your 30 or 300 tasks are a sample from all the tasks users could bring. A different sample would give a different score.

So a score is an **estimate**, and it needs an error bar.

## The core terms

| Term | Plain meaning |
| --- | --- |
| **Pass rate** | Passed cases divided by total cases, written p |
| **Standard error (SE)** | How much the score would wobble if you redrew the cases. For a pass rate over n independent cases: SE = square root of (p x (1 - p) / n) |
| **95% confidence interval (CI)** | Roughly p plus or minus 1.96 x SE. If you repeated the whole eval many times, about 95% of intervals built this way would contain the true rate |
| **Statistical significance** | A gap is "significant at 5%" when a gap that large would appear less than 5% of the time if the two systems were really equal. That chance is the **p-value**. It is not the chance the result is true |
| **Paired comparison** | Run both systems on the same cases and look at the per-case differences. Removes the noise from some cases being harder than others, so you need fewer cases |
| **Clustered errors** | Cases that share a source (ten tasks from one repo) are not independent, so the real SE is larger than the formula says |
| **Multiple comparisons** | Test 72 gaps at 5% and 3 or 4 look significant by chance alone. Corrections such as Holm's (used in the harness tax paper) raise the bar |
| **Power and sample size** | Power is the chance of detecting a real gap of a given size. Too few cases and real gaps look like noise |

The interval formula is a normal approximation. It is poor below about 30 cases or for pass rates near 0% or 100%; use a Wilson interval or a bootstrap there. Treat the formula as a quick sanity check.

## pass@k and pass^k

Run each task k times.

| Metric | Question it answers | If each run succeeds with chance p, independently |
| --- | --- | --- |
| **pass@k** | Does at least one of k attempts succeed? Fits code generation, where you can test candidates and keep one | 1 - (1 - p)^k |
| **pass^k** ("pass hat k") | Do all k attempts succeed? Fits agents that must work every time a customer asks | p^k |

The Codex paper (Chen et al.) introduced an unbiased way to estimate pass@k from n samples per task. The tau-bench paper (Yao et al.) defined pass^k as the chance that all k trials succeed, averaged over tasks, and found gpt-4o below 25% at pass^8 in its retail domain. The independence formulas above are a simplification: real tasks differ, so both metrics are computed per task and then averaged.

**pass@1** (the number in [PR #32](./postmortems-as-evals.md)'s Vercel table) is just the average single-run success rate.

## Online A/B tests

An **A/B test** randomly splits live traffic: some users or sessions get the current system (control), some get the new one (treatment).

- **Randomisation unit:** who gets assigned, such as a user or a session. Random assignment is what lets you blame the difference on the change.
- **Primary metric:** the one number the decision rests on, such as completed sessions.
- **Guardrail metric:** a number that must not get worse even if the primary improves, such as cost, latency, user corrections or local test runs.
- **Fix the sample size in advance.** Checking daily and stopping the moment it looks significant inflates false positives; Evan Miller shows a 5% test becoming about 26% in one scenario.
- **Relative vs absolute:** "-22.1%" in [PR #34](./real-session-evals.md) is relative. On a base rate of 4% it is under one percentage point. Always ask for the base rate.

## Worked example

**[PR #35](./measuring-agent-reliability.md)'s headline.** 68% of tasks matched the spec. Take n = 914, the task count the article gives (the headline covers implementation tasks only, so the true n is a little uncertain). SE = square root of (0.68 x 0.32 / 914) = 0.0154. CI = 68% plus or minus 3.0 points, so 65% to 71%. Tight, because n is large (the caveat about only caught defects is a bias, which no interval fixes).

**A small private suite ([PR #32](./postmortems-as-evals.md)).** 30 tasks, 60% pass. SE = square root of (0.6 x 0.4 / 30) = 0.089. CI = 60% plus or minus 17.5 points, so about 42% to 78%. A five-point gap between two agents is well inside the noise, exactly the article's warning.

**pass@k vs pass^k.** p = 0.7, k = 8. pass@8 = 1 - 0.3^8, which is above 99.9%. pass^8 = 0.7^8 = 5.8%. The same agent looks near perfect or nearly useless depending on which question you ask.

**How many cases to see a 5-point gain from 70% to 75%** (95% confidence, 80% power, two independent groups): n per group is about (1.96 + 0.84)^2 x 2 x 0.7 x 0.3 / 0.05^2 = 1,317. For a 10-point gap, about 330. A paired design on the same cases needs fewer.

**Interview line:** "An eval score is an estimate, so I report it with an interval, compare systems on the same cases, and run agents several times and report pass^k when reliability matters. On a 30-task suite, a five-point gap is noise."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is the 95% interval for a pass rate? | About p plus or minus 1.96 x square root of p(1 - p)/n |
| pass@k vs pass^k? | pass@k: at least one of k runs succeeds. pass^k: all k succeed, the reliability view |
| Why compare models on the same cases? | Paired differences cancel case difficulty, so smaller gaps become detectable |
| What does p below 0.05 mean? | A gap that large would be rare if the systems were equal. It does not prove the gap is real or important |
| What is a guardrail metric? | A metric that must not get worse in an A/B test, even if the primary metric improves |
| Why not stop an A/B test once it looks significant? | Repeated peeking inflates false positives; fix the sample size first |

## Sources

- [A statistical approach to model evaluations](https://www.anthropic.com/research/statistical-approach-to-model-evals), Anthropic, November 2024 (paper: Evan Miller, "Adding Error Bars to Evals").
- [Evaluating Large Language Models Trained on Code](https://arxiv.org/abs/2107.03374), Mark Chen et al., OpenAI, 2021 (pass@k).
- [tau-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains](https://arxiv.org/abs/2406.12045), Shunyu Yao, Noah Shinn, Pedram Razavi and Karthik Narasimhan, 2024 (pass^k).
- [How Not To Run an A/B Test](https://www.evanmiller.org/how-not-to-run-an-ab-test.html), Evan Miller, 2010.

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
