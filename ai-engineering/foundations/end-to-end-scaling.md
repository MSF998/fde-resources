# End-to-end scaling favours smaller models

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

As an FDE I will often have to argue that a smaller model is the better choice: cheaper to serve, cheaper to fine-tune, and good enough once it is tuned for the client's task. For ServiceNow ticket routing or a healthcare classifier, a client may assume the largest model wins. This study shows that even on training compute alone, once fine-tuning (SFT) and RL are counted, the best model is about 2 to 3 times smaller than pretraining scaling laws say, and a 1B to 1.6B model beat a 3.4B one by 6 to 8 points. It also ties together my notes on training, GRPO and cost.

**Source:** [How to fit end-to-end scaling laws](https://sadhikamalladi.github.io/blog/2026/12/16/end-to-end-scaling/), Ziyang Jack Cai and Nicholas Roberts (Princeton) and Sadhika Malladi (UC San Diego), 16 December 2026. Read from a stored copy dated 21 December 2026. Picked for the daily AI engineering reading list, 22 December 2026.

**Read first:** [Scaling laws](./scaling-laws.md) (new prerequisite), [How models are trained](./how-models-are-trained.md), [Reinforcement learning and reward hacking](./reinforcement-learning-and-reward-hacking.md), [GRPO](./grpo-group-relative-policy-optimisation.md)

*Question this note answers: if you count SFT and RL as well as pretraining, how big should the base model be?*

## The claim

Pretraining scaling laws pick a base model that is **too large** for the final, post-trained model. Fitting IsoFLOP laws to the whole pipeline (pretraining, then SFT, then RL with checkable rewards on code and maths) puts the compute-optimal size about **2 to 3 times smaller**, trained on more tokens. At 10²¹ FLOPs, a 998M or 1.6B model beats the pretraining-optimal 3.4B model by **6 to 8 points of pass@1**.

## The setup

| Part | What they did |
| --- | --- |
| Base models | Public Delphi/Marin checkpoints at seven budgets, 3×10¹⁸ to 3×10²⁰ FLOPs, with C ≈ 6ND |
| SFT | Dolci-Instruct-SFT, 0.5% of pretraining tokens D |
| RL | DAPO/GRPO-style RL for 1% of D in trained tokens, on code and maths with checkable answers |
| Evaluation | 512 held-out problems, 32 attempts each at temperature 1.0 |
| Compute counted | Pretraining + SFT + RL updates ("learning") + rollout generation ("search"). Serving cost not counted |

**The metric:** −log E[p], the negative log of the mean single-attempt pass rate. They chose it because raw pass@1 saturates and per-problem log-loss blows up on unsolved problems. They also track pass@1, pass@4 and pass@32.

## Results

| Stage you optimise for | Optimal size at 10²¹ FLOPs |
| --- | --- |
| Pretraining loss | about 3.4B |
| SFT loss | about 1.7B |
| After RL (−log E[p]) | about 1.1B |

- **The slope stays put.** The exponent b in log N* = a + b · log C is about 0.35 to 0.40 at every stage; the whole line just shifts down.
- **Held-out check** (runs not used in the fit): 998M and 1.6B each beat every 3.4B seed by 6 to 8 points on pass@1 and also lead on pass@32. The authors read the pass@32 lead as evidence the gain is not only "sharpening" the model's existing answers. 2.5B trailed 1.6B.
- **Search dominates RL for weak models.** On the smallest models about 90% of RL compute is spent generating attempts, because a weak model rarely solves a prompt. At larger sizes search falls below half.
- **Tool use replication:** a similar shift of about 2.7×, but the slope depends on k: pass@1 flattens toward b ≈ 0.2, pass@32 steepens toward 0.4 to 0.5.
- **More RL helps.** Raising RL to 20% of pretraining compute reached the same accuracy with about a third less total compute. Their fits put the best RL share at about 15 to 23% of total compute, far above the usual 1% of D.

## Caveats the authors give

- SFT and RL budgets were fixed fractions in the main sweep; sizing SFT jointly was not tested.
- Mostly code and maths, plus one tool-use replication. Mixed-task RL is untested.
- Below 1B was not tested at 10²¹, so the left side of the U is unmapped; 998M and 1.6B are statistically tied.
- **Serving cost is not included.** Counting it would push the best size smaller still, but that is my inference, not their result.
- These are small models (≤3.4B) and small budgets; whether the 2-3× shift holds at frontier scale is open.

## What this means for an FDE

- **Size for the task after tuning, not for the raw model.** If a client will fine-tune or run RL on their task, a smaller base model can end up better and is cheaper to serve.
- **Pick the metric first.** The best size changes between pass@1 (one answer, like a ticket router) and pass@32 (many tries with a checker, like code generation).
- **Budget for search.** If you run GRPO on a weak model, most of the compute goes into generating attempts that fail. Starting from a stronger SFT checkpoint cuts that.
- **Arguing cost with a client:** "Published results show the best model for a tuned task is often 2 to 3 times smaller than the pretraining-optimal one. Let's test a small model tuned on your tickets against the large one before paying for it." Back it with [self-hosting vs the API](../cost/05-self-hosting-vs-api.md).

**Interview line:** "Pretraining scaling laws optimise the wrong target. When you count SFT and RL compute and score the final task, the compute-optimal model is two to three times smaller and trained on more tokens. At 10²¹ FLOPs a 1.6B model beat the 3.4B pretraining-optimal one by 6 to 8 points."

## Interview question

*A client wants to fine-tune a model to route ServiceNow tickets and says "just take the biggest model we can afford". How would you argue for testing a smaller one?*

Answer outline: end-to-end results show the optimum shifts 2-3× smaller once post-training is counted; the router needs pass@1, where the shift is clear; a smaller model is cheaper to fine-tune, to run RL on and to serve; propose a head-to-head eval on held-out tickets with the same tuning budget, and choose on accuracy and cost per ticket.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is "end-to-end" here? | Pretraining + SFT + RL compute, scored on the final task |
| How much smaller is the optimal model? | About 2 to 3 times, trained on more tokens |
| Example at 10²¹ FLOPs? | 998M or 1.6B beat 3.4B by 6 to 8 points of pass@1 |
| What eats RL compute for small models? | Generating attempts (search), about 90% for the smallest |
| Is serving cost included? | No |
| Best RL share of total compute, by their fits? | About 15 to 23% |

## Sources

- [How to fit end-to-end scaling laws](https://sadhikamalladi.github.io/blog/2026/12/16/end-to-end-scaling/), Cai, Roberts and Malladi, 16 December 2026. All numbers above are from this post.
