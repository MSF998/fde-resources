# One LoRA adapter for agentic coding at every reasoning level

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

Most of the cost of my Bedrock agents is output tokens on long tool loops, and clients ask an FDE to cut that cost without losing accuracy. This post shows a measured way to do it on an open model: a small LoRA adapter trained with RL inside the agent's own harness, so the model learns to solve the same tasks with fewer tokens and tool calls. It also shows the evaluation habits I should copy when I claim a saving to a client: paired comparisons, bootstrap intervals and a check for leaked answers. And it is a clean example of why an adapter trained on one prompt setting may not carry over to another.

**Source:** [The finest Qwen4 harness adapters: a single LoRA adapter for efficient agentic coding at every reasoning level](https://huggingface.co/blog/qwen4-harness-adapters), Younes Belkada, Ben Burtenshaw, Nathan Habib, Lysandre Debut, Joel Niklaus, Lewis Tunstall and others (Hugging Face blog), 18 December 2026. Picked for the daily AI engineering reading list, 21 December 2026.

**Read first:** [GRPO](./grpo-group-relative-policy-optimisation.md) (new prerequisite), [Fine-tuning and LoRA](./fine-tuning-and-lora.md), [LoRA fine-tuning pitfalls](./lora-fine-tuning-pitfalls.md), [Chat templates and prompt parity](../inference/chat-templates-and-prompt-parity.md), [Statistics for evals](../evals/statistics-for-evals.md)

## What they built

**Qwen4-35B-A3B-pi-adapted** is a LoRA adapter for Qwen4-35B-A3B (by the usual naming, a [mixture-of-experts](../inference/attention-variants-and-moe.md) model with 35B parameters and about 3B active per token). The base model stays frozen. The adapter was trained with RL inside the **Pi** coding-agent harness, so it learned on the same tool calls and prompts it will see in use. The goal: fewer output tokens and tool calls per solved task, at the same accuracy. Their slogan: "Think like `high`, spend like `low`."

## Why one adapter for all levels

The model has three reasoning effort levels: `low`, `high` and `xhigh`. Earlier adapters trained at one level did not transfer to the others. The authors think the [chat template](../inference/chat-templates-and-prompt-parity.md) explains it: effort is set by one sentence in the system prompt, so an adapter trained at one level only ever saw one version of that sentence. Their fix was to train on all three at once.

## How it was trained

| Choice | Detail |
| --- | --- |
| Method | GRPO with TRL's `AsyncGRPOTrainer` |
| Data | The hard subset of UltraTerminal: 447 software engineering and terminal tasks, each run at all three effort levels |
| Loss | A separate GRPO loss per effort level, averaged into one update |
| Reward | Correct answers earn reward, with a small cost for output length (scaled per level) and for the number of tool calls |
| Variants tried | No std-normalisation, different length penalties per level, a small penalty at `xhigh`, fewer always-solved tasks |
| Result of variants | The simplest baseline gave the best accuracy-to-token trade-off |
| Checkpoint shipped | Step 140 of the baseline run |

## Results

Benchmarks: Terminal-Bench 2.1 (89 tasks) and the hard subset of SWE-bench Pro (51 tasks), scored avg@3 (mean solve rate over three attempts).

| Finding | Figure |
| --- | --- |
| Headline | On SWE-bench Pro Hard, the adapter at `high` uses 21% fewer output tokens per solved attempt than the base model at `low` |
| Overall at step 140 | −0.4 points accuracy, −19% output tokens |
| Accuracy change per level | −4.5 to +1.6 points on Terminal-Bench 2.1; −1.0 to 0.0 on SWE-bench Pro |
| Paired token savings (same task solved by both) | 9 to 11% on Terminal-Bench 2.1, 19 to 33% on SWE-bench Pro |
| Statistical check | 95% bootstrap intervals for the accuracy change include zero in all six comparisons |
| Leakage check | None found on SWE-bench Pro; a few Terminal-Bench runs looked up published solutions, and removing them moved results by under one point |

To use it: the adapter is `harness-hub/Qwen4-35B-A3B-pi-adapted` on the Hub, or run the merged GGUF (`harness-hub/Qwen4-35B-A3B-pi-adapted-GGUF`) with llama.cpp.

## What this means for an FDE

1. **Train in the real harness.** The adapter learned on Pi's prompts and tools; moved to another harness, the gains may not hold.
2. **Train on every prompt variant you will serve.** One changed system-prompt sentence was enough to break transfer.
3. **Report tokens per solved task, paired.** Comparing only overall averages hides where savings come from.
4. **Say when a change is within noise.** "No significant accuracy change" is the honest claim here, not "same accuracy".
5. **Keep the cost terms small.** A big length penalty invites the model to quit early, a form of reward hacking.

**Interview line:** "They cut output tokens by about a fifth on agentic coding with a LoRA adapter trained by GRPO inside the agent's own harness, rewarding correct answers with a small cost for length and tool calls. Training across all effort levels mattered, because effort is one sentence in the chat template, and they checked the accuracy change with bootstrap intervals and looked for leaked answers."

## Interview question

*A client wants to cut the token bill of a coding agent on an open model without losing accuracy. How would you design the training and prove the result?*

Answer outline: LoRA adapter on the frozen base, RL (GRPO) in the production harness on tasks the model sometimes solves; reward correctness plus a small length and tool-call cost; train on every prompt setting you serve; report paired tokens per solved task and accuracy with bootstrap intervals; check for answer leakage; ship the adapter separately so rollback is a config change.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What stays frozen? | The base model; only the LoRA adapter is trained |
| Why did earlier adapters not transfer across effort levels? | Effort is one system-prompt sentence, and each adapter saw only one version of it |
| Which RL method? | GRPO, with one loss per effort level averaged |
| Headline saving? | 21% fewer output tokens per solved attempt on SWE-bench Pro Hard at `high` vs base at `low` |
| Was accuracy lost? | Overall −0.4 points; every interval included zero |

## Sources and changes

- **From the article:** the setup, training choices, figures, leakage check and model names.
- **Added by me:** the FDE section, the interview line and question, and the GRPO prerequisite note.

---

[Foundations](./README.md) · [Home](../../README.md)
