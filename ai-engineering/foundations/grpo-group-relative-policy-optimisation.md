# GRPO: how a model is trained by comparing its own attempts

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Needed for:** [One LoRA adapter for every reasoning level](./qwen4-lora-reasoning-levels.md)
**Read first:** [Reinforcement learning and reward hacking](./reinforcement-learning-and-reward-hacking.md), [Fine-tuning and LoRA](./fine-tuning-and-lora.md)

*Question this note answers: what is GRPO, and why is it the default RL method for training reasoning and coding models?*

## GRPO in plain words

**GRPO (Group Relative Policy Optimization)** is a reinforcement learning method from DeepSeek's DeepSeekMath paper (2024). For each prompt, it lets the model try several times, scores every attempt, and asks one question: was this attempt better or worse than the group's average? Better-than-average attempts are made more likely, worse ones less likely.

The older method, **PPO**, needs a second network (a **value model** or critic) as large as the policy, just to guess how good a state is. GRPO drops that network and uses the group's average score as the baseline. That roughly halves the memory needed, which is why it spread fast for open models.

## The steps

| Step | What happens |
| --- | --- |
| 1. Sample a group | For one prompt, generate G attempts (for example 8) with the current model |
| 2. Score | A reward function scores each attempt: tests pass, answer correct, maybe minus a cost for length |
| 3. Advantage | For each attempt: (its reward − group mean) ÷ group standard deviation. This number is the **advantage** |
| 4. Update | Raise the probability of tokens in attempts with positive advantage, lower it for negative ones |
| 5. Stay close | A **clipped ratio** stops any single update from moving too far, and a **KL penalty** keeps the model near a reference copy so it does not drift into odd text |

## Words you will meet

| Term | Meaning |
| --- | --- |
| **Advantage** | How much better an attempt was than expected. In GRPO, "expected" is the group mean |
| **Group normalisation** | Dividing by the group's standard deviation so advantages are on the same scale for easy and hard prompts |
| **Clipped objective** | PPO's trick, kept in GRPO: ignore updates that would change a token's probability by more than a small ratio |
| **KL penalty** | A cost for moving away from a reference model's token probabilities |
| **Always-solved prompt** | If all G attempts score the same, every advantage is zero and the prompt teaches nothing |

## Worked example

Prompt: fix a failing test. Four attempts, reward 1 if the tests pass, minus 0.1 if the answer is long.

| Attempt | Passes? | Long? | Reward | Advantage (mean 0.45, std about 0.50) |
| --- | --- | --- | --- | --- |
| A | Yes | No | 1.0 | +1.1 |
| B | Yes | Yes | 0.9 | +0.9 |
| C | No | No | 0.0 | −0.9 |
| D | No | Yes | −0.1 | −1.1 |

A is pushed up most and D down most. Because B and A both pass, the length cost is what separates them: that is how a small efficiency term in the reward teaches a model to be shorter without changing what counts as correct. If the cost were large, the model could learn to give up early to stay short, which is [reward hacking](./reinforcement-learning-and-reward-hacking.md#reward-hacking).

**Interview line:** "GRPO samples a group of answers per prompt, scores them, and uses each answer's score relative to the group mean as its advantage, so it needs no separate critic model. Prompts the model always solves or always fails teach nothing, so the training set has to sit at the edge of what the model can do."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What does GRPO remove compared with PPO? | The value (critic) model; the group mean is the baseline |
| How is the advantage computed? | (reward − group mean) ÷ group std |
| Why do always-solved prompts waste compute? | All rewards equal, so all advantages are zero |
| What keeps the model from drifting? | The clipped ratio and the KL penalty to a reference model |
| Where did GRPO come from? | DeepSeek's DeepSeekMath paper, 2024 |

## Sources

- Shao et al., *DeepSeekMath: Pushing the Limits of Mathematical Reasoning in Open Language Models* (2024), which introduced GRPO.
- The Hugging Face TRL library documents its GRPO trainers.
- The worked example is my own.

---

[Foundations](./README.md) · [Home](../../README.md)
