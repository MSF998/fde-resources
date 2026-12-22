# Transformers: a deep dive

**Source:** FDE course, Week 2 Sunday live session (instructor Aashutosh Mishra), plus corrections and connecting detail from me

**Read first:** [foundations notes](./notes.md), sections 3 to 5 (the history, the generation loop, attention and weights, the context window). This note takes the same ideas and opens the box.

**Math you need first:** [the math behind attention](./math-for-transformers.md). Section 4 of this note uses five things it does not teach: vectors, dot products, matrix multiplication, softmax and a basic neural network (layers, weights, an activation). If "query compared with key" or "Wq" does not click, read that note first. It takes about 30 minutes with a pen.

**Goal:** be able to draw a transformer from memory, follow one sentence through it, and answer interview questions about it without hand waving.

## How to learn this

1. If you have not done it, work through [the math behind attention](./math-for-transformers.md).
2. Read sections 1 and 2 and draw the pipeline once from memory, without looking.
3. Follow the worked example in section 3 with a pen.
4. In section 4, redo the "attention by hand" numbers on paper. Then read sections 5 and 6 and say each piece aloud in one sentence.
5. Use section 8 (misconceptions) to catch the places where people go wrong.
6. Use section 9 to practise. Start with the 60 second answer.

## 1. Where the transformer sits

```mermaid
flowchart LR
    RNN[RNN] --> LSTM[LSTM 1997] --> ED[RNN encoder-decoder 2014] --> ATT[Encoder-decoder with attention 2014] --> TR[Transformer 2017]
    LSTM --> GRU[GRU 2014, a simpler LSTM]
    GRU --> ED
    TR --> ENC[Encoder-only: BERT]
    TR --> DEC[Decoder-only: GPT]
    TR --> BOTH[Encoder-decoder: original, T5]
```

Why it replaced the RNN family:

| RNN, LSTM, GRU | Transformer |
| --- | --- |
| Reads words one after another, so it cannot be trained in parallel | Reads all the words at once, so it trains fast on huge data |
| Forgets older words (long-term dependency) | Attention lets every word look directly at every other word |

The three families that came out of it:

| Family | Parts | Good at | Examples |
| --- | --- | --- | --- |
| Encoder-only | Encoders | Understanding text: classification, search, embeddings | BERT |
| Decoder-only | Decoders | Generating text one token at a time | GPT, Llama, Gemma |
| Encoder-decoder | Both | Turning one sequence into another: translation, summaries | The original Transformer, T5 |

The order matters: the RNN encoder-decoder came first (one RNN reads the input, another writes the output). Attention was then added to it so the writer could look back at any input word (Bahdanau et al., 2014). The transformer kept the attention and dropped the RNNs.

**Today's chat LLMs are decoder-only.** (Claude's architecture is not published, but it is generally described as a decoder-only transformer.) The session drew the encoder-decoder version because that is the original design and the easiest way to learn the parts.

## 2. The big picture

```mermaid
flowchart TD
    A[Text: Today is Sunday] --> B[1. Tokenise]
    B --> C[2. Token embedding]
    C --> D[3. Add positional embedding]
    D --> E[4. Transformer block, repeated N times]
    E --> F[5. Final layer normalisation]
    F --> G[6. Output layer: linear then softmax]
    G --> H[Probability for every token in the vocabulary]
    H --> I[7. Pick the next token]
    I -->|append it and run again| B
```

One sentence to remember: **text becomes tokens, tokens become vectors, vectors get position added, a stack of blocks refines them, and the last step turns the result into probabilities for the next token.**

## 3. Worked example: "Today is Sunday"

| Step | What happens | Result (illustrative) |
| --- | --- | --- |
| 1. Tokenise | The text is cut into tokens by a tokenisation algorithm, then each token gets an id | `Today`, ` is`, ` Sunday` become three ids |
| 2. Token embedding | Each id is looked up in a table and becomes a vector of numbers, 768 numbers per token in GPT-2 small | Three vectors of 768 numbers |
| 3. Positional embedding | Position information is added, because attention on its own does not know word order | Same shape, now carrying "first, second, third" |
| 4. Blocks | The vectors pass through N blocks. Each block lets the tokens look at each other and then refines each one | Vectors that now carry context ("Sunday" knows it follows "is") |
| 5. Final normalisation | One last layer normalisation | Cleaned vectors |
| 6. Output layer | The last token's vector becomes a score for every word in the vocabulary (the **logits**), and **softmax** turns the scores into probabilities that add up to 1 | "." 12%, "!" 3%, "," 2%, and so on |
| 7. Pick | One token is chosen, by taking the top one or sampling from the probabilities | "." |

Then the new token is added to the input and the whole thing runs again. That is the generation loop from [the foundations note](./notes.md#the-generation-loop).

**Why position needs adding:** attention compares every word with every other word at the same time, so without a position signal "dog bites man" and "man bites dog" would look the same.

**Three ways position is given, by era:**

| Model | How position is given |
| --- | --- |
| Original Transformer (2017) | A fixed pattern of sine and cosine waves, added to the token vector at the start |
| GPT-2 | A learned position table, one vector per position, added at the start (which is why step 3 above says "added") |
| Most modern open models (Llama, Gemma, and others) | **RoPE** (rotary position embedding): nothing is added at the start. Instead the query and key vectors are rotated by an angle that depends on the position, inside every attention layer |

## 4. Inside one block

Read this section in three passes: first the map (what the parts are), then attention by hand with real numbers, then how the rest of the block wraps around it.

### 4.1 The map

```mermaid
flowchart TD
    X[Input vectors] --> N1[Layer normalisation]
    N1 --> MHA[Multi-head attention]
    MHA --> D1[Dropout]
    D1 --> ADD1((Add input back))
    X --> ADD1
    ADD1 --> N2[Layer normalisation]
    N2 --> FF[Feed-forward network]
    FF --> D2[Dropout]
    D2 --> ADD2((Add back))
    ADD1 --> ADD2
    ADD2 --> Y[Output vectors, passed to the next block]
```

A block has two halves with the same shape: **normalise, do the work, drop out, add the input back.** In the first half the work is attention (tokens look at each other). In the second half the work is the feed-forward network (each token is processed on its own).

| Part | Plain meaning | Why it is there |
| --- | --- | --- |
| **Layer normalisation** | Rescales each token's vector so its numbers have a mean of 0 and a similar spread, then applies a learned scale and shift. The session called it data cleaning | Keeps the numbers in a sensible range so training stays stable |
| **Multi-head attention** | Every token scores every other token, turns the scores into weights and takes a weighted mix of what they offer. Done several times in parallel with different weights | Gives each word its context |
| **Feed-forward network** | Two matrix multiplications with an activation between them, applied to each token on its own. It widens the vector (4 times: 768 to 3072 in GPT-2 small) and shrinks it back | Processes what attention gathered. About two thirds of each block's parameters are here |
| **Dropout** | During training, randomly set some numbers to 0 | Stops the model memorising the training data (overfitting). Switched off when answering |
| **Add input back (residual)** | The half's output is added to its input, number by number | Lets information and learning flow through dozens of layers without fading. Not named in the session, I added it |

**Which order: normalise before or after?** The diagram shows **pre-norm**: normalise first, then attention, then add. That is the GPT-2 layout, and GPT-2 also added the final normalisation after the last block (step 5 in section 2). The **original 2017 paper used post-norm**: attention first, add, then normalise, written `LayerNorm(x + Attention(x))`. Pre-norm became the default because deep stacks train more stably with it. Most modern open models (Llama and others) use pre-norm with a cheaper variant called RMSNorm.

### 4.2 Attention by hand: "Today is Sunday"

You need [the math note](./math-for-transformers.md) for this part. Real models use 768 or more numbers per token. Here each token has **2 numbers** so you can do every step with a pen. The numbers are made up. In a real model the matrices are learned.

**Step 1. Start with one vector per token** (after embedding and position):

| Token | Vector x |
| --- | --- |
| Today | [1, 0] |
| is | [0, 1] |
| Sunday | [1, 1] |

**Step 2. Make a query, key and value for each token** by multiplying x by three matrices (matrix multiplication, [math note section 3](./math-for-transformers.md#3-matrix-multiplication-turning-one-vector-into-another)):

```
Wq = | 1  0 |     Wk = | 0  1 |     Wv = | 2  0 |
     | 0  2 |          | 1  0 |          | 0  1 |
```

| Token | Query q = x × Wq ("what am I looking for?") | Key k = x × Wk ("what do I offer?") | Value v = x × Wv ("what I pass on") |
| --- | --- | --- | --- |
| Today | [1, 0] | [0, 1] | [2, 0] |
| is | [0, 2] | [1, 0] | [0, 1] |
| Sunday | [1, 2] | [1, 1] | [2, 1] |

Check one: Sunday's query is `[1, 1] × Wq` = `[1×1 + 1×0, 1×0 + 1×2]` = `[1, 2]`.

**Step 3. Score: dot product of Sunday's query with every key.**

- Sunday · Today: `[1, 2] · [0, 1]` = 2
- Sunday · is: `[1, 2] · [1, 0]` = 1
- Sunday · Sunday: `[1, 2] · [1, 1]` = 3

**Step 4. Scale** by √2 (the square root of the key size, here 2): **1.41, 0.71, 2.12**.

**Step 5. Softmax** turns the scores into weights that add to 1. e to those powers is 4.11, 2.03, 8.34. Their total is 14.48. So the weights are:

| Sunday attends to | Weight |
| --- | --- |
| Today | 0.28 |
| is | 0.14 |
| Sunday | 0.58 |

**Step 6. Weighted mix of the values:**

`0.28 × [2, 0] + 0.14 × [0, 1] + 0.58 × [2, 1]` = `[0.57, 0] + [0, 0.14] + [1.15, 0.58]` = **[1.72, 0.72]**

That vector is Sunday's attention output: what Sunday gathered from the sentence, mostly from itself and from Today.

**Step 7. Add the input back (residual):** `[1, 1] + [1.72, 0.72]` = **[2.72, 1.72]**. (A real model first multiplies the attention output by one more learned matrix, Wo, then adds. Left out here to keep the numbers small.)

**The mask, by hand.** In a decoder, a token may look at itself and earlier tokens only. Do the same steps for "is":

- Scores with Today, is, Sunday: `[0, 2]·[0, 1]` = 2, `[0, 2]·[1, 0]` = 0, `[0, 2]·[1, 1]` = 2
- Sunday comes later, so its score is replaced by **minus infinity** before softmax
- Scaled: 1.41, 0, minus infinity. Softmax: **0.80, 0.20, 0**
- Output: `0.80 × [2, 0] + 0.20 × [0, 1]` = **[1.61, 0.20]**. Sunday contributed nothing.

"Today", the first token, can only see itself, so its weight on itself is 1 and its output is its own value, [2, 0].

**The same thing as one formula.** Stack all queries as rows of a matrix Q, all keys as K and all values as V. Then for every token at once:

`Attention(Q, K, V) = softmax(Q × Kᵀ / √d) × V`

Q × Kᵀ is the table of every query dotted with every key (a 3 by 3 table here, n by n for n tokens, which is why cost grows with the square of the length). The mask fills the upper right of that table with minus infinity. This is equation 1 of the 2017 paper.

### 4.3 Multi-head attention

One set of Wq, Wk and Wv learns one way of scoring relevance. **Multi-head** runs several sets side by side, each on a smaller slice of the vector:

- GPT-2 small: 768 numbers per token, 12 heads, each head works with 768 / 12 = **64** numbers.
- Each head does steps 2 to 6 above with its own matrices.
- The 12 outputs (64 numbers each) are joined end to end back into 768 numbers, then multiplied by one more matrix, **Wo**, to mix them.

Why bother: different heads can learn to look for different relationships at the same time. Researchers have found heads that, for example, mostly attend to the previous token, or that find an earlier copy of the current word and copy what came after it ("induction heads", Olsson et al., 2022). Heads are not hand-assigned topics, and most do not map to one clean human idea. (The session's example, "Apple the company in one head, the fruit in another", is a teaching analogy. In practice "Apple" gets its meaning from attending to words such as "iPhone" or "pie", and that happens across many heads and layers.)

### 4.4 The rest of the block

After attention and its residual add, Sunday's vector goes through the second half: normalise, then the **feed-forward network** (widen, activation, shrink back, as in [math note section 5](./math-for-transformers.md#5-a-basic-neural-network-layers-weights-and-an-activation)), dropout during training, and add back again. The feed-forward network sees one token at a time. Attention is the only place in the block where tokens exchange information.

**Each block refines the vectors.** The output of block 1 goes into block 2, then block 3, and so on, so each pass adds a bit more understanding. Early blocks tend to pick up simple patterns, later ones more abstract meaning. Every block has the same structure but its own weights. The shape never changes: 3 tokens of 768 numbers go in, 3 tokens of 768 numbers come out.

## 5. Encoder, decoder and how they connect

- **Encoder:** reads the whole input at once and builds a rich representation of it. Every token can look at every other token, in both directions.
- **Decoder:** produces the output one token at a time. Each token can only look at itself and the tokens before it (this is called masking, worked by hand in section 4.2), because the future does not exist yet when generating.
- **In the original design** the output of the last encoder goes into every decoder through a step called cross-attention: the decoder's queries are scored against keys and values made from the encoder's output. So an original decoder block has three parts (masked self-attention, cross-attention, feed-forward) where an encoder block has two. That is what the session meant by "output from the encoder is passed to the decoder".
- **Stacking:** several encoders on top of each other, and several decoders. The 2017 paper used 6 of each.
- **Decoder-only:** drop the encoder. The prompt is simply the first part of the sequence, and the decoder processes it and continues it. This is how GPT-style chat models work.

| Model | Layers | Vector size | Parameters |
| --- | --- | --- | --- |
| Original Transformer, base (2017) | 6 encoders + 6 decoders | 512 | about 65 million |
| GPT-2 small | 12 decoder blocks | 768 | about 124 million (the paper says 117 million) |
| GPT-2 medium | 24 | 1024 | about 355 million |
| GPT-2 large | 36 | 1280 | about 774 million |
| GPT-2 XL | 48 | 1600 | about 1.5 billion |
| GPT-3 | 96 | 12288 | 175 billion |

Newer models such as GPT-5 do not publish their size. The session confirmed that when a learner checked.

## 6. Size, parameters and dimensions

- **Parameters** are the learned numbers inside the model: the embedding tables, the attention weight matrices (Wq, Wk, Wv and more) and the feed-forward weights. "A 7 billion parameter model" has 7 billion such numbers. The session described them as the model's "skills" or "topics". That is a loose analogy only. They are weights, not a list of topics.
- **Dimension** (also called the embedding size) is how many numbers describe each token. GPT-2 small uses 768. The session described the 768 as "768 ways of asking questions" about a token. It is a vector of 768 numbers, each capturing some learned aspect of meaning or position, and no single number has a human-readable question attached.
- **More layers and a bigger dimension** mean more parameters, more capacity, and more memory and compute.
- **Size on disk** also depends on precision, the number of digits kept per weight. See weights and quantization in the [foundations note](./notes.md#weights-precision-and-architecture).
- **One transformer or several?** A language model is one stack of blocks. The session also described systems that combine several specialised transformers, for example one for text and others for images or video. That is a way of building a multimodal system. It is not a requirement of the architecture.

## 7. Context window and output limits

- The **context window** is the most tokens the model can handle in one go. For a decoder-only model it covers the prompt plus what the model has generated so far. Providers usually also set a separate, smaller **maximum output** (for example 16,000, 32,000 or 64,000 tokens).
- **Why long contexts get worse:** attention compares every token with every other, so the work grows roughly with the square of the length. And quality can drop with very long inputs (context rot, see [the foundations note](./notes.md#the-context-window-and-context-rot)). The session's answer to "why not use all 1 million tokens" was that it raises the chance of hallucination. That fits the quality point, though it is not the whole story.
- **Why output limits stay lower:** the session said bigger limits are being explored mainly for small language models, and that large models already do well enough. Treat that as the instructor's view.
- **Small language models (SLMs):** smaller models built or fine-tuned for one job. The session noted that many teams now build a small model of their own instead of fine-tuning a large one.

## 8. Common misconceptions

| Said in the session or often heard | What is right |
| --- | --- |
| "LLMs are decoder-only because the encoders are frozen" | Decoder-only models have no encoder at all. "Frozen" means weights that are not updated during fine-tuning, which is a different idea |
| "GPT-2 has 12 encoders and 12 decoders" | GPT-2 is decoder-only, so it has 12 decoder blocks |
| "Encoders and decoders must be the same number" | True in the original paper, but only a convention. Encoder-only and decoder-only models do not have both |
| "Parameters are skills or topics the model knows" | They are learned numbers (weights) |
| "768 dimensions are 768 questions asked about a token" | It is a vector of 768 numbers. The questions line is only an analogy |
| "The model is random because attention scores change between runs" | For the same input the calculation up to the probabilities is the same by design. The variation comes from picking the next token from those probabilities. (On GPUs, tiny rounding differences between runs can still happen, but that is a side effect, not how the model works) |
| "Each attention head handles one meaning, like Apple the company in one head and the fruit in another" | Heads learn their own patterns during training. Some are easy to describe (previous token), most are not, and meaning is built across many heads and layers |
| "Position is always added to the token vector at the start" | True for the original paper and GPT-2. Most modern open models use RoPE, which rotates queries and keys inside attention instead |
| "The original Transformer normalises before attention" | The 2017 paper normalised after the residual add (post-norm). Normalising first (pre-norm) came with GPT-2 and is standard now |
| "More layers always means better" | More layers add capacity but also cost, and need much more data to train |
| "Attention is the only thing in a transformer" | The block also has normalisation, a feed-forward network, dropout and residual connections |

## 9. Interview prep

### Explain a transformer in 60 seconds

"A transformer turns text into tokens, and each token into a vector, then adds position information because attention alone has no sense of order. The vectors go through a stack of identical blocks. Each block has multi-head attention, where every token looks at every other token to gather context, followed by a feed-forward network, with layer normalisation, dropout and residual connections around them. At the end, an output layer turns the last vector into a probability for every token in the vocabulary, softmax makes them add to 1, and the next token is picked from those. Then the new token is added and the loop repeats. Chat models such as GPT use the decoder-only version, where each token can only look at the ones before it. The big win over RNNs is that all tokens are processed in parallel and any token can attend directly to any other, which is why it scales to huge data."

### Quick Q&A

| Question | Answer |
| --- | --- |
| Why did the transformer replace RNNs and LSTMs? | It processes all tokens in parallel, so it trains fast on huge data, and attention connects any two tokens directly, so it does not forget long-range context |
| What are the steps from text to the next word? | Tokenise, token embedding, add positional embedding, N transformer blocks, final normalisation, output layer with softmax, then pick a token |
| Why do we need positional embedding? | Attention treats the input as a set and has no sense of order. The original paper and GPT-2 add a position vector to each token, most modern models rotate queries and keys by position (RoPE) |
| What is inside a transformer block? | Layer normalisation, multi-head attention, a feed-forward network, dropout and residual connections |
| Explain query, key and value | The query is what a token is looking for, the key is what each token offers, the value is what it passes on. Scores come from comparing the query with the keys, and the output is the weighted mix of the values |
| What is multi-head attention and why use it? | Attention run in parallel with different weights, each on a slice of the vector, so the model can track several kinds of relationship at once. The heads' outputs are joined and mixed by one more matrix |
| Write the attention formula | softmax(Q Kᵀ / √d) V. Dot every query with every key, scale, softmax into weights, then take the weighted sum of the values |
| What does the feed-forward network do? | Widens each token's vector (4 times in GPT-2), applies an activation, shrinks it back. It works on each token separately |
| Pre-norm or post-norm? | The 2017 paper normalised after the residual add. GPT-2 and most models since normalise first, because deep stacks train more stably that way |
| How does the decoder hide future tokens? | Scores for later positions are set to minus infinity before softmax, so their weights become 0 |
| Encoder versus decoder? | The encoder reads the whole input in both directions. The decoder generates one token at a time and only sees earlier tokens |
| Why are GPT-style models decoder-only? | Their job is to continue text, which only needs the generating part. The prompt is just the start of the sequence |
| What is dropout, and is it used at inference? | Randomly switching off numbers during training to prevent overfitting. It is switched off when the model answers |
| What do softmax and logits mean? | Logits are the raw scores for every token. Softmax turns them into probabilities that add up to 1 |
| Where does randomness in the output come from? | From choosing the next token. The model gives probabilities, and sampling settings such as temperature decide how the choice is made |
| What is a parameter, and what does "7B" mean? | A parameter is a learned number (weight). 7B means about 7 billion of them |
| What is the embedding dimension? | How many numbers represent each token, for example 768 in GPT-2 small |
| Why is a long context window costly or risky? | Attention cost grows roughly with the square of the length, and quality can fall off with very long inputs (context rot) |
| How is a decoder different during training and answering? | In training the model is shown whole sequences and learns to predict each next token, with dropout on. When answering it generates one token at a time with dropout off |
| What is overfitting? | Memorising the training data instead of learning patterns. Training accuracy is high and test accuracy is poor |

### Follow-ups interviewers ask

- "Why divide by the square root of the dimension in attention?" Dot products add up one product per number, so they grow with the vector size. Large scores make softmax put nearly all weight on one token, and its gradients become tiny, which slows learning.
- "How does the model avoid recomputing everything for each new token?" It stores the keys and values of earlier tokens (a KV cache).
- "How are the order and the meaning of a token both kept?" In the original paper and GPT-2, position is added to the token's meaning vector at the start. With RoPE, the meaning vector is left alone and position is applied by rotating queries and keys.
- "How would you make it handle longer inputs?" Retrieve only the relevant parts (RAG) instead of filling the window, or use models built for longer context.

### Whiteboard checklist

Draw the pipeline of section 2, then one block as in section 4.1, write the attention formula next to it, and say the one-sentence version aloud. If you can do both in two minutes you have the interview answer.

## Check yourself

Answer from memory, then open the notes.

1. List the steps from the text "Today is Sunday" to the next word.
2. Why is positional embedding needed?
3. What are query, key and value? Using the matrices in section 4.2, compute the attention output for "Today is Sunday" with "Today" as the query token, without the mask. (Answer: weights about 0.20, 0.40, 0.40, output about [1.20, 0.80].)
4. What is in a block, and what does each part do?
5. What is the difference between an encoder and a decoder, and which kind are GPT-style models?
6. What is a parameter, and what is the embedding dimension?
7. Why are very long context windows a problem?
8. Where does randomness in the output come from?

## Notes

- **Source:** the Week 2 Sunday transcript is a 2.5 hour Zoom capture with gaps. The tokenisation and embedding explanation the instructor promised ("in the next 5 minutes") falls in a missing stretch, so section 3 is written from the pipeline he drew plus standard knowledge. The numbers in the worked example are illustrative.
- **What came from the session:** the lineage from RNN to GPT, the encoder and decoder idea, the flow of tokenisation then token embedding then positional embedding then blocks, layer normalisation, multi-head attention, dropout, softmax and logits, GPT-2 layer counts, parameters, dimensions, context and output limits, and small language models.
- **What I added:** the three model families, the query, key and value explanation, residual connections, masking and cross-attention, the model size table, the 60 second answer, the follow-ups and the misconceptions table. The size table and the 2017 figures come from the published papers and model cards, so check them if you quote them.
- **Corrections to the session:** the decoder-only reason, the GPT-2 encoder and decoder count, the meaning of parameters and of 768 dimensions. These are in the misconceptions table. The instructor's view that attention scores vary between runs is addressed there too, as it is in the foundations note.
- **Left out:** the quiz, hackathon discussion and feedback, requests for the code, learner career advice, and the OpenAI "parameter golf" question, which the instructor had not studied.
- **Still to come, per the instructor:** activation functions, forward and backward propagation, and the detail of each component in dedicated sessions. Until then, [the math behind attention](./math-for-transformers.md) covers activations and [how models are trained](./how-models-are-trained.md) covers backpropagation.
- **Review on 20 December 2026:** added the math prerequisites note and the link to it; rewrote section 4 as a map, attention by hand with numbers, multi-head attention and the rest of the block; added pre-norm versus post-norm, the three ways position is given (including RoPE), the decoder mask by hand, cross-attention detail, and the attention formula; fixed the order of the history diagram (encoder-decoder came before attention was added to it); replaced the "Apple in one head, fruit in another" explanation of multi-head attention, which over-promises; added the new points to the misconceptions, Q&A and check-yourself lists. Headings 1 to 9 kept, so links from other notes still work.

**Next for images:** [V1. How an image becomes tokens](../vision/01-how-an-image-becomes-tokens.md) uses everything above, with patches in place of words.

## Sources

- Vaswani et al., [Attention Is All You Need](https://arxiv.org/abs/1706.03762), 2017: architecture, post-norm `LayerNorm(x + Sublayer(x))`, sine and cosine positions, the attention formula and √d scaling, multi-head attention with 8 heads of 64, the 6 + 6 layers and base model size.
- Radford et al., [Language Models are Unsupervised Multitask Learners](https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf) (GPT-2), 2019, section 2.3: normalisation moved to the input of each sub-block and an extra one after the final block. Model sizes in table 2.
- Xiong et al., [On Layer Normalization in the Transformer Architecture](https://arxiv.org/abs/2002.04745), 2020: why pre-norm trains more stably than post-norm.
- Su et al., [RoFormer: Enhanced Transformer with Rotary Position Embedding](https://arxiv.org/abs/2104.09864), 2021: RoPE. Touvron et al., [LLaMA](https://arxiv.org/abs/2302.13971), 2023: pre-norm with RMSNorm, SwiGLU and RoPE in a modern model.
- Bahdanau et al., [Neural Machine Translation by Jointly Learning to Align and Translate](https://arxiv.org/abs/1409.0473), 2014: attention added to an RNN encoder-decoder.
- Olsson et al., [In-context Learning and Induction Heads](https://transformer-circuits.pub/2022/in-context-learning-and-induction-heads/index.html), 2022: examples of attention heads with an identifiable job.
- Brown et al., [Language Models are Few-Shot Learners](https://arxiv.org/abs/2005.14165) (GPT-3), 2020: 96 layers, 12288 dimensions, 175 billion parameters.

---

[Foundations](./README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
