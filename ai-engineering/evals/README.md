# Evals

Measuring whether a system works: the first thing to define in an AI design and the thing to re-run on every change.

## Index

| Open | What it covers |
| --- | --- |
| [Evals note](./applied-ai-05-evals-safety-and-agentic-systems.md) | Similarity and rubrics, why evals, LLM as judge, adversarial testing, regression harness, two system designs, interview questions |

## Jump to

- [Evaluation basics](./applied-ai-05-evals-safety-and-agentic-systems.md#evaluation-basics)
- [Why evals](./applied-ai-05-evals-safety-and-agentic-systems.md#why-evals)
- [LLM as judge](./applied-ai-05-evals-safety-and-agentic-systems.md#llm-as-judge)
- [Where to run evals](./applied-ai-05-evals-safety-and-agentic-systems.md#where-to-run-evals)
- [Adversarial evals and prompt injection](./applied-ai-05-evals-safety-and-agentic-systems.md#adversarial-evals-and-prompt-injection)
- [Regression harness](./applied-ai-05-evals-safety-and-agentic-systems.md#regression-harness)
- [System design: agentic code reviewer](./applied-ai-05-evals-safety-and-agentic-systems.md#system-design-agentic-code-reviewer)
- [System design: self-updating API documentation](./applied-ai-05-evals-safety-and-agentic-systems.md#system-design-self-updating-api-documentation)
- [Other notes](./applied-ai-05-evals-safety-and-agentic-systems.md#other-notes)
- [Interview questions](./applied-ai-05-evals-safety-and-agentic-systems.md#interview-questions)

## Check yourself

Answer from memory, then open the note.

1. How can you compare model output with a human answer?
2. What is a rubric? Name four metrics.
3. What makes an eval good, and why keep the suite small?
4. How does a regression harness protect a prompt or model change?

## Related

- [Observability](../observability/): seeing the same system in production, where bad traces become new eval cases.

---

[Up one level](../README.md) · [Home](../../README.md)
