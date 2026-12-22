# How models are trained: what loss, gradients and held-out sets actually mean

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Needed for:** [PR #58](./silent-post-training-failures.md) (silent post-training failures), [PR #30](../evals/evals-faq.md) (evals FAQ), [PR #38](../evals/guardrails-for-coding-loops.md) (guardrails for coding loops). Also the base for research notes 12 (fine-tuning and LoRA) and 13 (reinforcement learning).

**Read first:** [Foundations: how an LLM works](./notes.md#4-how-an-llm-works), [Foundations: weights, precision and architecture](./notes.md#weights-precision-and-architecture), [Transformers: inside one block](./transformers.md#4-inside-one-block)

*Question this note answers: how does training change a model's weights, and why can a falling loss or a good perplexity still hide a broken model?*

## The loop in one picture

The foundations note says the weights are "learned" and then fixed. Training is the loop that does the learning. It repeats four steps millions of times.

```mermaid
flowchart LR
    B[Take a batch of examples] --> F[Forward pass: predict next tokens]
    F --> L[Loss: how wrong was each prediction]
    L --> G[Backpropagation: gradient for every weight]
    G --> U[Update: weight minus learning rate x gradient]
    U --> B
```

| Term | Plain meaning |
| --- | --- |
| **Forward pass** | Run the input through the model, exactly as at inference, and get a probability for every possible next token at every position |
| **Loss** | One number that says how wrong the predictions were. Lower is better |
| **Cross-entropy (next-token loss)** | For each position, take the probability the model gave to the token that really came next, and score it as minus its logarithm. A confident right guess scores near 0, a confident wrong guess scores high |
| **Gradient** | For each weight, the direction and size of change that would raise the loss. You move the opposite way |
| **Backpropagation** | The method that computes all those gradients efficiently: start from the loss and use the chain rule backwards through every layer, reusing the values saved during the forward pass |
| **Gradient descent** | The update rule: new weight = old weight minus learning rate x gradient |
| **Learning rate** | The step size. Too large and the loss jumps around or blows up; too small and training crawls |
| **Batch and step** | A batch is a group of examples processed together. One weight update per batch is one step |
| **Epoch** | One full pass over the training data. Large pretraining runs see most of their data about once; fine-tuning often runs a few epochs over a small set |
| **Optimiser** | The update rule in practice. Adam, the common one, keeps two running averages per weight, which is why training needs far more memory than serving |

Every next token in every training text is a free label, which is why language models can learn from raw text with no human labelling. Fine-tuning uses the same loop on smaller, curated examples (note 12).

**The loss only rewards copying the targets.** It has no idea what "correct" means beyond "the token that was in the data". [PR #58](./silent-post-training-failures.md)'s fourth failure follows directly: every training completion left `<think>` unclosed, so training lowered the loss by teaching the model to leave it unclosed. Bad targets give a well-trained bad model.

## Overfitting and held-out sets

**Overfitting** is when a model memorises its training examples instead of learning the pattern, so it scores well on them and worse on anything new. The sign is training loss still falling while loss on unseen data starts rising. Dropout, which you met inside the transformer block, is one defence.

The data is split three ways:

| Set | Used for | Rule |
| --- | --- | --- |
| **Training set** | Computing the loss and updating weights | The model sees it many times |
| **Validation (dev) set** | Choosing settings: learning rate, epochs, which checkpoint, prompt wording | Never trained on, but every choice made on it slowly leaks into the model, so it gets "used up" |
| **Test set (held-out)** | One final, honest score | Touched once, at the end. Never used to make choices |

A **held-out set** is any data kept away from whatever is being tuned. The idea is wider than model training:

- **[PR #30](../evals/evals-faq.md):** an LLM judge's prompt is a thing being tuned. The FAQ splits labelled examples into train (few-shot examples), dev (refine the prompt) and test (final check), and warns that a much worse test score than dev score means the judge overfit.
- **[PR #38](../evals/guardrails-for-coding-loops.md):** an agent's own tests are written while it can see its code, so they are not held-out. Google graded builds against a hidden answer key and held-out mutants the agent never saw. That is the same rule applied to agents.
- **Note 10** covers what happens when held-out data leaks into training: contamination.

## Perplexity and why it is not task quality

**Perplexity** is the exponential of the average cross-entropy loss per token. Read it as "on average, the model was as unsure as if it were choosing between this many equally likely tokens". Lower is better, and it is the standard number on a training dashboard.

It is not a measure of usefulness:

1. **It rewards predicting the data, not being right.** A fluent wrong answer can have low perplexity.
2. **Small, fatal errors barely move it.** In [PR #58](./silent-post-training-failures.md), a 4-bit quant added an extra `)` or `]` to generated code. One wrong token among hundreds changes the average loss very little, yet the code fails with `SyntaxError`. Only running the code (HumanEval) showed the drop from 87.80% to 57.93%.
3. **It depends on the tokeniser.** Models that split text differently are not comparable on perplexity.
4. **On the training set it measures memory.** Report it only on held-out text.

## Worked example

Prompt so far: "The cat sat on the". The model gives: "mat" 0.60, "floor" 0.30, everything else 0.10.

- If the real next token is "mat": loss = -ln(0.60) = 0.51.
- If it is "floor": loss = -ln(0.30) = 1.20. Less confident in the right answer, higher loss.
- Average loss of 2.0 per token over a test text gives perplexity e^2.0 = 7.4.

One update for a single weight: value 0.800, gradient 0.5, learning rate 0.01. New value = 0.800 - 0.01 x 0.5 = 0.795. Real models do this for billions of weights at once.

Steps: 10,000 fine-tuning examples, batch size 32, 3 epochs. Steps per epoch = 10,000 / 32 = 312.5, so 313. Total = 939 steps.

Overfitting in numbers (illustrative): training loss 2.1, 1.6, 1.2, 0.8 over four epochs, validation loss 2.2, 1.8, 1.9, 2.3. Validation is best after epoch 2, so that checkpoint is the one to keep.

**Interview line:** "Training is a loop: forward pass, cross-entropy loss on the next token, backpropagation for the gradients, and a small step against them. A falling loss only proves the model copies its targets better, so I judge the result on a held-out set with a task metric, such as running the code, not on perplexity."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What loss do language models train on? | Cross-entropy on the next token: minus the log of the probability given to the true next token |
| What does backpropagation do? | Computes every weight's gradient by applying the chain rule backwards from the loss |
| How do you spot overfitting? | Training loss keeps falling while validation loss rises |
| Why keep a test set separate from the dev set? | Choices made on the dev set leak into the model; the test set gives one honest final score |
| Why is perplexity not task quality? | It scores predicting text, ignores rare fatal errors like a broken bracket, and depends on the tokeniser |
| Can a model with low training loss still be wrong? | Yes, if the training targets were wrong, as with the unclosed `<think>` tags in [PR #58](./silent-post-training-failures.md) |

## Sources

- [Linear regression: Gradient descent](https://developers.google.com/machine-learning/crash-course/linear-regression/gradient-descent), Google Machine Learning Crash Course.
- [Datasets: Dividing the original dataset](https://developers.google.com/machine-learning/crash-course/overfitting/dividing-datasets), Google Machine Learning Crash Course.
- [Backpropagation, intuitively](https://www.3blue1brown.com/lessons/backpropagation), Grant Sanderson, 3Blue1Brown.
- [Perplexity of fixed-length models](https://huggingface.co/docs/transformers/perplexity), Hugging Face Transformers documentation.

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
