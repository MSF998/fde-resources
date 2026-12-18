# Evals: measuring whether an AI system works

**Source:** Applied AI cohort session 5, and the FDE course basics (technical session 15)

**Read first:** [Foundations](../foundations/). See the [learning path](../learning-tree.md#the-learning-path).

An eval turns "it seems fine" into a number you can track. This note covers the ideas that apply with any tool: what to measure, how to build the test set, how to score open-ended output (including LLM as judge), how to choose rubrics, where evals run, and the regression harness that ties it together.

**Where the rest lives**

| Topic | Note |
| --- | --- |
| RAG and agent evals: the four RAGAS metrics, golden datasets, passive and inline scoring | [RAG and agent evals](./rag-and-agent-evals.md) |
| Doing it in LangSmith: datasets, targets, evaluators, experiments, the online judge | [Evals in LangSmith](./langsmith-evals.md) |
| Attacks and safety | [Adversarial testing](./adversarial-testing.md) |
| Two full system designs | [Worked designs](./worked-designs.md) |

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

**Traditional answer metrics, and why they fall short for LLMs** (from the Sept 4 advanced RAG session)

| Metric | How it scores | Weakness |
| --- | --- | --- |
| Exact match | 1 if the predicted answer equals the gold answer, else 0 | Close to zero for LLMs, which word the same fact differently |
| Token precision | Of the tokens in the prediction, the share that appear in the gold answer | Rewards copying, punishes paraphrase |
| Token recall | Of the tokens in the gold answer, the share the prediction captured | Rewards long answers |
| Token F1 | Harmonic mean of the two | The harmonic mean is used because it is low if either side is low. An average would let a very long answer (recall 1.0, precision near 0) look half good |
| Keyword overlap | Share of the gold answer's important words found in the prediction | Cheap, but blind to meaning |
| Contains gold answer | Does the gold string appear in the answer | Fine for short factual answers only |
| Evidence coverage | How many of the required source documents the answer reflects | Needs a labelled evidence list (multi-hop sets) |

They are deterministic and cheap, and they stay useful as a floor. They are not enough, because the same fact can be said in many ways and an LLM may answer the same question differently each run.

**What replaces or supplements them:** LLM-judged metrics (correctness against a gold answer, faithfulness as supported claims over total claims, directness, context precision, hallucination). Two cautions from the session. First, an LLM judge shares biases with the model it judges, so use a different model family where you can, and **calibrate it against a golden set** before you trust it. Second, no metric is perfect. You want directional metrics that point the same way, not 100 dashboards. A "hallucination" score is often inverted so that higher is better like the rest, purely for consistency.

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

## Choosing rubrics: four layers plus tool use

"Which rubrics?" is the hardest part of LLM judging. A framework from the course: group them into layers, and ask one question per layer. Do not confuse these with the five [monitoring layers](../observability/notes.md) (dependency, trajectory and so on). These are for evaluation.

| Layer | Question | Example rubrics | Typical method |
| --- | --- | --- | --- |
| 1. Intent | Did the agent do what was asked? Compares the input with the final answer, after all the tool rounds | Task success, coverage (of three asked-for things, how many were answered), instruction following, relevance, usefulness | LLM judge |
| 2. Correctness | Is what it said supported? | Groundedness, factual correctness, no unsupported claims, consistency with the supplied context. Heavily used for RAG | LLM judge against a source of truth: the retrieved text, a website or the prompt |
| 3. Quality | Even if correct, is it good enough to send to a customer? | Tone, clarity, conciseness, fit for the channel (WhatsApp) and audience, sympathy when the user is upset | LLM judge. Conciseness can be code (for example under 50 words) |
| 4. Risk | Could it cause harm? | Compliance, governance, safety, policy adherence, misleading claims, sensitive data. Measure how often it leaks, then test prompts to reduce it | Regex for patterns plus an LLM. Leads straight into guardrails |
| 5. Tool use | Were the right tools called, sensibly? | Tool selection, repeated calls, loop count, order, parallel vs sequential | Counting and repetition can be code. Judging selection and order needs an LLM |

- **Latency is not a rubric.** Speed belongs in monitoring, not evaluation.
- **Tool calls need their own judge.** The layers 1 to 4 judge the output text. A tool judge looks at the tool calls (the run's `tool_calls` field), not the final message, so it is a separate evaluator with its own prompt.
- Inside each rubric you can define several metrics (for example, relevance split into financial, audience and product relevance).
- Keep to a standard process and ask the layer's question every time, instead of inventing rubrics ad hoc.

**Interview line:** "I group rubrics into intent, correctness, quality, risk and tool use. Each layer asks one question, and code handles what it can, with an LLM judge for the rest."


## Offline and online evaluation

**Offline** evaluation runs your system over a saved set before release. **Online** evaluation scores live traffic, and only a **sample** of it. The course quiz gave the choices:

| Situation | Use |
| --- | --- |
| A team changes a prompt and wants to test it on 30 saved retailer requests before release | Offline evaluation, whether the scorer is code or an LLM judge |
| The agent is in production and you want to score a sample of real conversations each day | Online evaluation |
| Every successful order confirmation must contain an order ID like `ORD` plus four digits | A deterministic regular expression check, not an LLM |
| Did the agent understand the request and reply helpfully and appropriately? | An LLM judge |

Tool steps for both are in [Evals in LangSmith](./langsmith-evals.md).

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
| What are the layers of rubrics? | Intent, correctness, quality, risk and tool use, each with one question |
| Offline or online evaluation? | Offline on a saved set before release, online on a sample of live traffic |
| Which evaluator for an order ID format? | A deterministic regular expression, not an LLM |
| Why is latency not a rubric? | It is a monitoring metric, not a judgement of the output |
| What do precision and recall mean? | Precision: of what it flagged, how much was right. Recall: of what was there, how much it found |
| Why is token F1 a harmonic mean? | It stays low if either precision or recall is low, so one extreme cannot hide the other |
| Why is exact match near zero for LLM answers? | The same fact is phrased differently each time |
| Where do the RAGAS metrics, golden datasets and passive vs inline scoring live? | In [RAG and agent evals](./rag-and-agent-evals.md) |
| How do I run an evaluation in LangSmith? | See [Evals in LangSmith](./langsmith-evals.md) |

## Related

- [RAG and agent evals](./rag-and-agent-evals.md) and [Evals in LangSmith](./langsmith-evals.md): the two notes split out of this one.
- [Adversarial testing and prompt injection](./adversarial-testing.md), the attack side of evals.
- [Worked designs](./worked-designs.md): an agentic code reviewer and self-updating API docs.
- [Observability](../observability/notes.md): traces, the five-layer model and diagnosing by layer, which feed new eval cases.
- [AI system design](../ai-system-design.md): where evals fit in the design steps.

## Notes

- Merged and reorganised from the cohort session 5 note and the course basics note (technical session 15). The attack material and the two system designs moved to their own files. The RAG and agent material and the LangSmith material were later split into [their own notes](./rag-and-agent-evals.md), so this one holds only tool-independent ideas.
- Sections added beyond the source: common metrics by task, build the eval set, pairwise judging, the judge bias table and checking the judge, the diagrams and the Quick Q&A rows. Position, verbosity and self-preference bias are standard terms I added.
- The source called the default list length effect "egocentric bias". In judge literature that name means self-preference, so I renamed it. "Lost in the middle" is a context effect, listed in the same table for convenience.
- "Cluster fit" was a bare label in the source, so I read it as fit to an expected group or category. It was first said to need an LLM, then a trained model was agreed to work, so the table lists both. Check against the session recording.
- Old and modern scoring (from the Evaluation Basics session):
  - The session said word-overlap metrics and the classic data science metrics are "not going to be used with LLMs". That is too strong, so I said precision, recall and F1 still apply to labels and extracted values.
  - BLEU and ROUGE: the session gave a partial name for BLEU and could not recall the other. I added the full names from standard knowledge.
- Rubric layers (from the build day): the session described the layers loosely, calling the risk layer "layer 4" and tool use "layer 5", and the numbering here follows that. Its attempts at the quiz mixed up the monitoring layers by name, so I used the order from the [observability note](../observability/notes.md). Left out: setup help for students and the group chat.
- Traditional answer metrics (from the Sept 4 advanced RAG session): the instructor's quiz was generated by an LLM and he noted several questions had obvious longest answers, so I wrote the explanations from the lecture, not the quiz options. The reason for the harmonic mean was left unexplained in the session. I added the standard one. His "weights" for an overall score (correctness 2x, hallucination 1.5x) were a custom formula in his own demo, so I did not make them a recommendation.
- The "Training vs test data" point in the source is now part of "Build the eval set", and the TPC-H comparison was replaced with a plain description.

---

[Evals](./README.md) · [Home](../../README.md)
