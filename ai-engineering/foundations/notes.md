# Foundations

**Source:** FDE course, technical sessions 01 (AI landscape) and 07 (machine learning)

**Dates:** 2026-01-22 and 2026-05-28 | **Track:** Technical

## 1. What machine learning is

"A computer program is said to learn from experience E with respect to some task T and some performance measure P, if its performance on T, as measured by P, improves with experience E." This classic definition is from Tom Mitchell's 1997 textbook, *Machine Learning*. It breaks learning into three parts:

| Part | Meaning | Example |
| --- | --- | --- |
| Task (T) | The problem or action the program should do | Classifying emails as spam, translating languages, steering a car |
| Performance measure (P) | The metric that says how well it does the task | Accuracy percentage, mean squared error, profit |
| Experience (E) | The data or history it learns from | A dataset of historical housing prices, past customer transactions |

## 2. The layers of AI

- **Artificial Intelligence:** the umbrella term for something that does something smart
- **Machine learning:** AI that learns from data
- **Deep learning:** ML powered by neural networks with many layers. Handles messy unstructured data like images and voice
- **Generative AI:** deep learning that creates new content
- **Agentic AI:** GenAI plus tools. AI with a task and a tool

## 3. How an LLM responds

Tokenise the input prompt, find patterns using attention layers, then predict the most likely token.

**Context engineering** is the systematic practice of curating, structuring and managing everything that is fed into an AI model such as an LLM.

Components of an AI app: system prompt, LLM, memory, tools.

## 4. From deep learning to GPT

Deep learning deals with unstructured data such as images, video and text. It comes in three forms of neural network:

- **ANN:** Artificial Neural Network
- **CNN:** Convolutional Neural Network
- **RNN:** Recurrent Neural Network

**Deep Learning -> RNN -> LSTM -> GRU -> Attention -> Encoder-Decoder -> Transformer -> BERT -> GPT**

| Step | What it is | Why the next step came |
| --- | --- | --- |
| RNN | Built to handle sequences such as text | Long-term dependency problem: limited memory, kept only the last few words of a sentence |
| LSTM (Long Short-Term Memory) | Keeps only what matters: selective write, selective read, selective forget | Complex architecture |
| GRU (Gated Recurrent Unit) | Simpler architecture than LSTM | Attention models came next |
| Attention, then encoder-decoder | Look at the relevant words directly | Led to transformers, then bidirectional transformers (BERT), then GPT |

### The Transformer

- In 2017 Ashish Vaswani and team published "Attention Is All You Need". It introduced two ideas that cracked the scaling problem: the attention mechanism and the Transformer architecture (encoder plus decoder).
- Encoders are stacked on top of each other, and so are decoders. The paper used 6 encoder layers and 6 decoder layers.
- Flow: input -> encoder -> decoder -> predicted output.

## 5. LLMs and their limits

An LLM is a neural network with billions of parameters, trained to predict the next word by calculating probabilities.

- **Hallucination:** the model invents facts, citations and so on. It sounds right but is not.
- **Knowledge cutoff:** every LLM's memory freezes on the day its training stopped.

## Quick Q&A

| Question | Answer |
| --- | --- |
| What do E, T and P stand for? | Experience (data), Task (what to do), Performance measure (how well) |
| What problem with RNNs was LSTM built to fix? | Limited memory: RNNs kept only the last few words |
| Name the path from deep learning to GPT | Deep learning, RNN, LSTM, GRU, attention, encoder-decoder, Transformer, BERT, GPT |
| How do generative AI and agentic AI differ? | Generative AI creates content. Agentic AI adds tools and a task |
| What are hallucination and knowledge cutoff? | Confident invented facts, and memory frozen at the end of training |

## Notes

- Merged from the former `ai-landscape` and `machine-learning` notes. Content is unchanged apart from tidying: the machine learning note was one run-on paragraph and is now a table, and the author of the definition (Tom Mitchell) is named.
- The Quick Q&A section is new and is built from the old "Check yourself" questions.
