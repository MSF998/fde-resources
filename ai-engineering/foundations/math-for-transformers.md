# The math behind attention: vectors, dot products, matrices, softmax and a tiny neural network

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Needed for:** [Transformers: inside one block](./transformers.md#4-inside-one-block). Also useful before [how models are trained](./how-models-are-trained.md).

**Read first:** nothing. School arithmetic is enough. Every example can be done with a pen.

*Question this note answers: what are the five bits of math that attention and the transformer block use, and how do I do each one by hand?*

## How to learn this

1. Read one section, then redo its worked example on paper without looking.
2. Answer the Quick Q&A from memory.
3. Go to [section 4 of the transformers note](./transformers.md#4-inside-one-block). Its attention example uses exactly these five steps.

## 1. Vectors: a token is a list of numbers

A **vector** is an ordered list of numbers, such as `[1, 2]`. Its **dimension** is how many numbers it has. In a transformer every token becomes a vector: 768 numbers per token in GPT-2 small. In this note we use 2 numbers so you can do it by hand.

Two things you can do with vectors of the same size:

- **Add them**, number by number: `[1, 1] + [2, 0] = [3, 1]`. The residual connection in a transformer block is exactly this.
- **Scale them** by one number: `0.5 × [2, 0] = [1, 0]`. The weighted mix at the end of attention is scaling plus adding.

## 2. Dot product: how much two vectors agree

Multiply the numbers in matching positions, then add the results:

`[1, 2] · [1, 1] = 1×1 + 2×1 = 3`

- **Big and positive:** the vectors point the same way (they "agree").
- **Zero:** they have nothing in common.
- **Negative:** they point in opposite ways.

That is all "compare a query with a key" means in attention: take the dot product. A high score means "this key is what my query is looking for".

**Why divide by the square root of the dimension:** a dot product adds up one product per number, so with 64 or 128 numbers the scores get large just because there are many terms. Large scores make softmax (section 4) put almost all weight on one item, which slows learning. Dividing by √d keeps them in a sensible range. That is the "scaled" in "scaled dot-product attention".

## 3. Matrix multiplication: turning one vector into another

A **matrix** is a grid of numbers. Multiplying a vector by a matrix gives a new vector. Each output number is the dot product of the input vector with one **column** of the matrix.

Example. Input `x = [1, 1]`, matrix

```
W = | 1  0 |
    | 0  2 |
```

- Output number 1 = `x · column 1` = `[1, 1] · [1, 0]` = 1
- Output number 2 = `x · column 2` = `[1, 1] · [0, 2]` = 2

So `x × W = [1, 2]`.

**Why it matters:** Wq, Wk and Wv in attention are three such matrices. The model multiplies each token vector by them to get its query, key and value. The numbers inside the matrices are learned during training. They are part of the model's **parameters**.

**Shapes:** a vector of size 2 times a 2 by 2 matrix gives size 2. A vector of size 768 times a 768 by 3072 matrix gives size 3072. The inner sizes must match, and the output takes the matrix's column count. Stacking many token vectors as rows of one matrix lets the computer do all tokens at once, which is why transformers run well on GPUs.

## 4. Softmax: turning scores into weights that add up to 1

Softmax takes any list of numbers and turns it into positive weights that add up to 1:

1. Raise e (about 2.718) to the power of each number.
2. Divide each result by their total.

Example with scores `[2, 1, 0.1]`:

| Score | e to that power | Divided by the total (11.21) |
| --- | --- | --- |
| 2 | 7.39 | 0.66 |
| 1 | 2.72 | 0.24 |
| 0.1 | 1.11 | 0.10 |

The biggest score gets the biggest weight, but the others are not zero. A score of minus infinity becomes exactly 0, which is how a decoder hides future tokens (the "mask").

Softmax is used twice in a transformer: inside attention (scores to attention weights) and at the very end (logits to probabilities for the next token).

## 5. A basic neural network: layers, weights and an activation

A **layer** is a matrix multiplication (plus an optional added vector called a bias). An **activation function** then bends the result, so that stacking layers can learn more than straight-line patterns. The simplest one is **ReLU**: keep positive numbers, turn negatives into 0.

The transformer's **feed-forward network** is two layers with an activation between them:

1. Multiply by W1 to make the vector wider (4 times wider in the original paper and in GPT-2).
2. Apply the activation (ReLU in the original paper, GELU in GPT-2, a gated variant called SwiGLU in Llama).
3. Multiply by W2 to bring it back to the original size.

Tiny example. `x = [1, 2]`,

```
W1 = | 1 -1  0  2 |      W2 = | 1  0 |
     | 0  1 -1  1 |           | 0  1 |
                              | 1  1 |
                              | 0  1 |
```

1. `x × W1 = [1, 1, -2, 4]` (wider: 2 numbers became 4)
2. ReLU: `[1, 1, 0, 4]`
3. `[1, 1, 0, 4] × W2 = [1, 5]` (back to 2 numbers)

**Training** is how W1, W2 and every other matrix get their numbers: show the model an example, measure how wrong its prediction was (the **loss**), work out how each weight should move to reduce it (**backpropagation** gives the **gradient**), and nudge the weights. The full loop is in [how models are trained](./how-models-are-trained.md).

## Worked example: all five together

This is attention for one token, the same calculation that [the transformers note](./transformers.md#42-attention-by-hand-today-is-sunday) walks through in full.

- Query `[1, 2]`, keys `[0, 1]`, `[1, 0]`, `[1, 1]`, values `[2, 0]`, `[0, 1]`, `[2, 1]`
- **Dot products** (section 2): 2, 1, 3
- **Scale** by √2: 1.41, 0.71, 2.12
- **Softmax** (section 4): 0.28, 0.14, 0.58
- **Weighted mix** of values (section 1): `0.28×[2,0] + 0.14×[0,1] + 0.58×[2,1] = [1.72, 0.72]`

The queries, keys and values themselves came from **matrix multiplication** (section 3), and the result then goes through the **feed-forward network** (section 5).

## Interview line

"Attention is three matrix multiplications to make queries, keys and values, a dot product of each query with every key scaled by the square root of the head size, a softmax to turn those scores into weights, and a weighted sum of the values. The feed-forward network is two matrix multiplications with an activation in between."

## Quick Q&A

| Question | Answer |
| --- | --- |
| What is a dot product, in one line? | Multiply matching numbers and add them up. It measures how much two vectors agree |
| What does multiplying a vector by a matrix do? | Turns it into a new vector. Each output number is the dot product of the input with one column |
| What are Wq, Wk and Wv? | Learned matrices that turn a token vector into its query, key and value |
| What does softmax do? | Turns any scores into positive weights that add up to 1, biggest score biggest weight |
| How does a decoder hide future tokens? | Their scores are set to minus infinity before softmax, so their weights become 0 |
| Why scale scores by √d? | Without it, scores grow with the vector size and softmax becomes too sharp, which slows learning |
| What is an activation function for? | It bends the output of a layer so stacked layers can learn non-linear patterns. Without it, many layers collapse into one matrix |
| What does the feed-forward network in a block do? | Widens each token's vector, applies an activation, and shrinks it back, one token at a time |
| What is a parameter? | One learned number inside a matrix or vector of the model |

## Check yourself

1. Compute `[2, 1] · [1, 3]`.
2. Compute `[1, 0] × W` for the W in section 3.
3. Softmax `[0, 0]`. Then softmax `[0, minus infinity]`.
4. Why does a feed-forward network need an activation between its two layers?

Answers: (1) 5. (2) `[1, 0]`. (3) `[0.5, 0.5]`, then `[1, 0]`. (4) Without it, two matrix multiplications in a row equal one matrix, so the extra layer adds nothing.

## Sources

- Vaswani et al., [Attention Is All You Need](https://arxiv.org/abs/1706.03762), 2017: scaled dot-product attention, the √d scaling reason, the ReLU feed-forward network with a 4 times wider inner layer (512 to 2048).
- Radford et al., [Language Models are Unsupervised Multitask Learners](https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf) (GPT-2), 2019, and [the GPT-2 code](https://github.com/openai/gpt-2/blob/master/src/model.py): GELU and the 4 times wider feed-forward layer.
- Touvron et al., [LLaMA](https://arxiv.org/abs/2302.13971), 2023: SwiGLU activation.
- To see it visually: 3Blue1Brown's [Neural networks series](https://www.3blue1brown.com/topics/neural-networks) (chapters on attention and transformers), and Jay Alammar's [The Illustrated Transformer](https://jalammar.github.io/illustrated-transformer/).

---

[Foundations](./README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
