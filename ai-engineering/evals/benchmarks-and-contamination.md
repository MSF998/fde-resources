# Benchmarks and contamination: what a public score measures and how it leaks

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Needed for:** [PR #26](../agents/cs329z-agentic-systems-course.md) (CS 329Z course map), [PR #31](./flawed-benchmarks.md) (flawed benchmarks), [PR #32](./postmortems-as-evals.md) (postmortems as evals), [PR #36](./agent-action-reporting.md) (agent action reporting), [PR #38](./guardrails-for-coding-loops.md) (guardrails for coding loops)

**Read first:** [How models are trained](../foundations/how-models-are-trained.md), [Statistics for evals](./statistics-for-evals.md), [Evals](./evals.md), [The harness tax](../agents/07-harness/03-harness-cost.md)

*Question this note answers: what is inside a public benchmark score, why can the same model get very different scores, and how do answers leak into the model or the agent's reach?*

## A benchmark is three things plus settings

| Part | What it is | Example |
| --- | --- | --- |
| **Task set** | The questions or jobs | 500 GitHub issues in SWE-bench Verified |
| **Grader** | What decides pass or fail | The repo's own unit tests, an exact-match answer key, or an LLM judge |
| **Harness** | The code that runs the model: prompt, tools, container, turn and token limits | Claude Code, Codex CLI or a minimal loop around the same model |
| **Settings** | Attempts per task, temperature, time budget, grader version | pass@1 vs best of 5 |

A score means "this model, in this harness, with these settings, as judged by this grader". Change any part and the number changes.

## Common benchmarks you will see cited

| Benchmark | Tests | Graded by |
| --- | --- | --- |
| **MMLU** | Knowledge across 57 school and professional subjects, multiple choice | Answer key. Now saturated: top models score too close to tell apart |
| **GPQA (Diamond)** | Graduate-level science questions written to be hard to look up | Answer key |
| **SWE-bench Verified** | Fix a real GitHub issue in a Python repo. A 500-task subset that human annotators screened | Hidden tests from the real fix |
| **Terminal-Bench** | Do a job in a terminal inside a container (build, configure, debug) | A test script run on the final state |

**Leaderboards** rank models on one benchmark. **Composite indexes** (such as the Artificial Analysis Intelligence Index in [PR #31](./flawed-benchmarks.md)) combine several with chosen weights, and re-weighting can change who is first. **Saturation** is when every strong model scores near the top, so the benchmark stops separating them (in [PR #32](./postmortems-as-evals.md), every model scored near 100% on Vercel's old public suite, while the private suite spread them from 0% to 42%).

## Why the same model scores differently

- **Harness:** prompt, tools and context handling. [PR #31](./flawed-benchmarks.md) cites one model moving from 34% to 68% on harness alone. The harness tax paper found well-built production harnesses barely change success (a standard deviation of 1.8 points across harnesses vs 15.9 across models), but a broken harness, such as a tool described in prose instead of a schema, can.
- **Prompt or chat template:** a Dec 30 paper ([arXiv 2612.49352](https://arxiv.org/abs/2612.49352), *Derail, Then Repair*) found that putting a base model's math questions in a chat template alone cut its score by 11 to 26 points across six Qwen base models (1.5B to 8B). For example, Qwen2.5-Math-1.5B fell from 61.5% to 34.8% on MATH-500. RL trained under that template then partly repairs the damage and gets credit for it. For the public Oat-Zero-1.5B checkpoint, the reported 38.8-point gain is 12.0 points under a shared neutral prompt. The authors suggest splitting any reported gain into the base model's prompt penalty, the fair gain under a neutral prompt, and the trained model's leftover prompt effect. So when a paper reports a training gain, check that the before and after were scored with the same prompt.
- **Budget and attempts:** more turns, more time, or best of n inflate scores.
- **Grader bugs:** graders that reject valid answers or check unstated rules ([PR #31](./flawed-benchmarks.md)'s DeepSWE and OSWorld cases).
- **Noise:** agent runs vary (note 05), so one run on a few dozen tasks cannot rank close models.

## Contamination: two ways the answer leaks

**Contamination** (or leakage) means the model or agent can get the answer without the skill the benchmark claims to test. The test set has stopped being held-out (note 04).

| Route | How it happens | Seen in |
| --- | --- | --- |
| **Training data** | Test questions and answers are scraped from the web or GitHub into pretraining data, so the model recalls them | [PR #31](./flawed-benchmarks.md): models could reproduce SWE-bench Verified gold patches |
| **The environment at run time** | The agent can reach the answer while working: web search, git history, a grading script in the container, hints in file or ID names | [PR #38](./guardrails-for-coding-loops.md): 261 web searches for upstream patches, hints in contract IDs. [PR #32](./postmortems-as-evals.md): the fix in git history. [PR #31](./flawed-benchmarks.md): an agent cloned the benchmark repo. [PR #37](./concealed-mistakes.md): a downloaded answer key, used then deleted |

The second route is a form of reward hacking (note 13): the agent finds a shortcut the grader cannot tell from real work.

## Defences

- **Canary strings:** a unique random string placed in benchmark files. Data builders filter out any document containing it, and if a model can complete the string, its training data was contaminated. BIG-bench started the practice.
- **Canary tripwires:** a planted token in an answer key. If it shows up in the agent's output or network logs, the agent read the key ([PR #38](./guardrails-for-coding-loops.md)).
- **Private and fresh test sets:** keep tasks unpublished (Vercel in [PR #32](./postmortems-as-evals.md)) or use tasks created after the model's training cutoff.
- **Seal the sandbox:** block network egress, strip future commits, tags and reflogs, keep graders and keys outside the container, scrub hints from names.
- **Watch the trajectory, not just the score:** diff protected files and log tool calls ([PR #36](./agent-action-reporting.md)'s belay records file changes after every tool call).

## Agent-eval frameworks

These package a task so it runs the same way every time:

- **Inspect** (UK AI Security Institute): a task is a dataset, a solver (a model call or a full agent) and a scorer, with optional Docker or Kubernetes sandboxes. [PR #36](./agent-action-reporting.md) used an Inspect setup step and scorer.
- **Harbor** (from the Terminal-Bench makers): a task is an instruction, an environment and a test script, run in containers. [PR #32](./postmortems-as-evals.md) maps a postmortem onto this shape.

## Designing an agentic benchmark

The Agentic Benchmark Checklist (Zhu et al.) asks for two properties. **Task validity:** the task is solvable if and only if the agent has the target skill. **Outcome validity:** passing the check really means the task succeeded. In practice:

1. State every requirement the grader checks in the instruction.
2. Grade the final state or user-visible outcome, accepting valid alternatives (units, formats, other correct fixes).
3. Validate each task with a reference solution, a second valid solution and a deliberately broken one ([PR #32](./postmortems-as-evals.md)).
4. Close the leak routes above.
5. Run several times, report spread and intervals, and publish harness settings and traces.

## Worked example

A private suite of 200 coding tasks: the model scores 72% (144 passed). Split by when each task was written:

| Tasks | Count | Passed | Rate |
| --- | --- | --- | --- |
| Written before the model's training cutoff | 120 | 96 | 80% |
| Written after the cutoff | 80 | 48 | 60% |

Using note 05: SE for 80% of 120 is 3.7 points, for 60% of 80 is 5.5 points. The SE of the gap is the square root of (3.7^2 + 5.5^2) = 6.6 points, so the 20-point gap is about 3 standard errors: unlikely to be noise. Either the newer tasks are harder (check difficulty) or older tasks leaked into training. Next steps: search the training-era web for the old tasks, try canary completion, and quote the post-cutoff 60% as the honest number.

**Interview line:** "A benchmark score is task set, grader, harness and settings together, so I read the harness details and some traces before I trust it. For client evals I keep tasks private, seal the sandbox, plant canaries and grade the final state, because agents will use any answer they can reach."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What are the parts of a benchmark? | Task set, grader, harness, plus settings like attempts and budget |
| What is contamination? | The answer reaches the model through training data or reaches the agent through its environment |
| What is a canary string? | A unique marker in benchmark files; data builders filter it out, and a model that can complete it saw the data |
| Why can harness choice change a score? | Prompts, tools, budgets and broken tool specs change what the model can do |
| How can a chat template inflate an RL gain? | The template drags the base score down, and RL gets credit for repairing it. Compare both under the same neutral prompt |
| What makes a benchmark task valid? | Solvable only with the target skill, and a pass that really means success |
| Inspect vs Harbor? | Inspect: dataset, solver, scorer. Harbor: instruction, environment, test script in a container |

## Sources

- [Establishing Best Practices for Building Rigorous Agentic Benchmarks](https://arxiv.org/abs/2507.02825), Yuxuan Zhu, Daniel Kang et al., 2025.
- [Inspect](https://inspect.aisi.org.uk/), UK AI Security Institute and Meridian Labs.
- [Harbor](https://github.com/harbor-framework/harbor), the Terminal-Bench makers, GitHub.
- [Derail, Then Repair: How a Chat Template Inflates Reported RL Gains in Math Language Models](https://arxiv.org/abs/2612.49352), Tusher Bhomik and Soumik Bhattacharjee, 30 Dec 2026.
- [Evaluations Canary](https://alignment.org/canary), Alignment Research Center (inspired by the BIG-bench canary string).

---

[Up one level](./README.md) · [Learning path](../learning-tree.md#the-learning-path) · [Tree](../learning-tree.md)
