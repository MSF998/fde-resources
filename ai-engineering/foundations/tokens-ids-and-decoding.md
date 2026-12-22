# Tokens, IDs and decoding: what the model actually reads and how it picks the next token

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Not checked against a source:** the GPT-2 vocabulary size (50,257) come from general knowledge, not from the sources below. Confirm before quoting them.

**Needed for:** [PR #57](../inference/prompt-cache-dates-in-chat-templates.md) (Dates in chat templates), [PR #58](./silent-post-training-failures.md) (Silent post-training failures)
**Read first:** [How an LLM works](./notes.md#4-how-an-llm-works)

*Question this note answers: what is a token ID and a special token, and why does temperature 0 make a base vs fine-tuned comparison repeatable?*

## From text to integers

- **Tokeniser:** the program that cuts text into pieces and maps each piece to a number. Most LLMs use a variant of **byte-pair encoding (BPE)**: start from single bytes, then repeatedly merge the most frequent neighbouring pair into a new token until a target size is reached.
- **Vocabulary:** the fixed list of all tokens the model knows. GPT-2 has 50,257; Qwen3 models have about 151K. The tokeniser and the model are a matched pair: the model's first layer (the embedding table) has exactly one row per vocabulary entry.
- **Token ID:** a token's position in the vocabulary, an integer. The model never sees text, only a list of IDs. A slightly different string (an extra space, a different newline) can give a different ID list.

## Special tokens

Some vocabulary entries are not ordinary text. They are reserved markers that training gave a fixed meaning. Each one is a **single ID**.

| Kind | Example (Qwen3) | ID | Meaning |
| --- | --- | --- | --- |
| End of text | `<\|endoftext\|>` | 151643 | Document or generation boundary |
| Role start | `<\|im_start\|>` | 151644 | A new message begins; the role name follows |
| Role end | `<\|im_end\|>` | 151645 | This message is over (also the natural stop for an assistant turn) |
| Tool call | `<tool_call>` ... `</tool_call>` | 151657 / 151658 | Wraps a JSON tool call |
| Reasoning | `<think>` ... `</think>` | 151667 / 151668 | Wraps the hidden reasoning before the answer |

Other families use **BOS** (beginning of sequence) and **EOS** (end of sequence) tokens, for example Llama's `<|begin_of_text|>`. Two traps follow from "one ID each":

1. If the same characters `<think>` are tokenised as plain text, they become several ordinary IDs, and the model does not treat them as a reasoning marker. The string looks identical; the ID list does not.
2. If a BOS token is added twice (once by the template, once by the tokeniser), the text barely changes but the IDs do. Hugging Face warns about exactly this, and vLLM's INT4 guide notes that quantised models can be sensitive to the BOS token.

This is why prompt parity in [PR #58](./silent-post-training-failures.md) checks token IDs as well as bytes (see [note 24](../inference/chat-templates-and-prompt-parity.md)).

## Decoding: how the next token is picked

At each step the model outputs a **logit** (a raw score) for every token in the vocabulary. **Softmax** turns logits into probabilities that add up to 1. **Decoding** is the rule for picking one token from them.

- **Greedy decoding:** always take the highest-probability token.
- **Sampling:** draw a token at random in proportion to its probability.
- **Temperature T:** divide every logit by T before softmax. T below 1 sharpens the distribution, T above 1 flattens it. **Temperature 0** is treated as greedy (engines special-case it, since dividing by zero is undefined).
- **Top-k / top-p:** sample only from the k most likely tokens, or from the smallest set whose probabilities add up to p.

## Worked example

The model has just written `return sum(nums` and three candidates score: `)` logit 3.0, `]` logit 2.0, `:` logit 1.0 (other tokens ignored for simplicity).

| Temperature | Scaled logits | Probabilities `)` / `]` / `:` |
| --- | --- | --- |
| 1.0 | 3, 2, 1 | 0.665 / 0.245 / 0.090 |
| 0.5 | 6, 4, 2 | 0.867 / 0.117 / 0.016 |
| 0 (greedy) | n/a | 1 / 0 / 0 |

At T = 1, about one run in four would write `]` here and produce broken code. At T = 0 every run writes `)`.

**Why this matters for [PR #58](./silent-post-training-failures.md).** To prove a LoRA adapter is live, send the same 20 prompts to the base model and to the adapter, both at T = 0. Sampling randomness is gone, so any difference comes from the weights. If all 20 answers are byte-identical, the adapter is almost certainly not applied. That is how the author found the adapter with 0 of 80 tensors matched.

**Limits of temperature 0.**

- It is repeatable, not perfectly deterministic. Thinking Machines showed that the main cause is kernels that are not **batch invariant**: the result of the maths can change slightly with how many requests are batched together, and server load changes the batch. Quantised kernels add their own rounding. Two runs can occasionally differ by a token.
- So judge the diff over many prompts, not one: "20 of 20 identical" is a red flag; "19 of 20 different" means the adapter is doing something.
- Pick prompts where training should change behaviour (the task the adapter was trained for). On easy, generic prompts a working adapter may legitimately give the base answer.
- Temperature 0 shows the most likely path only. It says nothing about the spread of answers users see at higher temperatures.

**Interview line:** "The model only sees token IDs, and markers like `<|im_end|>` or `<think>` are single special IDs, so I compare prompts at the ID level, not just as strings. To prove a fine-tune is live I diff base and adapter at temperature 0 over a set of prompts; identical outputs across the set mean the adapter is not applied."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is a token ID? | The integer index of a token in the model's fixed vocabulary |
| What makes a token special? | It is a reserved single ID with a trained meaning, such as a role marker or end of turn |
| How can two identical-looking prompts differ? | Special tokens tokenised as text, or a BOS added twice, change the IDs |
| What does temperature 0 do? | Picks the top token every time (greedy), removing sampling randomness |
| Is temperature 0 fully deterministic? | No; batch effects and kernel rounding can still flip a token now and then |

## Sources

- [Byte-Pair Encoding tokenization](https://huggingface.co/learn/llm-course/en/chapter6/5), Hugging Face LLM Course
- [Text generation strategies](https://huggingface.co/docs/transformers/en/generation_strategies), Hugging Face Transformers documentation
- [Defeating Nondeterminism in LLM Inference](https://www.thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/), Horace He, Thinking Machines Lab, September 2025
- [Chat templates](https://huggingface.co/docs/transformers/en/chat_templating), Hugging Face Transformers documentation (special-token duplication warning)

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
