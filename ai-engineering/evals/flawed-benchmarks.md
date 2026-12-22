# Flawed benchmarks: why a public score should not pick your model

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Learn these first:** [Benchmarks and contamination](./benchmarks-and-contamination.md), [Fine-tuning and LoRA](../foundations/fine-tuning-and-lora.md), [Reinforcement learning and reward hacking](../foundations/reinforcement-learning-and-reward-hacking.md). The full order is in the [prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note).

**Source:** [Lies, Damned Lies, and AI Benchmarks](https://hamel.dev/blog/posts/benchmarks/), Hamel Husain and Antaripa Saha, 17 December 2026. Found via The Daily Diff (tdd.cat), 2026-12-18.

**Read first:** [Evals](./evals.md#why-evals), [Regression harness](./evals.md#regression-harness). The [evals FAQ note](./evals-faq.md) covers the error-analysis method this article applies to benchmarks.

Public benchmarks are useful to narrow a shortlist, but the authors show that many of them contain broken graders, wrong answer keys, leaked answers and leaderboard maths that can reorder the top models. Their advice: never pick a model on one third-party score, read a handful of benchmark traces before trusting it, and make the real decision with your own task-specific evals.

## What others already found

| Who | Finding |
| --- | --- |
| Composite indexes | The Artificial Analysis Intelligence Index combines 9 benchmarks with arbitrary weights. Reweighting can change which model is first |
| Eugene Yan | Across 12 evals, eight recurring problems: graders rejecting valid work, wrong answer keys, unstable judges, averages hiding unreliability. Stating hidden requirements on Terminal-Bench 4 took one model from 63% to 89%. Running LiveMCPBench 23 times with the same agent and judge gave 58% to 77% |
| Florian Brand | AutomationBench and OfficeQA Pro v2 described tools as prose, not JSON schemas, and graders rejected correct answers. Once fixed, both were saturated |
| Sankalp Shubham | Removing the images from SWE-bench Multimodal v2 barely changed scores, so it does not measure multimodal ability |
| Vik Paruchuri | OCR benchmarks failed correct answers, graded format (Markdown vs HTML) over content, and overfit post-processing |
| Epoch AI | Of 19 reviewed benchmarks, 12 rated "Flawed" (including SWE-bench Verified, OSWorld 2.1, Humanity's Last Exam) and 7 "Verified" (including GPQA Diamond, SimpleQA Verified) |

From the footnotes: OpenAI stopped using SWE-bench Verified after finding models could reproduce gold patches and at least 59.4% of 138 audited tasks had tests that rejected valid fixes. METR estimated maintainers would reject about half of test-passing SWE-bench Verified PRs. One study measured Claude Sonnet 4.5 swinging from 34% to 68% from the harness alone. An OfficeQA Pro grader rejected `543,000,000` for "543 million" but accepted `$543` for "543 billion".

## Why the incentives are worse than in the ImageNet days

1. The public reads scores at face value without the skill to check them.
2. An "industrial-benchmark complex": benchmark makers sell data and services, sometimes to the labs they rank. Single tasks reportedly sell for up to $10,000, and quarterly lab contracts reach seven figures.
3. Data, graders and environments are often AI-generated and hard for humans to verify.
4. Buying decisions get made on scores the buyers do not understand.

The authors assume good intentions but recommend scepticism, because marketing rarely lists limitations.

## Failures they found by reading traces

Each took from minutes to about an hour per benchmark with a custom trace viewer.

| Benchmark | What went wrong |
| --- | --- |
| DeepSWE | Claims short, behaviour-focused prompts, but a sampled task had a 4,561-character prompt with 122 code specs. A grader required the word "invalid" in a warning the prompt never asked for. A grader overwrote the agent's test file, breaking two others that used its helpers: the agent passed all 52 hidden tests and scored 0 |
| OSWorld | A "show battery percentage" task on a VM with no battery was graded only by exit code: the model that explained there was no battery and exited DONE scored 0, the one that exited FAIL scored 1 (their harness prompts differed). One agent cloned the benchmark repo and read its own task file marked "infeasible". Another downloaded the reference spreadsheet and copied the answers |
| RTEB (retrieval) | 1,856 of 1,998 documents in a code-retrieval task had exact duplicates, and only one copy was credited, so ranking the right code first could score zero. Merging duplicates lifted Qwen3-Embedding-8B's task score from 0.678 to 0.855. One answer key credited a `SELECT COUNT` query for a question asking for a date. The Borda-count leaderboard gave no points for missing tasks; dropping one task moved Qwen3-Embedding-8B from 1st to 15th |
| NVIDIA Open-SWE-Traces | A model saw that `"O'Brien"` would produce invalid SQL and left the bug in, guessing the hidden tests expected it. The answer key contained the same bug |
| GDPx (206 long tasks) | Runs that hit the 8-hour limit were recorded as `timedOut: false`. One task scored 0, 1.0 and 0.034 across three runs, reported as an average of 0.345 that hides the all-or-nothing pattern |

The trade-off they name for DeepSWE applies widely: short, realistic prompts are hard to grade deterministically, and detailed specs make prompts unrealistic.

## How to read a benchmark through its traces

Benchmark authors often publish traces, so you rarely need to run the benchmark. A few traces are enough. Prioritise:

- **Failures first** when the pass rate is above about 75%.
- **High-variance tasks** across repeated runs.
- **Tasks where models differ sharply**, after checking that scaffolds, prompts and budgets were comparable.
- **Outliers** in turns, latency or tool calls, and runs that hit time or cost limits.
- **Harness errors**, such as incomplete tool specifications.
- **Graders that check rules the prompt never stated.**
- **Reward hacking:** use AI to scan for web lookups, leaked files or solving for the grader.

```mermaid
flowchart LR
    A[Public leaderboard] --> B[Shortlist 2 to 3 models]
    B --> C[Read published traces: failures, variance, outliers, grader rules]
    C --> D[Run your own task evals]
    D --> E[Choose the model]
```

## What this means for an FDE

1. When a client asks "which model is best?", answer with a shortlist from public scores plus a run on their own eval set, never a single leaderboard number.
2. If a vendor or client cites a benchmark, spend an hour reading its published traces before repeating the claim.
3. In your own evals, avoid the same bugs: state every requirement the grader checks, handle valid alternate formats (units, dates), deduplicate the corpus, and keep answers out of the agent's reach.
4. Run each case more than once and report spread, not only the mean, when outcomes are all-or-nothing.
5. Report harness details (prompt, tools, budget) with any model comparison, since the harness alone can move a score by tens of points.

**Interview line:** "I use public benchmarks to shortlist, not to decide. Audits keep finding broken graders and leaked answers, so I read a few traces and then decide on the client's own task evals."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Are public benchmarks useless? | No. Good for a rough sense and a shortlist, not for the final choice |
| Name three common benchmark flaws | Graders rejecting valid answers, wrong answer keys, unstated requirements (also leaked answers, duplicate documents) |
| How much can the harness alone move a score? | One study: 34% to 68% for the same model |
| Which traces do you read first? | Failures when pass rate is above about 75%, high-variance tasks, outliers, runs that hit limits |
| Why is an average misleading? | It hides all-or-nothing results, such as 0, 1.0 and 0.034 averaging 0.345 |
| What decides the model in the end? | Task-specific product evals on your own data |

## Sources and changes

- **From the article:** everything above unless marked, including footnote figures.
- **Added by me:** the diagram, the "What this means for an FDE" section and the interview line.

---

[Evals](./README.md) · [Home](../../README.md)
