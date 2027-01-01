# Evals

Measuring whether a system works: the first thing to define in an AI design and the thing to re-run on every change.

## Index

| Open | What it covers |
| --- | --- |
| [Evals](./evals.md) | Tool-independent ideas: similarity, old and modern metrics, rubrics, why evals, building an eval set, LLM as judge and its biases, choosing rubrics, offline vs online, where to run them, the regression harness |
| [RAG and agent evals](./rag-and-agent-evals.md) | The four RAGAS metrics, golden datasets, agent evals, passive and inline online scoring |
| [Evals in LangSmith](./langsmith-evals.md) | Datasets, targets, evaluators and experiments, running RAG evals with `aevaluate`, the online LLM judge, attaching scores to traces |
| [Adversarial testing](./adversarial-testing.md) | Attack types, prompt injection, token smuggling, system prompt extraction, defences, generating attack cases |
| [Human oversight of agents](./human-oversight-of-agents.md) | Decision levels L1 to L5, disclosure and objection rates, measuring whether reviewers understand agent decisions, what to build into a client deployment |
| [Worked designs](./worked-designs.md) | Agentic code reviewer and self-updating API docs: pipeline, ordering, idempotency, capacity |
| [Grade the final state](./grade-the-final-state.md) | Crash-testing agents in a fake world with injected faults |
| [Classifier metrics](./classifier-metrics.md) | How to tell whether a judge or monitor can be trusted |
| [Calibrated probabilities](./calibrated-probabilities.md) | When "90% sure" should mean right 9 times in 10: reliability diagrams, ECE, Brier score and thresholds |
| [Evals FAQ](./evals-faq.md) | Error analysis first, binary judges, and how to trust them |
| [raven-1: judging million-token trajectories](./raven-1-trajectory-judge.md) | LangChain's two-step judge: a 70M model picks the relevant chunks, a pruned 35B-A3B decision model answers with evidence pointers; 77.3 vs 85.3 for a frontier model at $1.14 vs $497 per 1,000 traces (self-reported) |
| [Classic ML on your eval scores](./classic-ml-on-eval-scores.md) | A gradient-boosted tree copies each evaluator's verdicts from trace features; importance, ALE and SHAP show what drives pass and fail, and caught a judge that passed empty answers |
| [Statistics for evals](./statistics-for-evals.md) | How big a gap has to be before it means anything |
| [Real-session evals](./real-session-evals.md) | Measuring how a model works with users, not just whether it solves tasks |
| [commontraces](./commontraces-agent-traces.md) | An open CC0 dataset of real Claude Code and Codex sessions, redacted on the contributor's device; using real traces for evals |
| [Placebo review comments](./placebo-review-comments.md) | Coding agents accepted 37% of planted useless review comments (59% of real ones); planted negatives and shadow copies for testing an LLM reviewer that rewrites its own guidance |
| [Automating eval engineering](./automating-eval-engineering.md) | LangChain's skill has a coding agent read the repo and traces, interview you, and build containerised Harbor eval tasks; reading the verifier's trajectory to catch reward hacking |
| [Measuring agent reliability](./measuring-agent-reliability.md) | How often "done" really means done |
| [Benchmarks and contamination](./benchmarks-and-contamination.md) | What a public score measures and how it leaks |
| [The rise and fall of hallucinated citations](./hallucinated-citations.md) | Fake references in arXiv CS fell 65% from their late-2025 peak; how they were measured, why tool use helps, and a citation-check eval for RAG |
| [Vending-Bench 3](./vending-bench-3.md) | Pairs of agents run a simulated business for a year on token budgets: budget burn, silent filters, power struggles, and scoring the end state |
| [Postmortems as evals](./postmortems-as-evals.md) | Turning your own incidents into a private test suite |
| [Flawed benchmarks](./flawed-benchmarks.md) | Why a public score should not pick your model |
| [Agent action reporting](./agent-action-reporting.md) | Coding agents leave most notable changes out of their final report |
| [Interpretability and monitors](./interpretability-and-monitors.md) | Catching misbehaviour from inside and outside the model |
| [Concealed mistakes](./concealed-mistakes.md) | When a coding agent hides what it did |
| [How current models misbehave](./how-current-models-misbehave.md) | LangChain Labs gave 13 models access they shouldn't use: many used it and left it out of their reports, and renaming one key moved misuse from 38% to 94% |
| [Guardrails for multi-agent coding](./guardrails-for-coding-loops.md) | Gates in the loop beat instructions in the prompt |

Cohort session 5 is spread across the evals, adversarial testing and worked designs files.

## Jump to: evals

- [Evaluation basics](./evals.md#evaluation-basics)
- [Why evals](./evals.md#why-evals)
- [Build the eval set](./evals.md#build-the-eval-set)
- [LLM as judge](./evals.md#llm-as-judge)
- [Choosing rubrics: four layers plus tool use](./evals.md#choosing-rubrics-four-layers-plus-tool-use)
- [Offline and online evaluation](./evals.md#offline-and-online-evaluation)
- [Where to run evals](./evals.md#where-to-run-evals)
- [Regression harness](./evals.md#regression-harness)

## Jump to: RAG and agent evals

- [The four RAGAS metrics](./rag-and-agent-evals.md#the-four-ragas-metrics-what-each-one-compares)
- [A golden dataset for RAG](./rag-and-agent-evals.md#a-golden-dataset-for-rag)
- [Agents: evaluate the path](./rag-and-agent-evals.md#agents-evaluate-the-path-as-well-as-the-answer)
- [Passive and inline online evaluation](./rag-and-agent-evals.md#online-evaluation-for-rag-passive-and-inline)

## Jump to: LangSmith

- [Offline evaluation](./langsmith-evals.md#offline-evaluation-dataset-target-evaluators)
- [Running RAG evals with aevaluate](./langsmith-evals.md#running-rag-evals-with-aevaluate)
- [Online evaluation with an LLM judge](./langsmith-evals.md#online-evaluation-with-an-llm-judge)
- [Attaching scores to traces](./langsmith-evals.md#attaching-scores-to-traces-in-code)

## Jump to: human oversight

- [Agents make decisions, not just tasks](./human-oversight-of-agents.md#what-changed-agents-make-decisions-not-just-tasks)
- [Do people understand what the agent did?](./human-oversight-of-agents.md#do-people-understand-what-the-agent-did)
- [What this means for an FDE](./human-oversight-of-agents.md#what-this-means-for-an-fde-deploying-agents)

## Jump to: adversarial testing and worked designs

- [Attack types](./adversarial-testing.md#attack-types)
- [Defences](./adversarial-testing.md#defences)
- [System design: agentic code reviewer](./worked-designs.md#system-design-agentic-code-reviewer)
- [System design: self-updating API documentation](./worked-designs.md#system-design-self-updating-api-documentation)

## Check yourself

Answer from memory, then open the notes.

1. How can you compare model output with a human answer? What is a rubric, and what are four rubric metrics?
2. Where do eval cases come from, and how do you keep the set small?
3. Name three biases of an LLM judge and a fix for each.
4. How do you evaluate a RAG system, and why separately for retrieval and generation?
5. How do you evaluate an agent beyond its final answer?
6. Where can evals run, and what is the difference between an eval and a guardrail?
7. What is a regression harness and what should it block?
8. What is token smuggling, and where should the real guard sit?
9. How does the code reviewer deduplicate webhooks and order PR events?
10. How would you size the code reviewer, starting from PRs per second?
11. Why are BLEU and ROUGE rarely used for LLMs, and which rubric metrics can be plain code?
12. What are the four parts of an offline evaluation in LangSmith?
13. Which RAGAS metrics need the expected answer, and what falls if an irrelevant chunk is ranked first?
14. What does a golden dataset row contain, and why does the pipeline never see the reference answer?
15. Passive or inline online evaluation: which adds latency, and when is it worth it?
16. Why is a human approval gate not proof of oversight, and what would you measure instead?

## Related

- [Observability](../observability/): seeing the same system in production, where bad traces become new eval cases.
- [AI system design](../ai-system-design.md): where evals fit in the design steps.
- [RAG](../rag/) and [prompting](../prompting/): what evals measure and the injection defences.

---

[Up one level](../README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
