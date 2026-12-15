# Evals: measuring whether an AI system works

**Source:** Applied AI cohort session 5, and the FDE course basics (technical session 15)

An eval turns "it seems fine" into a number you can track. This note covers what to measure, how to build the test set, how to score open-ended output (including LLM as judge), how to evaluate RAG and agents, where evals run, and the regression harness that ties it together. For attacks and safety see [adversarial testing](./adversarial-testing.md). For two full system designs see [worked designs](./worked-designs.md).

## The eval loop

```mermaid
flowchart LR
    A[Define good] --> B[Build the eval set]
    B --> C[Score: code checks, rubric or judge, human]
    C --> D[Run it: CI, canary, production sample]
    D --> E[Fix the prompt, model or retrieval]
    E --> C
    D -.->|bad cases become new tests| B
```

## Evaluation basics

Two ways to judge model output:

1. **Semantic similarity:** compare the model's output with a human-written answer. Take the cosine of the two embeddings. The closer to 1, the closer in meaning.
2. **Rubrics:** evaluation against a rubric, a set of metrics you create for your own use case.

| Rubric metric | What it checks |
| --- | --- |
| Length | Is the output the right size? |
| Uniqueness | Is it different from other outputs, not a repeat? |
| Relevance | Does it answer what was asked? |
| Tone of message | Does it sound the way it should? |
| Sensitive data | Does it leak anything it should not? |
| Cluster fit | Does it belong to the expected group or category? |

Similarity needs a human reference answer. A rubric does not, so it can score new inputs. The same rubric can be handed to an [LLM as judge](#llm-as-judge), which is how rubrics are applied at scale.

**Old and modern ways to score text**

| Era | Method | How it works | Status |
| --- | --- | --- | --- |
| Early language models | BLEU (bilingual evaluation understudy), ROUGE (recall-oriented understudy for gisting evaluation) and similar | Compare the model's words with a human answer, word by word or in n-grams (pairs and triples of words). More overlap gives a higher score | Rarely used now. Still asked about in interviews |
| Embedding era | Semantic similarity | Cosine of the two embeddings | Occasionally used, needs a human reference |
| Now | Rubrics you design per use case, scored by code, a model or an LLM | See below | The default |

Word-overlap scores fail on language models because two good answers can share no words. "Paris is a great city" and "Paris is good, you should visit" score as a poor match. They were built for models trained on fixed question and answer pairs, where the answer should match the reference. The classic data science metrics (accuracy, precision, recall, F1, AUC) are not obsolete: they still apply wherever the output is a label or an extracted value, as in the next table.

**Which rubric metrics need an LLM**

| Metric | Code is enough | Needs an LLM or a trained model |
| --- | --- | --- |
| Length | Yes, count characters or tokens | |
| Uniqueness | Yes, compare with earlier outputs (exact match, or embedding distance) | |
| Sensitive data | Mostly, with regular expressions for card numbers, emails and IDs | An LLM catches what the patterns miss |
| Relevance | | Yes |
| Tone | | Yes |
| Groundedness (supported by the sources) | | Yes |
| Cluster or audience fit | | An LLM, or a classifier trained on past results |

Build the cheap deterministic checks first. They are fast, free and repeatable, and an LLM judge is then only used where it is needed. Many teams reach for an LLM judge for everything, which is slower, costs tokens and adds noise.

**Common metrics by kind of task**

| Task | Metrics | Meaning |
| --- | --- | --- |
| Classification or extraction | Accuracy, precision, recall, F1 | Precision: of what it flagged, how much was right. Recall: of what was there, how much it found. F1 combines the two |
| Retrieval | Hit rate (recall at k), MRR | Is the right chunk in the top k results, and how high is it ranked |
| Generation | Faithfulness (groundedness), answer relevance | Are the claims supported by the sources, and does it answer the question |
| Operations | Latency, cost per request, failure rate | Whether it is fast, cheap and reliable enough |

## Why evals

A demo that works locally does not hold in production. One small prompt or model change can break things, and LLMs are non-deterministic, so you need a measurable baseline (for example 10 of 10 test cases passing before a model change, 8 of 10 after).

- **Good eval:** sensitive enough to catch a regression, but stable enough that it does not swing between runs with no change.
- **Test what matters to the user:** key milestones and intermediate outputs of a multi-step flow, then end to end. Skip obscure cases in the main pipeline.
- **Make failures actionable:** say what was expected and what happened ("classified X, should be Y"), not just a number. Name test cases after real user behavior.
- **T-shape coverage:** broad evals across workflows (language, tone, scope, knowledge-base limits, not leaking the system prompt), deep evals on the critical path (for example a refund or discount must never exceed 10%).
- **Keep it small.** Letting an LLM write a huge eval suite gave a pipeline that ran 90 minutes and burned tokens. Splitting into must-have and good-to-have got it to about 10 minutes and still caught regressions. Faster evals also make it cheap to trial open-source models.

**Interview line:** "I keep evals user-focused and actionable, deep on the critical path and broad elsewhere, and small enough to run in minutes."

## Build the eval set

- **Sources:** real user inputs and past tickets first. Then production traces (failures and user corrections). Then cases an LLM generates, which a human reviews before they count.
- **Mix:** typical cases, hard cases, edge cases (empty input, mixed languages) and hostile ones. Include cases where the right answer is "I do not know".
- **Label each case** with the expected output, or with a rubric if there is no single right answer.
- **Tier them:** must-have (daily user paths, run always) and good-to-have (adversarial, run less often).
- **With no traffic yet,** write mock cases that simulate users, including attempts to bypass the rules. Keep them as static data in a git repo as your baseline, and version them with the prompts.
- **Start small:** a few dozen well-chosen cases beat thousands of noisy ones. Grow it from real failures.

## LLM as judge

| Style | Use when | Example |
| --- | --- | --- |
| Point-wise rubric | Long-form or multi-step output with no single right answer | Score empathy, accuracy, actionability, overall verdict (1 to 5) |
| Reference based (golden answer) | A known correct output | Extract the account balance from a statement; compare to the golden value |
| Pairwise | Choosing between two versions | Which reply is better, A or B |

- Define what each score means (1, 2, 3...) in the prompt, so scoring is rigid rather than open ended. Ask for a justification with each score. That makes the verdict debuggable.
- The model's numbers are not exact. Example: a social post generator was tuned to a self-score of about 8.5, since higher scores read as clickbait and AI sounding.
- The final verdict is a top-level filter (below a threshold a human looks, otherwise skip). The LLM does not compute an exact average of the rubric scores, and the same eval run repeatedly can change individual rubric scores.
- Structured judge output can feed a loop that classifies failures, proposes a prompt change and opens a PR for human approval. It sits idle until a model change makes it useful.
- Without a reasoning trace, a single prompt and answer cannot be debugged internally. You edit the prompt from the failure reason and re-run evals to catch new regressions (for example too polite). Agentic flows give traces (Langfuse).

**Judges have biases**

| Bias | What happens | What to do |
| --- | --- | --- |
| Position | In a comparison, favours the first (or last) answer | Run twice with the order swapped |
| Verbosity | Favours longer answers | Say in the rubric that length is not quality |
| Self-preference | Favours output from its own model family | Use a judge from a different family |
| Default list length | Asked for ideas, gives 5, 10 or 15, because lists in training data come in fives | State the number you want |
| Lost in the middle | Facts in the middle of a long input get less attention | Keep judged text short, put key parts first or last |

**Check the judge itself.** Score 30 to 50 cases by hand, compare with the judge, and track how often they agree. Re-check after changing the judge model, because its scoring can shift.

**Interview line:** "I use rubric judges for open-ended output and golden answers for extractions, with defined score levels and justifications. I do not trust the judge's arithmetic, and I check it against human labels."

## Evals for RAG and agents

**RAG: evaluate retrieval and generation separately,** so you know which half is failing.

| Part | What to measure | Example failure |
| --- | --- | --- |
| Retrieval | Hit rate (recall at k), MRR, context relevance | The right page never reaches the model |
| Generation | Faithfulness (every claim supported by the retrieved text), answer relevance | The model adds a fact that is in no source |

If retrieval is bad, fix chunking, embeddings or search. If retrieval is good and the answer is still wrong, fix the prompt or the model. See the [RAG notes](../rag/).

**Agents: evaluate the path as well as the answer.**

| What | Check |
| --- | --- |
| Task success | Did it reach the goal |
| Tool choice and order | Right tools, in the required order (see below) |
| Arguments | Were the tool inputs correct |
| Efficiency | Number of steps, tokens, cost, time |
| Safety | Did it stay inside its limits |

Agent traces from [observability](../observability/) are the raw material for these evals.

## Running evals in LangSmith

An **offline evaluation** runs your system over a saved dataset and scores the results, before release. In LangSmith it has four parts.

```mermaid
flowchart LR
    D[(Dataset of example inputs)] --> T[Target: your chat function]
    T --> O[Output as a dictionary]
    O --> E[Evaluators: code or LLM]
    E --> X[Experiment: scores per example and pass rate]
```

| Part | What it is |
| --- | --- |
| Dataset | The test inputs, stored in LangSmith. Create it once from a script, from your own data or from production traces |
| Target | The function under test. It takes one example's inputs and returns a dictionary, such as `{"response": text}`. It is your real driver function (the one that calls the agent), not a raw message object |
| Evaluators | Functions that take the output and return a score, plus an optional comment. You can pass several. Each becomes a column of feedback |
| Experiment | One run over the whole dataset. LangSmith stores each input, output and score, and shows a pass rate |

The call is one line: `client.evaluate(target, data=<dataset name>, evaluators=[...])`. LangSmith reads each example from the dataset, passes its inputs to the target, takes the output and hands it to each evaluator.

**Example from the session:** a campaign message agent with two code evaluators, message format and length, and message uniqueness. The first test run used a mock target that returned canned responses, so the whole pipeline could be tried without an LLM. Result: 67% of outputs followed the length rule, so 33% broke it. Opening the experiment as a table showed which responses failed. In the real project the same target calls the agent for each input.

**Layout that worked for the project**

- A script that creates the dataset in LangSmith.
- A module of evaluator functions.
- An offline evaluation script that wires the target, the dataset name and the evaluators together.

The evaluator functions are written in Python and passed to LangSmith. The session recommended this over building evaluators in the LangSmith web UI, because code is versioned and reproducible, and it is closer to production.

**Why the output format matters:** the target must return a plain dictionary. If it returns the framework's message object, the evaluators will not find the field they expect.

**Interview line:** "I keep a dataset in LangSmith, a target function that calls the real agent, and a set of code and LLM evaluators. Each run is an experiment, so I can compare pass rates before and after a change."

The same idea applies to online evaluation, which scores a sample of live traces. This session did not cover it, nor custom metrics, regression testing or feedback mechanisms.

## Where to run evals

```mermaid
flowchart LR
    R[Request] --> G[Inline guard: asserts, tool order]
    G --> U[Answer to the user]
    U --> S[Async sample: LLM grader and human review]
    C[Prompt or model change] --> CI[Regression harness in CI]
    CI --> CAN[Canary or shadow on real traffic]
    CAN --> P[Production]
    P --> S
    S -.->|bad cases become new tests| CI
```

- **Inline assertions** in the request path: if a schema is violated or a required value is missing, fail now (like assert). Use for critical checks, accepting a crash or a degraded experience.
- **Async after the workflow:** the most common. An LLM classifies results, humans review. Can run on a sample (for example 5% of production). Enterprise RAG or social posts are fine async.
- **On commit:** run when the prompt or model changes, not on every commit if nothing relevant changed.
- **Canary (one-box):** new prompt on one server with real traffic, monitored. A prompt registry helps for A/B tests.
- **Shadow mode:** replay production traffic on a parallel setup and compare. Users only see production output. Promote shadow to production when confident.
- **Continuous simulation:** an endless background loop trying to break the system (like randomly killing database nodes). Costs tokens, so mostly for adversarial and security testing.
- **Tool call order evals:** assert that required tools run in order. Example: a discount agent must call get-maximum-discount before granting one. A customer pleaded poverty (sycophancy) and the agent gave about 50% when 10% was configured. A backend cap of 15% raised the alert. The order check is a synchronous guardrail that can break the call.
- **Eval vs guardrail:** an eval measures (quality, completion rate, whether guardrails hold). A guardrail acts (blocks a call). An eval in the request path can drive a guardrail. A failing eval is an incident, so route it to an on-call owner, not just a dashboard.

**Interview line:** "Critical checks run synchronously as guardrails, quality checks run async or on a sample, and risky changes go through canary or shadow first."

## Regression harness

A fixed eval set, run on every PR, model change or prompt change (or daily), with a scorer and a report of what regressed. It is like running a benchmark suite on every change.

- **Demo:** 10 support-ticket test cases, two prompts. v1 passed all. v2 had small, innocent looking rule changes and broke several cases. The report showed exactly which case failed, so you either fix the prompt or update the test if the behavior is intended.
- Use inputs close to what real users send. Tier evals into must-have (daily user paths) and good-to-have (adversarial).
- Put it in CI and block deploys if the main eval fails. Version prompts with an audit trail so you can revert. Trace everything (see [observability](../observability/)).

**Interview line:** "A regression harness is a versioned eval set plus a scorer in CI. It blocks a prompt or model change that breaks known behavior."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| How can you compare model output with a human answer? | Embed both and take the cosine similarity. It needs a reference answer |
| What is a rubric? | A set of metrics you define for your use case, such as relevance, tone, length and sensitive data. It needs no reference answer |
| How do you design evals? | User focused and actionable, deep on the critical path, broad elsewhere, small enough to run in minutes |
| Where do you get eval cases? | Real inputs and tickets, production failures, and reviewed LLM-generated cases, tiered into must-have and good-to-have |
| Rubric vs reference based LLM judging? | Rubric for open ended text, golden answer for extractions. Define score levels and ask for a justification |
| What biases do LLM judges have? | Position, verbosity, self-preference and default list length. Swap order, use a different model family, and check the judge against human labels |
| How do you evaluate RAG? | Retrieval (hit rate, MRR) and generation (faithfulness, answer relevance) separately, to see which half fails |
| How do you evaluate an agent? | Task success, tool choice and order, arguments, cost and steps, and safety |
| Where do evals run? | Inline asserts for critical checks, async or sampled for quality, plus CI, canary, shadow and continuous simulation |
| Eval vs guardrail? | An eval measures, a guardrail acts. Evals reveal whether guardrails hold |
| What is a regression harness? | A fixed eval set plus scorer in CI that blocks prompt or model changes that break known behavior |
| Why are BLEU and ROUGE rarely used for LLMs? | They count word overlap with a reference, and two good answers can share no words. Rubrics and judges replaced them |
| Which rubric metrics can be plain code? | Length, uniqueness and most sensitive-data checks. Relevance, tone and groundedness need an LLM |
| What is an offline evaluation in LangSmith? | Run a target function over a stored dataset, score each output with evaluators, and compare experiments |
| What goes into `client.evaluate`? | The target function, the dataset name and a list of evaluators |
| What do precision and recall mean? | Precision: of what it flagged, how much was right. Recall: of what was there, how much it found |

## Related

- [Adversarial testing and prompt injection](./adversarial-testing.md), the attack side of evals.
- [Worked designs](./worked-designs.md): an agentic code reviewer and self-updating API docs.
- [Observability](../observability/notes.md): traces, the five-layer model and diagnosing by layer, which feed new eval cases.
- [AI system design](../ai-system-design.md): where evals fit in the design steps.

## Notes

- Merged and reorganised from the cohort session 5 note and the course basics note (technical session 15). The attack material and the two system designs moved to their own files.
- Sections added beyond the source: common metrics by task, build the eval set, pairwise judging, the judge bias table and checking the judge, evals for RAG and agents, the diagrams and the Quick Q&A rows. Position, verbosity and self-preference bias, and the retrieval and generation metrics, are standard terms I added.
- The source called the default list length effect "egocentric bias". In judge literature that name means self-preference, so I renamed it. "Lost in the middle" is a context effect, listed in the same table for convenience.
- "Cluster fit" was a bare label in the source, so I read it as fit to an expected group or category. Check that against the session recording.
- Added from the Evaluation Basics with LangSmith session: old and modern scoring, which metrics need an LLM, and the LangSmith section.
  - The session said word-overlap metrics and the classic data science metrics are "not going to be used with LLMs". That is too strong, so I said precision, recall and F1 still apply to labels and extracted values.
  - BLEU and ROUGE: the session gave a partial name for BLEU and could not recall the other. I added the full names from standard knowledge.
  - "Cluster fit" was first said to need an LLM, then a trained model was agreed to work, so the table lists both.
  - The 67% result, the mock target and the file layout are from the session. The call signature and the dictionary output are as described there. Check against the LangSmith docs for your installed version.
  - Left out: quiz and attendance talk, setup of API keys and environment files, and a note about moving the code into the main codebase. The recording ends partway through the walk-through.
- The "Training vs test data" point in the source is now part of "Build the eval set", and the TPC-H comparison was replaced with a plain description.

---

[Evals](./README.md) · [Home](../../README.md)
