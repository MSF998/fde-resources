# Chat templates and prompt parity: how a list of messages becomes one prompt, and why it must match

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Needed for:** [PR #57](./prompt-cache-dates-in-chat-templates.md) (Dates in chat templates), [PR #58](../foundations/silent-post-training-failures.md) (Silent post-training failures)
**Read first:** [Tokens, IDs and decoding](../foundations/tokens-ids-and-decoding.md), [Prompt caching](../production/applied-ai-06-productionization-and-gotchas.md#prompt-caching), [How an inference engine works](./mini-inference-engine.md)

*Question this note answers: what is a chat template, where does it run, and how can it silently break a fine-tune or a prompt cache?*

## What a chat template is

A model only reads one flat sequence of tokens. An API call sends a **list of messages** (`system`, `user`, `assistant`, tool results). The **chat template** is a small program, shipped with the model, that turns the list into the exact string the model was trained on, including its special tokens.

- It is written in **Jinja**, a text templating language with loops and if-statements.
- It lives in the model repo as `chat_template.jinja` (current) or inside `tokenizer_config.json` under `chat_template` (older). If both exist, Hugging Face uses the `.jinja` file.
- `tokenizer.apply_chat_template(messages, add_generation_prompt=True)` runs it in Python.

## What it produces

For a Qwen-style model, these messages:

```python
[{"role": "system", "content": "You are a support agent."},
 {"role": "user", "content": "Reset my VPN token."}]
```

become this string (each `<|...|>` marker is one special token ID, see note 23):

```text
<|im_start|>system
You are a support agent.<|im_end|>
<|im_start|>user
Reset my VPN token.<|im_end|>
<|im_start|>assistant
```

The last line is the **generation prompt**: an open assistant header that tells the model "your turn now". Without it the model may continue the user's message instead of replying. A simplified template that does this:

```jinja
{%- for m in messages %}
{{- '<|im_start|>' + m['role'] + '\n' + m['content'] + '<|im_end|>\n' }}
{%- endfor %}
{%- if add_generation_prompt %}{{- '<|im_start|>assistant\n' }}{%- endif %}
```

## Variables and injected text

Templates take extra variables, and some write text you never sent:

- **Thinking switches:** Qwen3's template reads `enable_thinking`; when it is false it inserts an empty `<think>` block so the model skips reasoning. Others read a **reasoning effort** value and write a line such as a "Reasoning: high" instruction.
- **Dates:** per [PR #57](./prompt-cache-dates-in-chat-templates.md), Muse Glimmer 1.5, gpt-oss and SmolLM3 write a line like `Current date: 2026-12-19` into every prompt, before the system prompt.
- **Tools:** tool schemas are rendered into the system part, and tool calls are wrapped in tags like `<tool_call>`.

## How serving engines apply them

vLLM's `/v1/chat/completions` endpoint runs the model's own template on every request. `--chat-template <file>` replaces it server-wide. A request can pass template variables with `"chat_template_kwargs": {"enable_thinking": false}` or `{"current_date": "2026-12-19"}`; the variable names depend on each model's template. llama.cpp has `--chat-template-file`. The template that runs at serving time is therefore whatever the server was started with, which may not be the one the training script used.

## Template drift and prompt parity

**Template drift:** training data was formatted by one template (or a hand-written formatter) and serving uses another. Small differences (a missing newline, `<think>` tags placed differently, a missing generation prompt) teach the model one format and then show it another. In [PR #58](../foundations/silent-post-training-failures.md) a bake script omitted the template flag, so every training completion ended with `<think>` left open, and the gate that should have caught it used a third template.

**Prompt parity check:** take real requests exactly as the gateway sends them, render each through (a) the serving template path and (b) the training formatter, then assert:

1. **Byte parity:** the two strings are identical. Print a diff when they are not.
2. **Token parity:** the two token ID lists are identical. This catches cases bytes miss: special tokens tokenised as plain text, or a BOS added twice.

[PR #58](../foundations/silent-post-training-failures.md)'s version ran in 3.8 s on a CPU and failed all three live models.

## Why a changing prefix breaks prefix caching

vLLM's prefix cache splits the prompt into fixed-size **blocks** of tokens and hashes each block together with the hash of the block before it. A request reuses cached work only up to the first block whose hash differs. So one changed token near the top changes every later hash, and the whole prompt is recomputed.

## Worked example

A 26K-token agent prompt with block size 16 is about 1,625 blocks.

| Where the date line sits | Blocks that miss after midnight | Effect ([PR #57](./prompt-cache-dates-in-chat-templates.md) timings, vLLM) |
| --- | --- | --- |
| Token 20, before the system prompt (Glimmer's template) | Block 2 onwards: about 1,624 of 1,625 | 0.19 s becomes about 11.6 s to first token |
| Last 30 tokens, after the history | The last 2 or 3 blocks | Almost all of the prefix still hits |
| Pinned per session via `chat_template_kwargs` | None until the session ends | Stays at a cache hit |

**Interview line:** "The chat template is part of the model. I read it before deploying, render training and serving prompts through it and compare them byte for byte and token for token, and keep anything that changes, like dates or effort flags, pinned or at the end so the prefix cache keeps hitting."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is a chat template? | A Jinja program that turns a message list into the exact string and special tokens the model expects |
| What is the generation prompt? | The open assistant header appended so the model starts its reply |
| What is template drift? | Training and serving format prompts differently, so the model is served a format it was not trained on |
| Why check tokens as well as bytes? | Special tokens and BOS handling can change IDs while the text looks the same |
| Why does a date at the top hurt latency? | Block hashes chain, so a change in an early block invalidates every later block |

## Sources

- [Chat templates](https://huggingface.co/docs/transformers/en/chat_templating) and [Writing a chat template](https://huggingface.co/docs/transformers/chat_templating_writing), Hugging Face Transformers documentation
- [Automatic prefix caching](https://docs.vllm.ai/en/stable/design/prefix_caching/), vLLM design documentation
- [Muse Glimmer 1.5's Chat Template Invalidates Your Prompt Cache at Midnight](https://doug.sh/posts/glimmer-prompt-cache-midnight/), Doug Calobrisi, December 2026
- [Our LoRA was all zeros and nothing complained](https://praex.ai/blog/our-lora-was-all-zeros), Davor Jerković, Praex, December 2026

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
