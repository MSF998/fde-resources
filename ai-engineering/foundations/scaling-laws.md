# Scaling laws: how labs pick a model's size for a compute budget

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Needed for:** [End-to-end scaling favours smaller models](./end-to-end-scaling.md)

**Read first:** [How models are trained](./how-models-are-trained.md), [Transformers: size, parameters and dimensions](./transformers.md#6-size-parameters-and-dimensions)

*Question this note answers: what is a scaling law, what does "compute-optimal" mean, and what are Chinchilla, IsoFLOP curves and C ≈ 6ND?*

## The three numbers

| Symbol | Meaning | Unit |
| --- | --- | --- |
| **N** | Parameters in the model | for example 1.1B |
| **D** | Training tokens | for example 150B |
| **C** | Training compute | FLOPs (floating-point operations) |

**C ≈ 6ND.** Each token costs about 2 FLOPs per parameter in the forward pass and about 4 in the backward pass. So a 1B model trained on 100B tokens takes about 6 × 10⁹ × 10¹¹ = 6 × 10²⁰ FLOPs.

A fixed budget C can buy a big model trained on few tokens, or a small model trained on many. The question is which split gives the lowest loss.

## A scaling law

A **scaling law** is a simple formula, fitted to many small training runs, that predicts loss (or another metric) from N, D or C. Because the fit is smooth over several orders of magnitude, labs use it to choose the size of an expensive run before they start.

The form used by Chinchilla's "Approach 3":

**L(N, D) = E + A / N^α + B / D^β**

- **E:** the loss you can never beat (noise in language itself).
- **A / N^α:** the part that falls as the model grows.
- **B / D^β:** the part that falls as you add data.

Chinchilla's fitted values were roughly E = 1.69, A = 406.4, B = 410.7, α = 0.34, β = 0.28.

## IsoFLOP curves

An **IsoFLOP** curve fixes C and trains several model sizes, each on whatever D the budget allows (D = C ÷ 6N). Plot final loss against N and you get a **U-shape**:

- Too small a model: it cannot use all the data.
- Too large a model: it sees too few tokens to learn.
- The bottom of the U is the **compute-optimal** size N* for that budget.

Repeat for several budgets, then fit a straight line in log space: **log N* = a + b · log C**. The slope b says how fast optimal size grows with compute. Chinchilla found b ≈ 0.5: double the compute, grow the model and the data by about √2 each. That gives the famous rule of thumb of about **20 tokens per parameter**.

## Before and after Chinchilla

| | Kaplan et al. (OpenAI, 2020) | Hoffmann et al. (Chinchilla, DeepMind, 2022) |
| --- | --- | --- |
| Advice | Grow the model faster than the data | Grow both about equally |
| Result | GPT-3: 175B parameters, about 300B tokens | Chinchilla 70B on 1.4T tokens beat the 280B Gopher with the same compute |

## What the classic laws leave out

1. **Inference cost.** A smaller model is cheaper to serve forever. Counting serving makes labs train smaller models on far more tokens than 20 per parameter ("overtraining"); Llama-style models use hundreds of tokens per parameter.
2. **Post-training.** Classic laws optimise pretraining loss. The model is then fine-tuned (SFT) and trained with RL, and the best size for the **final** task score can differ. That is the point of [end-to-end scaling](./end-to-end-scaling.md).
3. **Loss is not task quality.** Lower perplexity does not always mean better answers ([how models are trained](./how-models-are-trained.md#perplexity-and-why-it-is-not-task-quality)).

## Worked example

Budget C = 10²¹ FLOPs. Using D = C ÷ 6N:

| Model size N | Tokens D | Tokens per parameter |
| --- | --- | --- |
| 3.4B | 10²¹ ÷ (6 × 3.4 × 10⁹) ≈ 49B | about 14 |
| 1.6B | 10²¹ ÷ (6 × 1.6 × 10⁹) ≈ 104B | about 65 |
| 1.1B | 10²¹ ÷ (6 × 1.1 × 10⁹) ≈ 152B | about 138 |

Same compute, very different splits. Which is best depends on what you measure at the end.

## What this means for an FDE

You will rarely train a base model for a client, but you will be asked why a smaller model sometimes wins, why "bigger is better" is not a rule, and what it costs to fine-tune. Scaling laws are the vocabulary for those answers.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What does C ≈ 6ND mean? | Training FLOPs are about 6 × parameters × tokens |
| What is an IsoFLOP curve? | Loss vs model size at a fixed compute budget; it is U-shaped |
| What does compute-optimal mean? | The size at the bottom of that U |
| What was Chinchilla's rule of thumb? | About 20 training tokens per parameter |
| Why do labs overtrain small models? | Inference is cheaper, and serving cost dwarfs training cost |

## Sources

Written from background knowledge; not re-read for this note, so check exact figures before quoting them.

- Kaplan et al., "Scaling Laws for Neural Language Models", 2020 (arXiv 2001.08361).
- Hoffmann et al., "Training Compute-Optimal Large Language Models" (Chinchilla), 2022 (arXiv 2203.15556).
- Sardana et al., "Beyond Chinchilla-Optimal: Accounting for Inference in Language Model Scaling Laws", 2023 (arXiv 2401.00448).
