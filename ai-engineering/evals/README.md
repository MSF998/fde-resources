# Evals

Measuring whether a system works: the first thing to define in an AI design and the thing to re-run on every change.

## Index

| Open | What it covers |
| --- | --- |
| [Evals](./evals.md) | Similarity, old and modern metrics, rubrics, running evals in LangSmith, metrics, why evals, building an eval set, LLM as judge and its biases, evals for RAG and agents, where to run them, the regression harness |
| [Adversarial testing](./adversarial-testing.md) | Attack types, prompt injection, token smuggling, system prompt extraction, defences, generating attack cases |
| [Worked designs](./worked-designs.md) | Agentic code reviewer and self-updating API docs: pipeline, ordering, idempotency, capacity |

Cohort session 5 is spread across these three files.

## Jump to: evals

- [Evaluation basics](./evals.md#evaluation-basics)
- [Why evals](./evals.md#why-evals)
- [Build the eval set](./evals.md#build-the-eval-set)
- [Running evals in LangSmith](./evals.md#running-evals-in-langsmith)
- [Online evaluation with an LLM judge](./evals.md#online-evaluation-with-an-llm-judge)
- [Passive and inline online evaluation](./evals.md#passive-and-inline-online-evaluation-for-rag)
- [LLM as judge](./evals.md#llm-as-judge)
- [Choosing rubrics: four layers plus tool use](./evals.md#choosing-rubrics-four-layers-plus-tool-use)
- [Evals for RAG and agents](./evals.md#evals-for-rag-and-agents)
- [The four RAGAS metrics](./evals.md#the-four-ragas-metrics-what-each-one-compares)
- [A golden dataset for RAG](./evals.md#a-golden-dataset-for-rag)
- [Where to run evals](./evals.md#where-to-run-evals)
- [Regression harness](./evals.md#regression-harness)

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

## Related

- [Observability](../observability/): seeing the same system in production, where bad traces become new eval cases.
- [AI system design](../ai-system-design.md): where evals fit in the design steps.
- [RAG](../rag/) and [prompting](../prompting/): what evals measure and the injection defences.

---

[Up one level](../README.md) · [Home](../../README.md)
