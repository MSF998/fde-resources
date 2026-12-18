# Transformers: a deep dive

**Source:** FDE course, Week 2 Sunday live session (instructor Aashutosh Mishra), plus corrections and connecting detail from me

**Read first:** [foundations notes](./notes.md), sections 3 to 5 (the history, the generation loop, attention and weights, the context window). This note takes the same ideas and opens the box.

**Goal:** be able to draw a transformer from memory, follow one sentence through it, and answer interview questions about it without hand waving.

## How to learn this

1. Read section 1 and 2 and draw the pipeline once from memory, without looking.
2. Follow the worked example in section 3 with a pen.
3. Read sections 4 to 6 and say each piece aloud in one sentence.
4. Use section 8 (misconceptions) to catch the places where people go wrong.
5. Use section 9 to practise. Start with the 60 second answer.

## 1. Where the transformer sits

```mermaid
flowchart LR
    RNN[RNN] --> LSTM[LSTM] --> GRU[GRU] --> ATT[Attention models] --> ED[Encoder-decoder] --> TR[Transformer 2017]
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
| Decoder-only | Decoders | Generating text one token at a time | GPT, Claude, Llama, Gemma |
| Encoder-decoder | Both | Turning one sequence into another: translation, summaries | The original Transformer, T5 |

**Today's chat LLMs are decoder-only.** The session drew the encoder-decoder version because that is the original design and the easiest way to learn the parts.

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

## 4. Inside one block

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

| Part | Plain meaning | Why it is there |
| --- | --- | --- |
| **Layer normalisation** | Rescales each vector so the numbers stay in a sensible range. The session called it data cleaning | Keeps training stable |
| **Multi-head attention** | Every token looks at every other token, several times in parallel, each time for a different kind of relationship | Gives each word its context |
| **Feed-forward network** | A small neural network applied to each token on its own | Does the processing that attention gathered the inputs for |
| **Dropout** | During training, randomly switch off some numbers | Stops the model memorising the training data (overfitting). Not used when answering |
| **Add input back (residual)** | Each step's output is added to its input | Lets information and learning flow through many layers. Not named in the session, I added it |

**Attention in one picture (query, key, value).** Each token makes three vectors from itself, using learned weight matrices (the "W" the instructor asked about, usually written Wq, Wk and Wv):

- **Query:** what am I looking for?
- **Key:** what do I offer?
- **Value:** what I pass on if you pick me.

A token compares its query with every key to get attention scores, softmax turns them into weights, and the output is the weighted mix of the values. **Multi-head** repeats this with several different sets of weights at once, so "Apple" can be understood as the company in one head and the fruit in another. The heads are then combined.

**Each block refines the vectors.** The output of block 1 goes into block 2, then block 3, and so on, so each pass adds a bit more understanding. Early blocks tend to pick up simple patterns, later ones more abstract meaning. Every block has the same structure but its own weights.

## 5. Encoder, decoder and how they connect

- **Encoder:** reads the whole input at once and builds a rich representation of it. Every token can look at every other token, in both directions.
- **Decoder:** produces the output one token at a time. It can only look at tokens before the current one (this is called masking), because the future does not exist yet when generating.
- **In the original design** the output of the last encoder goes into every decoder through a step called cross-attention. That is what the session meant by "output from the encoder is passed to the decoder".
- **Stacking:** several encoders on top of each other, and several decoders. The 2017 paper used 6 of each.
- **Decoder-only:** drop the encoder. The prompt is simply the first part of the sequence, and the decoder processes it and continues it. This is how GPT-style chat models work.

| Model | Layers | Vector size | Parameters |
| --- | --- | --- | --- |
| Original Transformer (2017) | 6 encoders + 6 decoders | 512 | about 65 million |
| GPT-2 small | 12 decoder blocks | 768 | about 124 million |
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
| "The model is random because attention scores change between runs" | For the same input the calculation up to the probabilities is the same. The variation comes from picking the next token from those probabilities |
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
| Why do we need positional embedding? | Attention treats the input as a set and has no sense of order, so position is added to each token |
| What is inside a transformer block? | Layer normalisation, multi-head attention, a feed-forward network, dropout and residual connections |
| Explain query, key and value | The query is what a token is looking for, the key is what each token offers, the value is what it passes on. Scores come from comparing the query with the keys, and the output is the weighted mix of the values |
| What is multi-head attention and why use it? | Attention run in parallel with different weights, so the model captures several kinds of relationship at once, such as Apple the company and Apple the fruit |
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

- "Why divide by the square root of the dimension in attention?" It keeps the scores from growing too large, which would make softmax too sharp and training unstable.
- "How does the model avoid recomputing everything for each new token?" It stores the keys and values of earlier tokens (a KV cache).
- "How are the order and the meaning of a token both kept?" Position is added to the token's meaning vector at the start.
- "How would you make it handle longer inputs?" Retrieve only the relevant parts (RAG) instead of filling the window, or use models built for longer context.

### Whiteboard checklist

Draw the pipeline of section 2, then one block as in section 4, and say the one-sentence version aloud. If you can do both in two minutes you have the interview answer.

## Check yourself

Answer from memory, then open the notes.

1. List the steps from the text "Today is Sunday" to the next word.
2. Why is positional embedding needed?
3. What are query, key and value?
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
- **Still to come, per the instructor:** activation functions, forward and backward propagation, and the detail of each component in dedicated sessions.

---

[Foundations](./README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
