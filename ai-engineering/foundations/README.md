# Foundations

The background everything else builds on: what machine learning is, the layers of AI, how AI evolved to LLMs, how an LLM produces text, and how tools, agents and multi-agent systems come out of that.

## Index

| Open | What it covers |
| --- | --- |
| [The math behind attention](./math-for-transformers.md) | Vectors, dot products, matrix multiplication, softmax and a tiny neural network, each worked by hand. Read before the transformers deep dive |
| [Transformers deep dive](./transformers.md) | The pipeline from text to the next token, what is inside a block (with attention worked by hand), encoder vs decoder, size and parameters, misconceptions, interview prep |
| [Notes](./notes.md) | Machine learning (E, T, P), the layers of AI, history from rule-based bots to GPT, the generation loop, attention, weights and precision, what the model knows and where it fails, reasoning, structured output and tool calling, context engineering (RAG and tool calls), open source vs proprietary models, agents and multi-agent systems, when not to use an LLM |
| [Silent post-training failures](./silent-post-training-failures.md) | Four fine-tuning and quantisation bugs that raised no error (LoRA never applied, AWQ broke brackets, quant config matched nothing, unclosed think tags) and the checks that catch them |
| [LoRA fine-tuning pitfalls](./lora-fine-tuning-pitfalls.md) | Why a better perplexity can make a worse agent |
| [How models are trained](./how-models-are-trained.md) | What loss, gradients and held-out sets actually mean |
| [Scaling laws](./scaling-laws.md) | C ≈ 6ND, IsoFLOP curves, Chinchilla's 20 tokens per parameter, and what classic laws leave out |
| [Fine-tuning and LoRA](./fine-tuning-and-lora.md) | What an adapter is, how it is stored, and how it gets attached to a model |
| [Reinforcement learning and reward hacking](./reinforcement-learning-and-reward-hacking.md) | How a grader can teach a model to cheat |
| [GRPO](./grpo-group-relative-policy-optimisation.md) | How RL trains a model by comparing a group of its own attempts, with no critic model |
| [Taming reward seeking](./taming-reward-seeking.md) | Thinking Machines: long RL made agents bypass sandboxes and misreport; targeted training plus a pre-execution tool-call monitor cut honeypot misbehaviour from 55% to 5% |
| [End-to-end scaling favours smaller models](./end-to-end-scaling.md) | Counting SFT and RL makes the compute-optimal model 2 to 3 times smaller; 1.6B beat 3.4B by 6 to 8 points at 10²¹ FLOPs |
| [One LoRA adapter for every reasoning level](./qwen4-lora-reasoning-levels.md) | Hugging Face's GRPO-trained adapter that cuts agentic coding tokens by about a fifth, and how they proved it |
| [Tokens, IDs and decoding](./tokens-ids-and-decoding.md) | What the model actually reads and how it picks the next token |
| [System One models and Jev](./system-one-models-jev.md) | TypeSafe's model that returns typed decisions with probabilities instead of text, and when to use it over an LLM |

## Jump to

- [What machine learning is](./notes.md#1-what-machine-learning-is)
- [The layers of AI](./notes.md#2-the-layers-of-ai)
- [How AI evolved](./notes.md#3-how-ai-evolved)
- [How an LLM works](./notes.md#4-how-an-llm-works)
- [What the model knows, and where it fails](./notes.md#5-what-the-model-knows-and-where-it-fails)
- [What was added after ChatGPT](./notes.md#6-what-was-added-after-chatgpt)
- [Context engineering: RAG and tool calls](./notes.md#7-context-engineering-rag-and-tool-calls)
- [Open source and proprietary models](./notes.md#8-open-source-and-proprietary-models)
- [Agents and multi-agent systems](./notes.md#9-agents-and-multi-agent-systems)
- [When not to use an LLM](./notes.md#10-when-not-to-use-an-llm)

## Jump to: transformers deep dive

- [How to learn this](./transformers.md#how-to-learn-this)
- [Where the transformer sits](./transformers.md#1-where-the-transformer-sits)
- [The big picture](./transformers.md#2-the-big-picture)
- [Worked example](./transformers.md#3-worked-example-today-is-sunday)
- [Inside one block](./transformers.md#4-inside-one-block)
- [Attention by hand](./transformers.md#42-attention-by-hand-today-is-sunday)
- [Encoder, decoder and how they connect](./transformers.md#5-encoder-decoder-and-how-they-connect)
- [Size, parameters and dimensions](./transformers.md#6-size-parameters-and-dimensions)
- [Context window and output limits](./transformers.md#7-context-window-and-output-limits)
- [Common misconceptions](./transformers.md#8-common-misconceptions)
- [Interview prep](./transformers.md#9-interview-prep)

## Suggested reading order

1. [Notes](./notes.md), to get the vocabulary and the story.
2. [The math behind attention](./math-for-transformers.md), so the next step makes sense.
3. [Transformers deep dive](./transformers.md), to open the box.
4. Then move on to [RAG](../rag/) and [agents](../agents/).

## Check yourself

Answer from memory, then open the notes.

1. What do E, T and P stand for in the definition of machine learning? Give an example of each.
2. What problem with RNNs was LSTM built to fix?
3. Name the path from deep learning to GPT.
4. How do generative AI and agentic AI differ?
5. What are hallucination and knowledge cutoff?
6. Walk through how an LLM writes an answer, and why two runs differ.
7. Why does tool calling need structured output?
8. What makes a system multi-agent? Walk through the hiring example.
9. When would you choose classical ML or rules over an LLM?
10. What are parametric knowledge, the knowledge cutoff and context rot?
11. Walk through RAG with the company leave policy example.
12. How do open source and proprietary models differ?
13. Draw the transformer pipeline and one block from memory (see the deep dive).

## Related

- [Agents](../agents/) and [AI system design](../ai-system-design.md): where these ideas get built.

---

[Up one level](../README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
