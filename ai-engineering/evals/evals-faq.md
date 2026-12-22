# Evals FAQ: error analysis first, binary judges, and how to trust them

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Learn these first:** [How models are trained](../foundations/how-models-are-trained.md), [Classifier metrics](./classifier-metrics.md), [Prompt optimisation and data flywheels](../prompting/prompt-optimisation-and-data-flywheels.md). The full order is in the [prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note).

**Source:** [AI Evals: Everything You Need to Know](https://hamel.dev/blog/posts/evals-faq/), Hamel Husain and Shreya Shankar, 18 September 2026 (updated 28 November 2026). Found via The Daily Diff (tdd.cat), 2026-12-18.

**Read first:** [Evals](./evals.md#build-the-eval-set), [LLM as judge](./evals.md#llm-as-judge), [RAG and agent evals](./rag-and-agent-evals.md#agents-evaluate-the-path-as-well-as-the-answer).

The authors answer the questions they got while teaching more than 5,000 engineers and PMs. Their central message: evals start with **reading real traces and writing down what went wrong** (error analysis), not with tools, dashboards or ready-made metrics. Automated evaluators come later, only for failures you have actually seen, and each one is a classifier you must validate against human labels. They call these "sharp opinions" that work in most cases, not universal truths.

## Basic terms

- **Product evals vs benchmarks.** Model benchmarks (GPQA Diamond, MMLU, Terminal-Bench) test a model. Product evals test the whole system: model, prompts, retrieval, tools and application code. Example: an order-cancellation agent must pick the right order and wait for the tool to succeed before it confirms.
- **Trace:** the full record of one session, from the first user query to the final response, with messages, tool calls and retrievals across all agents.
- **Mechanisms:** code assertions, human review, LLM judges and online experiments.

## The minimum viable setup

- After a significant change, spend **30 minutes reviewing 20 to 50 outputs**.
- Appoint **one domain expert as a "benevolent dictator"** who makes the quality calls (a psychologist for a mental-health bot, a lawyer for legal analysis). If you need five experts to judge one interaction, the product scope may be too broad.
- A notebook or a simple custom annotation page is enough.
- Budget: the authors spend **60 to 80% of development time** on error analysis and evaluation. They treat it as part of development, like debugging.
- A **100% pass rate** may mean the evals are too easy. A 70% pass rate can say more.

## Error analysis: the core activity

```mermaid
flowchart LR
    A[About 100 diverse traces] --> B[Open coding: free notes, first failure per trace]
    B --> C[Axial coding: group notes into a failure taxonomy, count]
    C --> D[Fix obvious gaps in the prompt or product]
    D --> E[Automated evaluator only for failures that persist]
    E --> F[Validate it against human labels]
    F -.->|new traces every 2 to 4 weeks| A
```

1. **Build a dataset** of about 100 representative traces (synthetic if you have no traffic).
2. **Open coding:** a domain expert writes free-form notes on each trace. Annotate at least 30 yourself before asking an agent to help. Note the **first failure** in each trace, because errors compound downstream.
3. **Axial coding:** group the notes into a failure taxonomy and count each category.
4. **Iterate** until new traces stop producing new categories (theoretical saturation).

Rules that come with it:

- **No rubric before you look.** An early rubric narrows attention. Reviewers' criteria change as they see outputs ("criteria drift"). Example: a refund bot can follow policy and still frustrate users.
- **Record problems that are not the model's fault** too, such as a shipping reply with no tracking link. Root cause comes later; some fixes are engineering or design, not evaluators.
- **What LLMs may do:** first-pass axial coding after you open-coded 30 to 50 traces, mapping notes to failure modes, suggesting prompt changes, finding patterns in annotations. **What they may not do:** the first open coding, validating their own taxonomy (one grouped crashes with slow logins), hand-labelling ground truth for a judge, and root-cause analysis. An LLM once hid "lag" complaints under generic "performance issues".
- **Do not outsource error analysis.** Non-experts label superficially and lose tacit domain knowledge. Exceptions: mechanical checks (valid email or phone format), tasks with no product context (translation), or hired subject experts (AnkiHub used 4th-year medical students).

## How many examples

| Stage | Size |
| --- | --- |
| Error discovery | About 100 diverse traces, at least the first 30 annotated by you |
| Validating a code check | Pass and Fail examples for each condition and edge case |
| Validating an LLM judge | 100 to 200 labelled examples per failure mode, split train 10 to 20%, dev 40 to 45%, test 40 to 45%, with 30 to 50 Pass and 30 to 50 Fail in dev and test |
| Repeatable eval set | Often 100+ examples over key workflows and confirmed failures |

## Finding the traces worth reading

| Method | Strength | Blind spot |
| --- | --- | --- |
| Random | Unbiased | Small batches miss rare cases |
| Clustering | Groups similar traces | Depends on the features chosen |
| Extreme values (latency, tool count) | Cheap to sort | Extremes may not mean bad quality |
| Classifier flags | Targets likely failures | Favours problems it already knows |
| Negative user feedback | Real pain | Misses unreported problems |

Keep some random traces in every batch. For rare failures, target specific tool sequences, long traces and retries. In production, re-run error analysis after big changes with **at least 100 fresh traces per 2 to 4 week cycle**, and review **10 to 20 outlier traces weekly** in between. New systems weekly, mature ones monthly, and always after an incident.

## Designing evaluators

- **Binary Pass/Fail, not 1 to 5.** Likert gaps (3 vs 4) are subjective, need bigger samples and invite the middle value. For partial progress use binary sub-checks ("4 of 5 expected facts included").
- **One metric: the "pass all" rate.** An example passes only if every check passes (80 of 100 gives 80%). Let people drill into each check, group checks into themes, and separate release-blocking checks from tolerable ones. Avoid weighted composite scores: 3.2 to 3.7 looks like progress but hides what changed.
- **Not eval-driven development.** The failure surface is effectively infinite, so imagined evaluators target the wrong things. "Write evaluators for errors you discover, not errors you imagine." Exception: explicit constraints such as "never mention competitors".
- **Cheapest check first.** Fix obvious prompt gaps (length, format) before building anything. Then regex, structural validation or execution tests. Example: for a contacts assistant, check the database for exactly one matching record. LLM judges need 100+ labels and weekly upkeep, so keep them for recurring, subjective failures.
- **One judge per failure mode**, not one judge for overall quality.
- **Skip ready-made metrics** (helpfulness, coherence) and similarity scores (BERTScore, ROUGE). At most use them to find traces to read. Similarity is useful for search and recommendation, and average pairwise similarity can measure output diversity.
- **Give the judge only the context its failure mode needs.** Extra context causes "context rot". Remove one piece at a time and check agreement with human labels.
- **Same model as task and judge** is usually fine because the judge does a narrow, different job, but self-preference bias is reported, so measure alignment.
- **"I don't know" evals:** a roughly balanced set of answerable and unanswerable questions (false premises, missing context, off-domain). A made-up answer to an unanswerable question is a failure.

## Trusting an automated judge

The authors renamed "LLM judge" to **"classifier for evals"** on their flashcards. Validate it like any classifier:

| Metric | Meaning | Example |
| --- | --- | --- |
| True positive rate (recall) | Share of real failures the judge catches | 8 of 10 = 80% |
| True negative rate | Share of good outputs the judge passes | 95 of 100 = 95% |

- Use train examples for few-shot, the dev set to refine, and a held-out test set for the final check. A much worse test score than dev means overfitting.
- When failures are rare, even a small false-alarm rate creates many needless reviews. Pick thresholds by the cost of each error type.
- **When the judge disagrees with humans:** collect at least 50 Pass and 50 Fail examples, read the disagreements (usually missing context, vague instructions or unclear criteria), and debug by hand before any automated prompt tuning, which can hide bad labels.
- Start with the strongest model to write the judge prompt, then try smaller models and measure the accuracy loss.
- Automated prompt optimizers hill-climb a fixed metric: they fix known failures but cannot find new ones. Use them last, once evals are good.

## Data, tooling and reporting

- **Synthetic data:** define dimensions (recipe app: diet, cuisine, query complexity), hand-write about 20 tuples, then generate tuples and turn each into a query in a **separate** prompt. It cannot tell you how common a failure is, and it is unreliable for complex domain documents, low-resource languages, high-stakes domains and under-represented groups.
- **Sensitive data,** in order of preference: get permission for a subset, have authorized experts review with linked evidence, redact and verify the redaction, and only then synthetic data.
- **Plugins inside someone else's harness** (an MCP server) see only part of a session. Give users a way to report a problem and share context, and keep your own tool-call logs.
- **Build a custom annotation tool.** The authors call it the most impactful investment; teams with one often iterate about 10x faster. Render data in its native form (emails as emails), keep context on one screen, add hotkeys and progress ("45 of 100"), and collapse tool outputs for very large traces.
- **Make outputs easy to check:** show intermediate results, such as extracted facts with source links that a doctor confirms before the report is written.
- **Dashboards rarely help.** Prefer a short narrative: what improved (refunds), what still fails (cancellations), root cause, next step.
- **Making the case:** do not pitch "evals". Run error analysis on 50 to 100 real conversations and share the top failure modes and fixes ("we caught 47 issues before users saw them").
- **Stale gold sets:** evals cost more to maintain than unit tests. If one always passes, run it less or retire it, and retire expensive judges first. For long-term tracking use product metrics (churn, active users, revenue).

## What this means for an FDE

1. In week one at a client, read 50 to 100 real transcripts with the client's domain expert before proposing any metric. The failure list is the first deliverable.
2. Name one client-side "benevolent dictator" for quality calls, so labels do not stall on committee debate.
3. Build each automated check for an observed failure, cheapest first: code assertion, then a binary judge with its own labelled dev and test sets.
4. Report a judge's true positive and true negative rates to the client, not just "the judge says 92%".
5. Report one pass-all rate with drill-down and a short narrative, instead of a weighted score or a generic dashboard.
6. Spend a day building a small annotation page in the client's data format. It pays back in review speed.
7. Under data restrictions, push for expert access to real data before falling back to synthetic data.

**Interview line:** "I start with error analysis: read about 100 traces, note the first failure in each, group them into a taxonomy, then build a binary evaluator only for failures that survive a prompt fix. I treat an LLM judge as a classifier and report its true positive and true negative rates on a held-out set."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What comes before any eval tooling? | Error analysis: open coding then axial coding on about 100 traces, first failure per trace |
| Why binary instead of 1 to 5? | Clearer, more consistent labels; Likert gaps are subjective and need more data |
| How do you combine many checks? | A pass-all rate with drill-down, release-blocking checks kept separate; no weighted composite |
| How do you know a judge works? | Compare with human labels on a held-out test set and report TPR and TNR |
| Should you write evals before seeing failures? | No, except for explicit constraints; build them for failures you observe |
| When is synthetic data weak? | Domain documents, low-resource languages, high-stakes domains, and judging how often a failure occurs |

## Sources and changes

- **From the article:** everything above unless marked. The copy I read ended partway through the "Tools and infrastructure" section, so the article's answers on CI versus production monitoring, guardrails versus evaluators, RAG, coding agents and multi-turn traces are not covered here.
- **Added by me:** the grouping into sections, the diagram, the tables, and the "What this means for an FDE" section and interview line.

---

[Evals](./README.md) · [Home](../../README.md)
