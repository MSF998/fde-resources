# The math behind attention: vectors, dot products, matrices, softmax and a tiny neural network

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Needed for:** [Transformers: inside one block](./transformers.md#4-inside-one-block). Also useful before [how models are trained](./how-models-are-trained.md).

**Read first:** nothing. School arithmetic is enough. Every example can be done with a pen.

*Question this note answers: where do a token's numbers come from, what are the five bits of math that attention and the transformer block use, and how do I do each one by hand?*

## How to learn this

1. Start with section 0 (tokens), then read one section at a time and redo its worked example on paper without looking.
2. Answer the Quick Q&A from memory.
3. Go to [section 4 of the transformers note](./transformers.md#4-inside-one-block). Its attention example uses exactly these five steps.

## 0. Tokens: where the vectors come from

A model cannot read letters. It only does arithmetic on numbers. So before anything else, text goes through three steps: **split it into tokens, turn each token into an ID, look up a vector for each ID.**

```mermaid
flowchart LR
    T["Today is Sunday"] --> S[1. Tokeniser splits it]
    S --> P["Today | is | Sunday"]
    P --> I[2. Each piece gets its ID]
    I --> N["[ID 1, ID 2, ID 3]"]
    N --> E[3. Embedding table lookup]
    E --> V[Three vectors of 768 numbers]
```

### What a token is

A **token** is a small chunk of text that the model treats as one unit. It is usually a whole common word, a piece of a rarer word, a punctuation mark or a space. Roughly, one token is about three quarters of an English word, so 100 words are about 130 tokens. It is not always one word:

| Text | How a GPT-style tokeniser tends to split it |
| --- | --- |
| `Today is Sunday` | `Today`, ` is`, ` Sunday`: three common words, three tokens |
| A long or rare word | Often split into a few pieces, each of which is a common chunk of letters |
| A rare name, or a word in a less common language | Several small pieces, sometimes single letters |

Note the space: ` is` (space then "is") is a different token from `is` at the start of a line. The space belongs to the word after it.

### How the tokens are made: byte-pair encoding (BPE)

The list of tokens (the **vocabulary**) is decided once, before the model is trained, by running an algorithm over a large amount of text. Most LLMs use **byte-pair encoding**:

1. Start with single characters (strictly, single bytes) as the only tokens.
2. Count every pair of neighbouring tokens in the training text.
3. Merge the most frequent pair into one new token, and add it to the vocabulary.
4. Repeat until the vocabulary reaches a chosen size.

Tiny example. Pretend the whole training text is: `low` 5 times, `lower` 2 times, `lowest` 2 times.

| Round | Most frequent pair | Count | New token | `lowest` now looks like |
| --- | --- | --- | --- | --- |
| Start | | | | `l o w e s t` |
| 1 | `l` + `o` | 9 | `lo` | `lo w e s t` |
| 2 | `lo` + `w` | 9 | `low` | `low e s t` |
| 3 | `low` + `e` | 4 | `lowe` | `lowe s t` |

Common words end up as one token, rare words stay as a few pieces. Any text can still be written, because the single characters never leave the vocabulary. The merge list is then frozen: the **tokeniser** applies the same merges, in the same order, to any new text.

### Token IDs

Every entry in the vocabulary has a fixed position, its **ID**. GPT-2's vocabulary has 50,257 entries, so its IDs run from 0 to 50,256. The tokeniser's output is just a list of IDs, for example `Today is Sunday` → `[ID of "Today", ID of " is", ID of " Sunday"]`. (The exact numbers depend on the tokeniser. To see real ones, paste text into OpenAI's [tokenizer page](https://platform.openai.com/tokenizer) or run `tiktoken` in Python.) Each model family has its own tokeniser and vocabulary, so the same text gives different IDs in GPT-2, Llama and Claude. [Tokens, IDs and decoding](./tokens-ids-and-decoding.md) covers special tokens such as end-of-text, which also get IDs.

### From ID to vector: the embedding table

The model's first layer is the **embedding table**: one row per vocabulary entry, and each row is a list of numbers.

- In GPT-2 small: 50,257 rows, each 768 numbers long. That table alone is about 38.6 million of the model's 124 million parameters.
- Looking up a token is just "take row number ID". No calculation.
- Before training, every row is random. Training nudges the rows (along with every other weight, see section 5) so that tokens used in similar ways end up with similar lists of numbers. That is why the vector for ` Sunday` ends up close to ` Monday`.

Then position information is added (or applied inside attention, see [section 3 of the transformers note](./transformers.md#3-worked-example-today-is-sunday)), and the vectors go into the first transformer block.

## 1. Vectors: a token is a list of numbers

A **vector** is an ordered list of numbers, such as `[1, 2]`.

**Dimension** just means **how long the list is**:

| Vector | Dimension |
| --- | --- |
| `[1, 2]` | 2 |
| `[0.3, -1.2, 0.8]` | 3 |
| One token in GPT-2 small | 768 |
| One token in GPT-2 XL | 1,600 |
| One token in GPT-3 | 12,288 |

Two everyday examples:

- A point on a map is two numbers, latitude and longitude. Dimension 2.
- A colour on screen is three numbers, red, green and blue, such as `[255, 165, 0]` for orange. Dimension 3.

A token vector works the same way, just with far more numbers: each token is a point in a space with 768 directions instead of 2 or 3. The difference from the map is that **nobody names the directions.** No single number means "is a day of the week" or "is plural". Training sets all 768 numbers together, and meaning shows up as which tokens sit close to each other, not as a label on one number. A bigger dimension gives each token more room to carry detail, at the cost of more parameters and more compute.

Every vector inside one model has the same dimension, so they can be compared and added. In this note we use dimension 2 so you can do everything by hand.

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
| What is a token? | A chunk of text (a word, part of a word, punctuation or a space) that the model treats as one unit |
| How is the vocabulary built? | Byte-pair encoding: start from single characters, repeatedly merge the most frequent neighbouring pair, stop at a chosen size |
| How does a token ID become a vector? | It picks one row of the embedding table. The rows are learned in training |
| What does "dimension 768" mean? | Each token is a list of 768 numbers |

## Check yourself

1. Using the BPE example in section 0, what would round 4 merge if `lower` appeared 3 times instead of 2? (Answer: `lowe` + `r`.)
2. Compute `[2, 1] · [1, 3]`.
3. Compute `[1, 0] × W` for the W in section 3.
4. Softmax `[0, 0]`. Then softmax `[0, minus infinity]`.
5. Why does a feed-forward network need an activation between its two layers?

Answers: (2) 5. (3) `[1, 0]`. (4) `[0.5, 0.5]`, then `[1, 0]`. (5) Without it, two matrix multiplications in a row equal one matrix, so the extra layer adds nothing.

## Sources

- Sennrich et al., [Neural Machine Translation of Rare Words with Subword Units](https://arxiv.org/abs/1508.07909), 2015: byte-pair encoding for text and the merge loop above (its own toy example uses `low`, `lower`, `newest` and `widest`).
- GPT-2 paper (below), section 2.2: byte-level BPE and the 50,257-entry vocabulary. Embedding table size is 50,257 × 768 = 38,597,376.
- OpenAI's [tokenizer page](https://platform.openai.com/tokenizer) and the [tiktoken](https://github.com/openai/tiktoken) library, to see real splits and IDs. The "about three quarters of a word" rule of thumb is OpenAI's, for English text.
- Vaswani et al., [Attention Is All You Need](https://arxiv.org/abs/1706.03762), 2017: scaled dot-product attention, the √d scaling reason, the ReLU feed-forward network with a 4 times wider inner layer (512 to 2048).
- Radford et al., [Language Models are Unsupervised Multitask Learners](https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf) (GPT-2), 2019, and [the GPT-2 code](https://github.com/openai/gpt-2/blob/master/src/model.py): GELU and the 4 times wider feed-forward layer.
- Touvron et al., [LLaMA](https://arxiv.org/abs/2302.13971), 2023: SwiGLU activation.
- To see it visually: 3Blue1Brown's [Neural networks series](https://www.3blue1brown.com/topics/neural-networks) (chapters on attention and transformers), and Jay Alammar's [The Illustrated Transformer](https://jalammar.github.io/illustrated-transformer/).

---

[Foundations](./README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
