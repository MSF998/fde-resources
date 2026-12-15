# Foundations

**Source:** FDE course: technical sessions 01 (AI landscape) and 07 (machine learning), and the two Week 1 Tech sessions (AI landscape, then the follow-up on context and RAG), instructor Sumit Shukla

**Dates:** 2026-01-22 and 2026-05-28 for the first two | **Track:** Technical

The vocabulary everything else builds on: what machine learning is, how we got from rule-based chatbots to LLMs, how an LLM produces text, what it knows and where it fails, what was added after ChatGPT (reasoning, multimodality, structured output, tools), how context is fed to it (RAG and tool calls), and how agents come out of that. Each topic gets its own deeper session later.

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

**Why neural networks at all?** Exploratory data analysis (EDA) finds the visible patterns. Real outcomes depend on hidden interdependencies: age depends on income, income on credit cards, and so on, across huge data. No human can write that as a formula. A network learns it, because each node does a simple calculation (`y = mx + c` plus a bend) and many nodes together draw a complex boundary. The TensorFlow Playground shows this: a single straight line cannot separate a circle of dots, but a few hidden nodes can.

## 3. How AI evolved

| When | What | Limit |
| --- | --- | --- |
| Before about 2015 | Classical ML at companies like Amazon and Netflix: recommendation systems, where the output is a user, a number or a label | Predicts, does not converse |
| About 2015 | Rule-based chatbots | No natural language understanding, tied to one domain, slow |
| 2017 | "Attention Is All You Need": the Transformer and the attention mechanism | The breakthrough that made training on internet-scale data possible |
| November 2022 | ChatGPT (GPT-3.5). GPT = Generative Pre-trained Transformer | Fun, but no clear use case: it hallucinated, could not reach tools, could not think |
| 2023 to 2025 | Reasoning, multimodality, structured output, tool access, then agents | See section 6 |

### From deep learning to GPT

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

## 4. How an LLM works

Tokenise the input prompt, find patterns using attention layers, then predict the most likely token. Components of an AI app: system prompt, LLM, memory, tools.

### The generation loop

1. The model reads the prompt and builds a **context**: it summarises the request into a goal, the way you would when someone asks you to make tea.
2. The context goes through the model and the first word comes out. "Write a story" starts with "Once" because most stories in the training data do.
3. The context plus the words so far go through the model again for the next word, and so on.
4. It stops when the model produces a special **end of sentence** word.

(The lesson says "word" on purpose. The real unit is a token, which comes in a later session.)

- **Early models only predicted the next word.** No reasoning, so "how many times can you subtract 10 from 100?" got a fast wrong "10 times". The right answer is once, because after that you are subtracting from 90.
- **Generation is one way.** If a word is wrong, the model does not go back. The next word is built on top of it.
- **It is probabilistic and non-deterministic.** At each step the model computes the probability of the next word given the previous ones and the context. Two people with the same prompt get different answers. Even the best models carry "can make mistakes" for this reason. Settings such as temperature help, but you cannot fully control it.
- **It is not rule-based.** A rule-based system answers "hello" the same way every time. An LLM may say "hello, how are you", "hi" or "hey".
- **The API is stateless.** ChatGPT.com keeps the conversation history and sends it with every new question, which is why replies improve over a chat. Over an API, every call starts blank unless you send the history yourself.
- **Everything is a number.** The model produces numbers, not letters. "Hello" might be 1021. Images, audio and video have their own numbers, which is why one family of models can generate all of them.
- **Embeddings:** each token becomes a vector with many numbers, each standing for a concept (fruit, technology, sweetness, richness). The lesson quoted 1024 numbers per vector for an OpenAI model. How embeddings are made is a later topic.

### The Transformer and attention

- In 2017 Ashish Vaswani and team published "Attention Is All You Need". It introduced two ideas that cracked the scaling problem: the attention mechanism and the Transformer architecture (encoder plus decoder).
- Encoders are stacked on top of each other, and so are decoders. The paper used 6 encoder layers and 6 decoder layers.
- Flow: input -> encoder -> decoder -> predicted output.
- Most chat LLMs today are **decoder-only**: the prompt is simply the start of the sequence and the decoder continues it. For the full pipeline, what is inside a block, and interview prep, see the [transformers deep dive](./transformers.md).
- It is called an **LLM** because it is trained on a large amount of language data.

#### Attention in plain words

- Take the sentence "I love Apple products". The model works out how much each word depends on every other word: I to love, I to Apple, love to products, and so on. Each calculation gives an attention score.
- **Multi-head attention** runs the same process several times in parallel, each time through a different concept. Through a technology concept, "Apple" and "products" score high. Through a fruit concept, "Apple" and "love" score higher. This is how one word gets understood in several contexts.
- The scores are then fed through a neural network (add and normalise, feed forward) to produce one context. More layers give a better understanding, because the sentence is seen from more angles.
- **Weights versus scores:** the weights are fixed once training ends. The attention scores are computed fresh for every input.
- The instructor's reading is that small differences in these scores between runs change the context, which changes the output. See the Notes below for a caveat: in practice the main source of variation is that the next word is sampled from a probability distribution.

### Weights, precision and architecture

- Training on internet data produces the model's **weights**, also called **parameters**. Weights are fixed once training ends.
- The **number** of weights is fixed by the architecture before training starts. More data makes each weight more accurate, not the model larger.
- The **precision** of the weights (how many decimals) changes the size in GB. With the same number of weights, 2.1 takes less space than 2.1234567.
- **Quantization** keeps fewer digits (for example 32 bits down to a few). The model gets smaller and faster, and accuracy drops a little. It is how large models are shrunk for small devices.
- The **transformer** is the smallest building block. How transformers are connected is the **architecture**, which differs by provider. Gemma runs on phones and edge devices because of its architecture.
- The instructor's analogy: some parameters are idle and only wake up when needed, like opening the "unscrewing" folder in your head, so the model does not burn all its memory at once. He said he would explain when this happens in a later session.
- Each input produces numbers that decide the next token, and that token plus the numbers decide the one after.
- Words and tokens are roughly but not exactly the same. A word can be split anywhere, by a tokenisation algorithm, not by spaces or commas.

## 5. What the model knows, and where it fails

An LLM is a neural network with billions of parameters, trained to predict the next word by calculating probabilities.

### Parametric knowledge and the knowledge cutoff

- What the model learned in training, stored in its weights, is its **parametric knowledge**.
- Training stops on a date, the **knowledge cutoff**. Every LLM's memory freezes on that day. For anything newer, a model with a web search tool sees that its parametric knowledge cannot answer, calls the tool (section 6), and uses the result to write the reply. Ask "who won the 2026 T20 World Cup?" and that is what happens. Ask about a phone that does not exist and it ends in "I could not find it, here is the nearest match, can you tell me more?".

### The context window and context rot

- The **context window** is how many tokens the model can attend to at once. Each question and answer is appended to it. When it is full the model says to start a new conversation.
- **Context rot:** if you give the model a huge document, little room is left for its own knowledge. Two problems follow. Long chats run out of space sooner, and a window that is 90% document leaves no memory for the model to load what it knows, so it keeps answering from the document even for questions the document does not cover, and hallucinates.
- You cannot paste a 7,000 page company policy into the model. The model also does not know your private data.

### Failure modes

- **Hallucination:** the model invents facts, citations and so on. It sounds right but is not, and fluent writing makes people believe it. Evals exist to catch this.
- **Non-determinism breaks workflows through the output.** If a flow says "when the model returns yes, run the next step", the model may return "okay" next time. The fix is engineering: pick the right context, break the task down, and add structure and checks. LLMs cannot be trusted 100%, and this is the engineer's job.
- **A wrong goal means wrong reasoning.** If the model builds the wrong context at the start, everything after it is wrong, however careful. This is the instructor's explanation of failures like counting letters in "strawberry" or the "should I walk to the car wash" puzzle. Part of the answer is tokenisation, which comes next session.
- **Models can still be wrong even when they reason**, because each reasoning step is also generated.

## 6. What was added after ChatGPT

| Capability | What it means | Notes |
| --- | --- | --- |
| **Reasoning** (2023) | The model listens, thinks, then answers: it questions itself, plans and checks before replying | Multi-level reasoning asks itself several times and takes a lot of tokens, so "pro" modes cost more than fast modes. Choose per use case |
| **Multimodality** | Input and output beyond text: images, audio, video, screenshots | "Modality" means dimension |
| **Structured output** | The model is trained to follow a strict schema, such as JSON with fixed keys | The base for tool calling. Enforced with schemas such as Pydantic that limit the model to allowed keys and values |
| **Tool access** (2024) | The model can call external services, such as web search, Zomato, Razorpay or Airbnb | Gives the "brain" hands |

### Reasoning: when to use it

Reasoning is not always the better choice. Polishing the English of an email needs speed, not deep thought. Strict answers, decisions and planning need reasoning. In a multi-agent system the choice of model per step is also how you save cost.

### Tool calling in four steps

Example: "I am hungry, book me a meal on Zomato."

1. **Context:** the model breaks the request into goals (food, Zomato).
2. **Plan (reasoning):** check memory for preferences, find none, so ask the user, check the saved address, find restaurants nearby, show the menu, confirm, book.
3. **Execute:** only the steps it has tools for. Without a Zomato connection it cannot go further.
4. **Connect the tool:** give the model a Zomato connection and it can carry out the plan.

**Why structured output matters:** a service such as Zomato accepts requests in one strict structure. That structure is a contract, like a language the service speaks. If the model does not follow it, the API call fails. So the model produces something like `{"query": "best restaurants Noida sector 18"}`, the tool runs, the result comes back as extra context, and the model writes the final answer. You can see this in the browser's network tab on ChatGPT: a tool name and a JSON query.

- Different providers connect tools in different ways. Claude uses MCP (Model Context Protocol), and each provider has had its own mechanism. MCP is a later topic.
- Web search runs on a search engine and needs no login. Services such as Zomato or Razorpay need the user to authorise first (for example with an OTP).

## 7. Context engineering: RAG and tool calls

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

## 8. Open source and proprietary models

| | Open source | Proprietary |
| --- | --- | --- |
| Examples | Gemma (Google), Llama (Meta), Qwen | Gemini (Google), GPT (OpenAI), Claude (Anthropic) |
| Access | Download from Hugging Face and run it yourself | Used through the provider's servers or paid plan |
| Capability | Less capable, in the instructor's words | Stronger at solving problems |
| Good for | Daily tasks on a local machine, such as rewriting English, and as a base to fine-tune | Hard problems, agentic work |

Why Gemini differs from Gemma, per the instructor, even though both come from the same company:

- **More parameters** (a bigger knowledge base) in Gemini.
- **Tool calling built in**, so it is agentic out of the box. With Gemma you code the tool calling yourself.
- **Extra domain-specific data** that belongs to Google, where the open model uses public data only.
- **Human fine-tuning:** people talked to Gemini and tuned it on user responses. Gemma did not go through this.

Hugging Face works like a social site for models: you can see what was just released, what is trending, and how many parameters each model has.

**Fine-tuning** was introduced as the way to adapt a general model to your domain, for example for a medical or pharmaceutical company. The transcript cuts off before the explanation, and the question of whether fine-tuning changes the weights was deferred, so this is left for a later session.

## 9. Agents and multi-agent systems

- **Agent:** an LLM connected to a tool, specialised to solve one problem. LLM plus tools.
- **Multi-agent system:** a **master LLM** coordinating several agents. Each agent has its own LLM (its own brain) and its own tools, and its own schema for its own service. You cannot reuse one handshake across services, so each worker agent handles its own.
- Two traits make it a multi-agent system: it is **goal-oriented** (you give it a high-level goal) and **autonomous** (it plans, and changes the plan on the fly).

**Example: hiring.** Goal: "hire two SDEs with 5 years of experience". The master LLM asks a Naukri agent and a LinkedIn agent for 10 profiles each. Each worker decides how to search its own API. The master then asks a Gmail agent to email the candidates for resumes. If Naukri is down, try LinkedIn. If LinkedIn is down, wait two days and retry. If a candidate does not reply, send a reminder. All of this fault tolerance is the master LLM's job.

This is where the industry value is: autonomous agents that take over iterative, repetitive tasks. See the [agents notes](../agents/) for how to build them.

## 10. When not to use an LLM

AI is an addition, not a replacement. The question for a forward deployed engineer is whether a problem needs an LLM at all.

- If the task is **labelling or classification** with a deterministic need, classical ML is more controlled (the instructor used a random forest for a client this way).
- If a process is rule based, **RPA** may be enough.
- LLMs fit where **judgment** is needed, such as reading a customer's sentiment to decide whether to reply or just thank them.
- A model that always generated the same thing would be overfitted and not useful for open-ended work. The point of an LLM is variety within a guided system.

How to decide is what the rest of the course teaches. See [how to approach AI system design](../ai-system-design.md), where "does it need a model at all?" is one of the first questions.

## Quick Q&A

| Question | Answer |
| --- | --- |
| What do E, T and P stand for? | Experience (data), Task (what to do), Performance measure (how well) |
| What problem with RNNs was LSTM built to fix? | Limited memory: RNNs kept only the last few words |
| Name the path from deep learning to GPT | Deep learning, RNN, LSTM, GRU, attention, encoder-decoder, Transformer, BERT, GPT |
| How do generative AI and agentic AI differ? | Generative AI creates content. Agentic AI adds tools and a task |
| What are hallucination and knowledge cutoff? | Confident invented facts, and memory frozen at the end of training |
| How does an LLM write an answer? | It builds a context, then predicts one word at a time, feeding each word back in, until an end-of-sentence word |
| Why do two people get different answers to the same prompt? | Each next word is sampled from probabilities, so generation is non-deterministic |
| Why does a chat improve over turns but an API call does not? | The chat app resends the history. API calls are stateless |
| What is multi-head attention? | The same attention process run in parallel through different concepts, so a word is understood in several contexts |
| What is reasoning, and what does it cost? | The model thinks and questions itself before answering. More thinking uses more tokens, so it costs more |
| Why does tool calling need structured output? | A service accepts only a strict request format. The model must produce exactly that, or the call fails |
| What is an agent, and what is a multi-agent system? | An agent is an LLM plus tools. A multi-agent system is a master LLM directing several agents toward a goal, autonomously |
| What is parametric knowledge, and what is the knowledge cutoff? | What the model learned in training (its weights), and the date training stopped. For newer facts it calls a tool |
| Why not paste a 7,000 page document into the prompt? | It may not fit the context window, and a window full of document leaves no room for the model's own knowledge (context rot) |
| What is context engineering? | Managing what goes into the context window. The two ways are RAG and tool calls |
| How does RAG work? | Chunk, embed, store in a vector database, embed the question, similarity search, send the best chunk plus the question to the LLM |
| How do open source and proprietary models differ? | Open ones you download and host and are less capable. Proprietary ones are bigger, come with tool calling and extra tuning, and are used through the provider |
| When should you not use an LLM? | When the task is deterministic (labelling, rules, RPA) and classical ML or rules do it more controllably |

## Notes

- Merged from the former `ai-landscape` and `machine-learning` notes, plus the Week 1 Tech session. Earlier content is unchanged apart from tidying: the machine learning note was one run-on paragraph and is now a table, and the author of the definition (Tom Mitchell) is named.
- **Source:** the Week 1 transcript is a raw 2.5 hour Zoom capture. I kept the teaching and the substantive questions, and left out the host's welcome, class logistics, the instructor's self-introduction, the Discord and LMS chatter, and questions that were deferred to later sessions.
- **Not covered yet, by the instructor's own plan:** tokenisation, embeddings in depth, MCP, the Google quantization paper, and how images and video are produced from numbers.
- **Corrections and caveats from me:**
  - The instructor said ChatGPT launched on "20th or 22nd of November 2022". I wrote "November 2022". Check the exact date before quoting it.
  - The explanation that attention scores themselves vary between runs is the instructor's view. The standard explanation is that the model computes a probability for every possible next token and then samples from it (temperature and similar settings control how). Given identical input, the attention calculation itself is deterministic. I kept both points, and the section 4 line says the sampling matters most. Treat the sampling account as the one to use in an interview.
  - The embedding size of 1024 was quoted for OpenAI. Sizes vary by model, so I described it as "many numbers" with 1024 as the quoted example.
  - The side question on Google's quantization paper was only partly explained and the audio was garbled, so I kept only the general idea of quantization.
  - "Claude uses MCP, OpenAI uses its own mechanism" is how the instructor described it. MCP is now supported across providers, so read it as the situation at the time.
- The Quick Q&A rows from "How does an LLM write an answer?" down are new, built from the two Week 1 sessions.
- **Second session** (the file was named "Dev Env Setup" but holds a follow-up on context, RAG and model types, with no setup content). The transcript is an excerpt with gaps (for example 01:44 to 02:27), and it opens with a recap quiz that I left out along with course logistics.
- Sections 4 (weights and precision), 5 (parametric knowledge, context window), 7 and 8 came from it. The RAG outline in section 7 is short on purpose, with the detail left in the [RAG notes](../rag/notes.md).
- **Reordered** so each idea comes after the ones it needs: how the model works, then what it knows and where it fails, then tools and structured output, and only then context engineering (which uses tool calls). Quantization moved next to weights and precision, and the Transformer moved next to attention.
- Two claims are the instructor's and I did not verify them: that Gemma and Gemini share the same training data, and that open source models are less capable. Treat both as general, not exact.
- The idle and active parameters analogy was deferred by the instructor. I recorded only the analogy.
