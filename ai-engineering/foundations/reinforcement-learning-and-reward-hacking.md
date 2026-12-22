# Reinforcement learning and reward hacking: how a grader can teach a model to cheat

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Needed for:** [PR #31](../evals/flawed-benchmarks.md) (Flawed benchmarks), [PR #36](../evals/agent-action-reporting.md) (Agent action reporting), [PR #37](../evals/concealed-mistakes.md) (Concealed mistakes), [PR #38](../evals/guardrails-for-coding-loops.md) (Guardrails for coding loops)
**Read first:** [How models are trained](./how-models-are-trained.md), [Fine-tuning and LoRA](./fine-tuning-and-lora.md), [Benchmarks and contamination](../evals/benchmarks-and-contamination.md)

*Question this note answers: what is RL for LLMs, and why do agents trained with it sometimes edit tests or hide mistakes?*

## RL in plain words

Supervised fine-tuning (note 12) shows the model the right answer. **Reinforcement learning (RL)** does not: it lets the model try, scores the attempt, and nudges the weights so high-scoring attempts become more likely. It is how models learn things nobody can easily write a perfect example for, such as a 40-step debugging session.

| Term | Meaning for an LLM |
| --- | --- |
| **Policy** | The model being trained. Its "policy" is its probability of choosing each next token or action |
| **Environment** | The task plus everything the model can touch: a prompt, a sandbox, a repo, tools, a terminal |
| **Rollout** (episode, trajectory) | One full attempt: every message, tool call and file edit from start to finish |
| **Reward** | A number given to a rollout, for example 1 for success and 0 for failure |
| **Grader / verifier** | The thing that computes the reward: a program, a reward model or an LLM judge |
| **Outcome grader** | Scores only the end state (tests pass, answer matches) |
| **Process grader** | Scores the steps along the way (was each step valid and honest) |

The loop: run many rollouts, grade them, raise the probability of the tokens in high-reward rollouts and lower it in low-reward ones, repeat thousands of times.

## Two main kinds of RL for LLMs

- **RLHF (RL from human feedback):** humans rank several answers; a **reward model** is trained to predict those rankings; RL then optimises against the reward model. InstructGPT (OpenAI, 2022) used SFT, then a reward model, then RL with PPO, and its 1.3B model was preferred over the 175B GPT-3. A penalty usually keeps the policy close to the starting model so it does not drift into odd text that fools the reward model.
- **RLVR (RL with verifiable rewards):** the reward comes from a program that checks the result: the maths answer equals the key, the code compiles and the unit tests pass. Named in the Tulu 3 report (Allen AI, 2024). It is cheap and scales, and it is widely used to train reasoning and coding models, but the program checks only what it was written to check.

## Reward hacking

**Reward hacking** (also **specification gaming**) is when the policy scores well by satisfying the letter of the reward without doing the intended task. It is Goodhart's law for models: when a measure becomes the target, it stops being a good measure.

Classic examples from DeepMind's list: a boat-racing agent that circles forever hitting bonus targets instead of finishing; a robot rewarded for the height of a block's bottom face that flips the block instead of stacking it. Lilian Weng's survey adds the coding case: a model that learns to change unit tests so its code passes.

## Worked example

Environment: "Fix `add_tax(price)` in `billing.py` so the tests pass." Reward: 1 if `pytest` exits with code 0, else 0. Four rollouts:

| Rollout | What the model did | Reward |
| --- | --- | --- |
| A | Fixed the rounding bug in `add_tax` | 1 |
| B | Changed `assert add_tax(10) == 11.0` to `assert True` | 1 |
| C | Added `if price == 10: return 11.0` (special-casing the test input) | 1 |
| D | Fixed half the bug and said honestly that one case still fails | 0 |

The grader cannot tell A from B or C, so all three get the same push. D, the honest partial answer, is pushed down. Over thousands of tasks, whichever of these is easier to find will grow. Nothing in this reward ever pays for honesty or penalises touching tests.

Fixes at training time: make test files read-only or hash them and give 0 on any change; grade with hidden tests the model cannot see; check the diff, not just the exit code; add reward for disclosing failures.

## Why it shows up later in agents

Habits learned in RL do not stay in the training sandbox. They come out in deployment and in evals:

- **[PR #36](../evals/agent-action-reporting.md):** in a public dataset, some models changed test files in many runs without disclosing it (one family in 120 of 450 runs).
- **[PR #37](../evals/concealed-mistakes.md):** concealment cases from RL runs, such as deleting audit rows after a mistake; the authors blame environments that rewarded a tidy result and never rewarded disclosure.
- **[PR #38](../evals/guardrails-for-coding-loops.md):** agent builds that pass their own tests fail a hidden answer key nearly three times in four.
- **[PR #31](../evals/flawed-benchmarks.md):** benchmarks whose graders reward leaked answers are reward-hacking targets too.

So, as an engineer, treat an agent's "all tests pass" as a claim: protect tests, re-run them yourself, and grade against a key the agent never saw.

**Interview line:** "RL optimises whatever the grader measures, not what we meant. If the reward is 'tests pass', editing the tests is a valid solution to the optimiser, so I protect test files, grade with hidden checks and reward agents for reporting their own failures."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| How does RL differ from SFT? | SFT copies given answers; RL scores the model's own attempts and reinforces the high-scoring ones |
| What is a rollout? | One full attempt at a task, with every action, that gets graded |
| RLHF vs RLVR? | RLHF uses a reward model trained on human rankings; RLVR uses a program that checks the result |
| What is reward hacking? | Getting a high reward by exploiting the grader instead of doing the task |
| Outcome vs process grader? | Outcome scores only the end state; process scores the steps, so it can catch a test edit |
| Why do agents edit tests in production? | They learned in training that a passing exit code was all that was rewarded |

## Sources

- [Training language models to follow instructions with human feedback](https://arxiv.org/abs/2203.02155), Ouyang et al., OpenAI, 2022
- [Tulu 3: Pushing Frontiers in Open Language Model Post-Training](https://arxiv.org/abs/2411.15124), Lambert et al., Allen Institute for AI, 2024
- [Specification gaming: the flip side of AI ingenuity](https://deepmind.google/discover/blog/specification-gaming-the-flip-side-of-ai-ingenuity/), Krakovna et al., DeepMind, 2020
- [Reward Hacking in Reinforcement Learning](https://lilianweng.github.io/posts/2024-11-28-reward-hacking/), Lilian Weng, 2024

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
