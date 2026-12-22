# Prompt optimisation and data flywheels: tuning prompts against a metric, and feeding production back into it

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Needed for:** [PR #26](../agents/cs329z-agentic-systems-course.md) (Stanford CS 329Z study map), [PR #30](../evals/evals-faq.md) (evals FAQ)
**Read first:** [How models are trained](../foundations/how-models-are-trained.md), [Classifier metrics](../evals/classifier-metrics.md), [Managing prompts: versioning](./managing-prompts.md#2-prompt-versioning-strategies), [Evals](../evals/evals.md)

*Question this note answers: what are compound AI systems, DSPy and GEPA, why can an optimiser overfit a metric, and what is a data flywheel?*

## 1. Compound AI systems

A **compound AI system** is a system with several interacting parts: more than one model call, retrievers, tools and plain code. A RAG bot (rewrite query, retrieve, answer, check citations) is one; so is every agent. The term comes from a 2024 Berkeley blog post that argued most strong results now come from systems, not from a single model.

The problem: each step has its own prompt, and changing one prompt changes what the next step sees. Hand-tuning five prompts that depend on each other is slow guesswork. **Automated prompt optimisation** treats the prompts as settings and lets a program search for better ones against a score.

## 2. DSPy in three words: signatures, modules, optimisers

**DSPy** (Stanford) is a Python framework that writes and tunes prompts for you. You describe *what* each step does; it works out *how* to prompt for it.

| Piece | What it is | Example |
| --- | --- | --- |
| Signature | The input and output fields of one step, plus an instruction | `"ticket -> category"` |
| Module | A step that uses a signature with a prompting strategy | `dspy.Predict`, `dspy.ChainOfThought` (adds reasoning), `dspy.ReAct` (tool loop) |
| Program | Modules wired together in normal Python | Classify, then retrieve, then draft a reply |
| Metric | A function that scores one output, optionally with written feedback | `def metric(example, pred, trace=None)` returning 1 or 0 |
| Optimiser | Searches prompts (instructions and few-shot examples) to raise the metric | `optimizer.compile(program, trainset=..., valset=...)` |

Main optimisers: **BootstrapFewShot** runs the program on training examples and keeps the traces that pass the metric as few-shot demonstrations; **MIPROv2** searches instructions and demonstrations together; **GEPA** is described below. Compare this with training in note 04: the metric plays the role of the loss, but instead of changing weights by gradients, the optimiser changes text by trial and error.

## 3. GEPA: optimising by reflection

**GEPA** (Genetic-Pareto, Agrawal et al.) runs the program, then hands a strong "reflection" model the full traces (reasoning, tool calls, outputs) and the metric's feedback, and asks it in plain language: what went wrong, and how should the instruction change? It proposes new prompts, scores them on a validation set, and keeps a **Pareto frontier**: every candidate that is best on at least some examples, so good partial ideas can later be combined. The paper reports beating the RL method GRPO by 6% on average with up to 35 times fewer rollouts, and beating MIPROv2 by over 10%. That is why it suits teams with a few hundred examples, not millions.

## 4. The risk: overfitting the metric

An optimiser climbs whatever number you give it. This is **Goodhart's law**: when a measure becomes a target, it stops being a good measure.

- **Overfitting the data:** a prompt that scores well on the examples it was tuned on and worse on new ones, exactly as in note 04. Hence three splits: **train** (for proposals), **validation** (for picking the winner), **test** (touched once at the end). DSPy's own docs warn that without a separate validation set GEPA deliberately overfits.
- **Overfitting the metric:** the score rises but the behaviour you care about falls, because the metric did not check it. The repo's [Werk case](../agents/06-several-agents/02-one-agent-vs-many.md#a-prompt-optimizer-that-overfit): GEPA raised correct card choice from 40% to 93%, but "ask before acting" fell from 79% to 29%.
- **Blind to new failures:** [PR #30](../evals/evals-faq.md)'s point. An optimiser fixes failures your evals already catch; it cannot find new ones. So build trustworthy evals first, validate any LLM judge (note 06), and optimise last.

## 5. The data flywheel

A **data flywheel** is a loop where using the product creates the data that improves it. For LLM apps (Shankar, 2024):

```mermaid
flowchart LR
    A[Production traces] --> B[Sample and label: pass or fail, with notes]
    B --> C[Eval set and judge few-shot examples]
    C --> D[Improve: fix prompts, optimise, A/B test]
    D --> A
    B -.-> E[Corrected traces become demonstrations, later fine-tuning data]
```

Labels age: new failure modes appear, users change and model APIs shift under you, so keep sampling and labelling ([PR #30](../evals/evals-faq.md)'s "100 fresh traces every 2 to 4 weeks"). Corrected traces are first used as few-shot examples; turning them into fine-tuning data (note 12) is a later, heavier step.

## Worked example

Illustrative numbers. A ticket-routing step has 300 labelled tickets: 150 train, 50 validation (DSPy's docs advise keeping the validation set small but representative), 100 test. The metric is 1 if the category matches the label.

| Stage | Validation | Test |
| --- | --- | --- |
| Hand-written prompt | 71% | 70% |
| After GEPA, light budget | 88% | 85% |

A 3-point drop from validation to test is normal noise. If test had been 72%, the prompt was overfit to the tickets it was tuned and picked on. Then a slice check: on the 12 tickets where the right answer is "needs more info, ask the user", the new prompt gets 4 right against 9 before, because the metric rewarded always picking a category. Fix: add those cases to the metric, re-run, and version the winning prompt like any other release.

**Interview line:** "I treat prompts as parameters: with DSPy or GEPA I optimise them against a validated metric, using separate train, validation and test sets, and I check slices the metric does not cover, because an optimiser will happily trade them away. The eval set itself keeps growing from labelled production traces, which is the data flywheel."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Compound AI system? | Several models, retrievers, tools and code working together, each step with its own prompt |
| DSPy signature vs module? | Signature is the input/output contract; module is the prompting strategy that fulfils it |
| What does GEPA do differently? | A model reads full traces and feedback, rewrites the instruction, and keeps a Pareto set of candidates |
| Why three data splits? | Train for proposals, validation to pick, test once for an honest score |
| Why optimise last? | Optimisers only fix failures your metric already catches; they cannot find new ones |
| What is a data flywheel? | Production traces get labelled, become evals and examples, improve the system, which makes new traces |

## Sources

- [The Shift from Models to Compound AI Systems](https://bair.berkeley.edu/blog/2024/02/18/compound-ai-systems/), Zaharia, Khattab et al., Berkeley AI Research blog (2024)
- [GEPA: Reflective Prompt Evolution Can Outperform Reinforcement Learning](https://arxiv.org/abs/2507.19457), Agrawal et al., arXiv (2025)
- [GEPA optimisation tutorial](https://dspy.ai/current/getting-started/gepa-optimization/), DSPy documentation
- [Data Flywheels for LLM Applications](https://www.sh-reya.com/blog/ai-engineering-flywheel/), Shreya Shankar (2024)

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
