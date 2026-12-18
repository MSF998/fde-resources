# Foundations

**Source:** FDE course: technical sessions 01 (AI landscape) and 07 (machine learning), and the two Week 1 Tech sessions (AI landscape, then context and RAG), instructor Sumit Shukla

**Dates:** 2026-01-22 and 2026-05-28 for the first two | **Track:** Technical

The vocabulary everything else builds on. It is laid out as a tree: start at the root (AI), go down one branch at a time, and each section builds on the one before. For the inside of a transformer, continue to the [transformers deep dive](./transformers.md).

## The map

```mermaid
flowchart TD
    AI[AI] --> ML[1. Machine learning: E, T, P]
    ML --> DL[2. Layers of AI: deep learning and neural networks]
    DL --> EV[3. How AI evolved: RNN to Transformer to GPT]
    EV --> LLM[4. How an LLM works]
    LLM --> KN[5. What it knows and where it fails]
    LLM --> CAP[6. Added abilities: reasoning, multimodal, structured output, tools]
    LLM --> MT[8. Model types: open source, proprietary, fine-tuning]
    KN --> CE[7. Context engineering: RAG and tool calls]
    CAP --> CE
    CAP --> AG[9. Agents and multi-agent systems]
    AG --> WN[10. When not to use an LLM]
```

How to read it: sections 1 to 4 explain how the model works, section 5 is where it falls short, sections 6 to 8 are what was built to fix that, and sections 9 and 10 are what you build with it and when not to.

## 1. What machine learning is

*Root of the tree: AI that learns from data.*

"A computer program is said to learn from experience E with respect to some task T and some performance measure P, if its performance on T, as measured by P, improves with experience E." This classic definition is from Tom Mitchell's 1997 textbook, *Machine Learning*. It breaks learning into three parts:

| Part | Meaning | Example |
| --- | --- | --- |
| Task (T) | The problem or action the program should do | Classifying emails as spam, translating languages, steering a car |
| Performance measure (P) | The metric that says how well it does the task | Accuracy percentage, mean squared error, profit |
| Experience (E) | The data or history it learns from | A dataset of historical housing prices, past customer transactions |

## 2. The layers of AI

*Branch of 1: the family of techniques, narrowing down to LLMs.*

- **Artificial Intelligence:** the umbrella term for software that does something smart
- **Machine learning:** AI that learns from data
- **Deep learning:** ML powered by neural networks with many layers. Handles messy unstructured data like images, video, text and voice
- **Generative AI:** deep learning that creates new content
- **Agentic AI:** generative AI plus tools. AI with a task and the means to act

**Why neural networks at all?** Exploratory data analysis (EDA) finds the visible patterns. Real outcomes depend on hidden interdependencies: age depends on income, income on credit cards, and so on, across huge data. No human can write that as a formula. A network learns it, because each node does a simple calculation (`y = mx + c` plus a bend) and many nodes together draw a complex boundary. The TensorFlow Playground shows this: a single straight line cannot separate a circle of dots, but a few hidden nodes can.

## 3. How AI evolved

*Branch of 2: how deep learning learned to handle language.*

| When | What | Limit |
| --- | --- | --- |
| Before about 2015 | Classical ML at companies like Amazon and Netflix: recommendation systems, where the output is a user, a number or a label | Predicts, does not converse |
| About 2015 | Rule-based chatbots | No natural language understanding, tied to one domain, slow |
| 2017 | "Attention Is All You Need": the Transformer and the attention mechanism | The breakthrough that made training on internet-scale data possible |
| November 2022 | ChatGPT (GPT-3.5). GPT = Generative Pre-trained Transformer | Fun, but no clear use case: it hallucinated, could not reach tools, could not reason |
| 2023 to 2025 | Reasoning, multimodality, structured output, tool access, then agents | See section 6 |

### From deep learning to GPT

Deep learning comes in three forms of neural network: **ANN** (Artificial), **CNN** (Convolutional) and **RNN** (Recurrent). The RNN was built for sequences such as text, and it leads to GPT:

**Deep Learning -> RNN -> LSTM -> GRU -> Attention -> Encoder-Decoder -> Transformer -> BERT -> GPT**

| Step | What it is | Why the next step came |
| --- | --- | --- |
| RNN | Built to handle sequences such as text | Long-term dependency problem: limited memory, kept only the last few words of a sentence |
| LSTM (Long Short-Term Memory) | Keeps only what matters: selective write, selective read, selective forget | Complex architecture |
| GRU (Gated Recurrent Unit) | Simpler architecture than LSTM | Attention models came next |
| Attention, then encoder-decoder | Look at the relevant words directly | Led to transformers, then BERT (encoder-only), then GPT (decoder-only) |

### The Transformer

- In 2017 Ashish Vaswani and team published "Attention Is All You Need". It introduced two ideas that cracked the scaling problem: the attention mechanism and the Transformer architecture.
- The original design has a stack of **encoders** and a stack of **decoders** (6 of each in the paper). Flow: input -> encoder -> decoder -> predicted output.
- Most chat LLMs today are **decoder-only**: the prompt is simply the start of the sequence and the decoder continues it.
- It is called an **LLM** (large language model) because it is trained on a large amount of language data.
- For the full pipeline, what is inside a block, and interview prep, see the [transformers deep dive](./transformers.md).

**Interview line:** "RNNs forgot long-range context and could not train in parallel. Attention and the Transformer fixed both, which let us train on internet-scale data, and GPT is that architecture scaled up."

## 4. How an LLM works

*Branch of 3: the transformer, in use.*

Tokenise the input prompt, find patterns using attention layers, then predict the most likely next token. Components of an AI app: system prompt, LLM, memory, tools.

### The generation loop

1. The model reads the prompt and builds a **context**: it works out what is being asked and what the goal is, the way you would when someone asks you to make tea.
2. The context goes through the model and the first token comes out. "Write a story" tends to start with "Once" because most stories in the training data do.
3. The context plus the tokens so far go through the model again for the next token, and so on.
4. It stops when the model produces a special **end of sequence** token.

A **token** is a piece of text, often a whole word or part of one. Tokens and words are roughly but not exactly the same, and the split is done by a tokenisation algorithm, not by spaces or commas.

- **Early models only predicted the next word.** With no reasoning step, "how many times can you subtract 10 from 100?" got a fast wrong "10 times". The right answer is once, because after that you are subtracting from 90.
- **Generation is one way.** If a token is wrong, the model does not go back. The next token is built on top of it.
- **It is probabilistic and non-deterministic.** At each step the model produces a probability for every possible next token, and one is picked from them. Two people with the same prompt get different answers. Settings such as temperature change how the pick is made, but you cannot make a model fully predictable.
- **It is not rule-based.** A rule-based system answers "hello" the same way every time. An LLM may say "hello, how are you", "hi" or "hey".
- **The API is stateless.** ChatGPT.com keeps the conversation history and sends it with every new question, which is why replies improve over a chat. Over an API, every call starts blank unless you send the history yourself.
- **Everything is a number.** The model works on numbers, not letters. Images, audio and video have their own numbers, which is why one family of models can generate all of them.
- **Embeddings:** each token becomes a **vector**, a list of numbers (768 for GPT-2 small, thousands for larger models), each capturing some learned aspect of meaning.

### Attention in plain words

- Take the sentence "I love Apple products". The model works out how much each word depends on every other word: I to love, I to Apple, love to products, and so on. Each calculation gives an attention score.
- **Multi-head attention** runs the same process several times in parallel, each time looking for a different kind of relationship. In one head "Apple" and "products" score high (the company). In another "Apple" and "love" score higher (the fruit). This is how one word gets understood in several contexts.
- The results are then passed through a neural network to produce the context. More layers give a better understanding, because the sentence is seen from more angles.
- **Weights versus scores:** the weights are fixed once training ends. The attention scores are computed fresh for every input.

### Weights, precision and architecture

- Training on internet data produces the model's **weights**, also called **parameters**: the learned numbers inside the model. Weights are fixed once training ends.
- The **number** of weights is fixed by the architecture before training starts. More data makes each weight more accurate, not the model larger.
- The **precision** of the weights (how many decimals) changes the size in GB. With the same number of weights, 2.1 takes less space than 2.1234567.
- **Quantization** keeps fewer digits (for example 32 bits down to a few). The model gets smaller and faster, and accuracy drops a little. It is how large models are shrunk for small devices.
- The **transformer block** is the building block. How the blocks are arranged and sized is the **architecture**, and it differs by provider. Smaller models, often quantized, can run on phones and edge devices. Gemma is built for this.
- Some very large models use only part of their weights for each token (a design called mixture of experts). It is not covered in the sessions yet.

**Interview line:** "The model reads tokens, turns them into vectors, lets them attend to each other, and outputs a probability for the next token. It picks one, adds it, and repeats. The weights are fixed after training."

## 5. What the model knows, and where it fails

*Branch of 4: the limits that follow from how it works.*

An LLM is a neural network with billions of parameters, trained to predict the next token by calculating probabilities.

### Parametric knowledge and the knowledge cutoff

- What the model learned in training, stored in its weights, is its **parametric knowledge**.
- Training stops on a date, the **knowledge cutoff**. Every LLM's memory freezes on that day. For anything newer, a model with a web search tool can see that its parametric knowledge cannot answer, call the tool (section 6), and use the result to write the reply. Ask about a phone that does not exist and it ends in "I could not find it, here is the nearest match, can you tell me more?".

### The context window and context rot

- The **context window** is how many tokens the model can attend to at once. It holds the prompt, the history and the answer, and every new question and answer is appended. When it is full, the model says to start a new conversation.
- **Context rot:** give the model a huge document and quality can drop, because attention is spread over many tokens. Long inputs also cost more and take longer.
- You cannot paste a 7,000 page company policy into the model, and the model does not know your private data anyway.

### Failure modes

- **Hallucination:** the model invents facts, citations and so on. It sounds right but is not, and fluent writing makes people believe it. Evals exist to catch this.
- **Non-determinism breaks workflows through the output.** If a flow says "when the model returns yes, run the next step", the model may return "okay" next time. The fix is engineering: pick the right context, break the task down, and add structure and checks. LLMs cannot be trusted 100%, and this is the engineer's job.
- **A wrong reading of the request leads to wrong reasoning.** If the model builds the wrong context at the start, everything after it builds on that mistake.
- **The model sees tokens, not letters.** That is why counting the letters in "strawberry" can go wrong.
- **Reasoning steps are generated too**, so a model can still be wrong even when it reasons.

**Interview line:** "An LLM is a probabilistic text predictor with a knowledge cutoff and a limited context window, so I ground it with retrieval or tools, constrain its output, and evaluate it."

## 6. What was added after ChatGPT

*Branch of 4: the abilities built on top, to fix the limits in 5.*

| Capability | What it means | Notes |
| --- | --- | --- |
| **Reasoning** | The model thinks before answering: it questions itself, plans and checks before replying | Multi-step reasoning uses a lot of tokens, so "pro" modes cost more than fast modes. Choose per use case |
| **Multimodality** | Input and output beyond text: images, audio, video, screenshots | "Modality" means dimension |
| **Structured output** | The model is trained to follow a strict format, such as JSON with fixed keys | The base for tool calling. Defined with schemas such as Pydantic and checked against them |
| **Tool access** | The model can call external services, such as web search, Zomato, Razorpay or Airbnb | Gives the "brain" hands |

### Reasoning: when to use it

Reasoning is not always the better choice. Polishing the English of an email needs speed, not deep thought. Strict answers, decisions and planning need reasoning. In a multi-agent system the choice of model per step is also how you save cost.

### Tool calling in four steps

Example: "I am hungry, book me a meal on Zomato."

1. **Context:** the model breaks the request into goals (food, Zomato).
2. **Plan (reasoning):** check memory for preferences, find none, so ask the user, check the saved address, find restaurants nearby, show the menu, confirm, book.
3. **Execute:** only the steps it has tools for. Without a Zomato connection it cannot go further.
4. **Connect the tool:** give the model a Zomato connection and it can carry out the plan.

**Why structured output matters:** a service such as Zomato accepts requests in one strict structure. That structure is a contract, like a language the service speaks. If the model does not follow it, the API call fails. So the model produces something like `{"query": "best restaurants Noida sector 18"}`, the tool runs, the result comes back as extra context, and the model writes the final answer. You can see this in the browser's network tab on ChatGPT: a tool name and a JSON query.

- Every major provider supports tool calling (also called function calling), each with its own format. **MCP** (Model Context Protocol) is an open standard for connecting tools, covered in a later topic.
- Web search runs on a search engine and needs no login. Services such as Zomato or Razorpay need the user to authorise first (for example with an OTP).

**Interview line:** "Tool calling works because the model can produce output in a strict schema. The tool runs, and its result goes back into the context."

## 7. Context engineering: RAG and tool calls

*Joins 5 and 6: how to feed the model what it does not know.*

**Context engineering** is the systematic practice of curating, structuring and managing everything that is fed into the model, so the context window is used well and the answers stay good. There are two ways to add knowledge:

| Way | How it works |
| --- | --- |
| **RAG** | Retrieve the relevant part of your documents and put only that into the prompt |
| **Tool calls** | The model asks a tool, such as web search, with a JSON query. The result becomes extra context (see [section 6](#6-what-was-added-after-chatgpt)) |

**RAG (Retrieval-Augmented Generation) in short**

1. Split the document into **chunks** (for example one page each).
2. An **embedding model** turns each chunk into a vector that carries its meaning.
3. Store the vectors in a **vector database**.
4. At question time the **retriever** turns the question into a vector too, runs a **similarity search**, and finds the closest chunk (say page 5000).
5. The question plus that chunk go to the LLM, which writes the answer.

"Retrieval" because you fetch the chunk, "augmented" because the LLM now has your content added, "generation" because it writes the reply. For chunking strategies, types of RAG, embeddings and retrieval in depth, see the [RAG notes](../rag/notes.md).

**Interview line:** "Instead of stuffing the whole document into the prompt, I retrieve the few relevant chunks and add only those."

## 8. Open source and proprietary models

*Branch of 4: where the model comes from and how you adapt it.*

| | Open source (open weights) | Proprietary |
| --- | --- | --- |
| Examples | Gemma (Google), Llama (Meta), Qwen | Gemini (Google), GPT (OpenAI), Claude (Anthropic) |
| Access | Download from Hugging Face and run it yourself | Used through the provider's servers or a paid plan |
| Capability | Usually behind the best proprietary models, though the gap varies | The strongest models available |
| Good for | Daily tasks on a local machine, privacy, and as a base to fine-tune | Hard problems, agentic work, no hosting effort |

Proprietary frontier models are typically larger, come with tool use and hosted services built in, and are tuned further on proprietary data and human feedback. With an open model you code the tool calling yourself.

Hugging Face works like a social site for models: you can see what was just released, what is trending, and how many parameters each model has.

**Fine-tuning** adapts a general model to your domain by training it further on your own data, for example for a medical or pharmaceutical company. It changes the model's behaviour or style, while RAG adds knowledge at question time. It was introduced in the sessions but not yet explained in depth.

## 9. Agents and multi-agent systems

*Branch of 6: tools plus a goal.*

- **Agent:** an LLM connected to tools, specialised to solve one kind of problem. LLM plus tools.
- **Multi-agent system:** a **master LLM** coordinating several agents. Each worker agent has its own instructions and tools, and often its own model. Each service has its own contract, so each worker handles its own.
- Two traits make it a multi-agent system: it is **goal-oriented** (you give it a high-level goal) and **autonomous** (it plans, and changes the plan on the fly).

**Example: hiring.** Goal: "hire two SDEs with 5 years of experience". The master LLM asks a Naukri agent and a LinkedIn agent for 10 profiles each. Each worker decides how to search its own API. The master then asks a Gmail agent to email the candidates for resumes. If Naukri is down, try LinkedIn. If LinkedIn is down, wait two days and retry. If a candidate does not reply, send a reminder. The master LLM handles this fault tolerance.

Typical uses are iterative, repetitive tasks. See the [agents notes](../agents/) for how to build them.

**Interview line:** "An agent is an LLM with tools and a loop. A multi-agent system has a coordinating model that splits a goal across specialised agents."

## 10. When not to use an LLM

*Where the tree ends: the check before you build.*

AI is an addition, not a replacement. The question for a forward deployed engineer is whether a problem needs an LLM at all.

- If the task is **labelling or classification** with a deterministic need, classical ML (for example a random forest) is more controlled.
- If a process is rule based, **RPA** may be enough.
- LLMs fit where **language or judgment** is needed, such as reading a customer's sentiment to decide whether to reply or just thank them, and where a wrong answer is tolerable or can be checked.

How to decide is what the rest of the course teaches. See [how to approach AI system design](../ai-system-design.md), where "does it need a model at all?" is one of the first questions.

## Quick Q&A

| Question | Answer |
| --- | --- |
| What do E, T and P stand for? | Experience (data), Task (what to do), Performance measure (how well) |
| What problem with RNNs was LSTM built to fix? | Limited memory: RNNs kept only the last few words |
| Name the path from deep learning to GPT | Deep learning, RNN, LSTM, GRU, attention, encoder-decoder, Transformer, BERT, GPT |
| How do generative AI and agentic AI differ? | Generative AI creates content. Agentic AI adds tools and a task |
| What are hallucination and knowledge cutoff? | Confident invented facts, and memory frozen at the end of training |
| How does an LLM write an answer? | It builds a context, then predicts one token at a time, feeding each token back in, until an end-of-sequence token |
| Why do two people get different answers to the same prompt? | The next token is picked from a probability distribution, so generation is non-deterministic |
| Why does a chat improve over turns but an API call does not? | The chat app resends the history. API calls are stateless |
| What is multi-head attention? | The same attention process run in parallel for different kinds of relationship, so a word is understood in several contexts |
| What is reasoning, and what does it cost? | The model thinks and questions itself before answering. More thinking uses more tokens, so it costs more |
| Why does tool calling need structured output? | A service accepts only a strict request format. The model must produce exactly that, or the call fails |
| What is an agent, and what is a multi-agent system? | An agent is an LLM plus tools. A multi-agent system is a master LLM directing several agents toward a goal, autonomously |
| What is parametric knowledge, and what is the knowledge cutoff? | What the model learned in training (its weights), and the date training stopped. For newer facts it calls a tool |
| Why not paste a 7,000 page document into the prompt? | It may not fit the window, quality can drop on very long inputs (context rot), and it costs more. Retrieve the relevant part instead |
| What is context engineering? | Managing what goes into the context window. The two ways are RAG and tool calls |
| How does RAG work? | Chunk, embed, store in a vector database, embed the question, similarity search, send the best chunk plus the question to the LLM |
| How do open source and proprietary models differ? | Open ones you download and host, and they usually trail the best. Proprietary ones are used through the provider and are typically larger with tool use built in |
| What is fine-tuning, and how does it differ from RAG? | Fine-tuning trains the model further on your data to change its behaviour. RAG adds knowledge at question time without changing the model |
| When should you not use an LLM? | When the task is deterministic (labelling, rules, RPA) and classical ML or rules do it more controllably |

## Notes

- Merged from the former `ai-landscape` and `machine-learning` notes plus the two Week 1 Tech sessions, then tidied into a tree: each section says which branch it grows from, ends with a one-line interview answer where it helps, and the map at the top shows the order.
- The Week 1 transcripts are raw Zoom captures with gaps. I kept the teaching, and left out the welcome, logistics, quizzes, self-introductions and questions deferred to later sessions.
- **Corrected from the sessions, so the notes agree with the transformers deep dive and with standard references:**
  - Randomness comes from picking the next token from the model's probabilities, not from attention scores changing between runs.
  - The context window does not use up the model's "own memory". Long inputs spread attention thinner, cost more and can lower quality.
  - Reasoning and tool access do not have clean single start years, so I removed the years from the table.
  - Tool calling is offered by every major provider, and MCP is an open standard, so the "Claude uses MCP, others do not" framing was dropped.
  - Loose or unsupported comparisons of open and proprietary models were reduced to general statements, and the "models that always give the same answer are overfitted" claim was dropped.
  - ChatGPT's launch is given as "November 2022", since the session gave two different dates.
  - Gemma running on phones is attributed to its small size and quantization, not to a special architecture.
- Added by me: the map, the interview lines, the fine-tuning explanation, the strawberry token explanation, the mixture of experts line, and the Quick Q&A rows from "How does an LLM write an answer?" down.
- **Not covered yet:** tokenisation and embeddings in depth, MCP, how images and video are generated from numbers, and how fine-tuning works in practice.

---

[Foundations](./README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
