# Dates in chat templates: why the prompt cache resets at midnight

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Learn these first:** [Tokens, IDs and decoding](../foundations/tokens-ids-and-decoding.md), [Chat templates and prompt parity](./chat-templates-and-prompt-parity.md). The full order is in the [prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note).

## Why it matters to me

My ServiceNow ticket-resolution platform sends long, mostly fixed system prompts, so a prefix cache is where most of the latency and cost saving sits. Anything that changes near the top of the prompt, such as a date, a timestamp or a per-request flag, throws that saving away without any error. Before I put a self-hosted model behind an overnight agent like EricaAgent, I would pin the date and keep the reasoning setting fixed per conversation. It is also a concrete answer when an FDE interview asks why LLM latency suddenly jumped for no obvious reason.

**Source:** [Chat templates inserting dates invalidate prompt caches at midnight](https://doug.sh/posts/glimmer-prompt-cache-midnight/), Doug Calobrisi, 19 December 2026. Picked for the daily AI engineering reading list, 20 December 2026.

**Read first:** [Prompt caching](../production/applied-ai-06-productionization-and-gotchas.md#prompt-caching), [How an inference engine works](./mini-inference-engine.md), [Self-hosting open models](./self-hosting-open-models.md)

Inference servers skip re-reading the start of a prompt they have already processed; vLLM calls this the prefix cache. Muse Glimmer 1.5's chat template writes the current date into every prompt, in a block placed before the system prompt. When the server's clock passes midnight, that line changes, the cached prefix no longer matches, and the whole conversation is read again. An agent running overnight pays for this in the middle of its work.

## Which templates write a date

| Behaviour | Models the author checked |
| --- | --- |
| Date in every prompt, not settable per request | Muse Glimmer 1.5, gpt-oss 20b and 120b, SmolLM3 3B |
| Date only when no system prompt is sent | Glimmer 1.0, Mistral Small 4, Mistral Medium 3.5, Ministral 3 14B Instruct |
| No date | Most others, including Mistral Large 4, Qwen, GLM 5.3, Nemotron, DeepSeek V4.1 Flash, Gemma 4, Granite 4.2 |

The date is not the only trap. Glimmer's reasoning-effort line sits after the system prompt and tools, so changing the effort invalidates the cache from that point on. A request that sends no effort defaults to the highest setting, so a client that sometimes leaves it out also changes the prompt.

## The measurements

Two RTX 3090s, a 26K-token prompt, time to first token:

| Change | vLLM | llama.cpp |
| --- | --- | --- |
| First read | 11.49 s | |
| Same request again | 0.19 s | 0.22 s |
| Date moved to the next day | 11.59 s | 9.70 s |
| Reasoning effort changed | 11.56 s | 9.72 s |
| Second conversation, same system prompt | 11.44 s (default settings) | 0.36 s |

A cache miss costs about 60 times a hit here. At the extreme, a 1-million-token prompt took about 17 minutes to read.

## The fixes

1. **Pin the date.** Choose it when a session starts and send it with every request. On vLLM, pass `"chat_template_kwargs": {"current_date": "2026-12-19"}`. For models with no such field, serve an edited template with the date line removed (`--chat-template` on vLLM, `--chat-template-file` on llama.cpp).
2. **Keep reasoning effort fixed** for each conversation, and always send it explicitly.
3. **On vLLM, add `--prefix-cache-retention-interval 4096`.** It brought a second conversation on a shared system prompt down to 0.19 s and a new conversation at a different effort to 0.25 s. It does not help with the date change, and memory use stayed about the same (about 21.4 GiB per card).

On llama.cpp, `--swa-full` cut the re-read after an effort change from 9.91 s to 6.09 s, but made first reads about 0.7 s slower and raised memory from 20.2 GiB to 31.9 GiB.

## Limits

One author, one model family in depth, consumer GPUs and pre-release vLLM. The numbers show the size of the effect, not what a production cluster will see.

## What this means for an FDE

1. **Treat the prompt prefix as a contract.** Put fixed content first and anything that changes per request (dates, user IDs, flags) as late as possible.
2. **Read the chat template**, not just the model card, before self-hosting. Templates can inject text you never sent.
3. **Monitor cache hit rate and time to first token by hour.** A daily spike at midnight in the server's time zone points straight at this.
4. **Hosted APIs have the same rule.** Prompt caching on Bedrock or other providers also matches on an exact prefix, so a timestamp at the top of a system prompt breaks it the same way.

**Interview line:** "If latency jumps at the same time every night, I check what changes at the top of the prompt. A chat template that writes today's date invalidates the whole prefix cache at midnight, so I pin the date per session, keep per-request flags late in the prompt and watch cache hit rate."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is a prefix cache? | The server reuses its work on the start of a prompt it has already read, so only the new part is processed |
| Why does a date break it? | The date sits before the system prompt, so a new day changes the prefix and everything after it is re-read |
| How big is the cost here? | About 11.5 s instead of 0.19 s for a 26K-token prompt on vLLM |
| How do you fix it? | Pin the date per session, or serve a template without the date line |
| What else breaks the cache? | Changing reasoning effort, or leaving it out so it falls back to the default |

## Sources and changes

- **From the article:** the template survey, the timings and the fixes.
- **Added by me:** the FDE section, the point about hosted prompt caching, and the interview line.

---

[AI Engineering](../README.md) · [Home](../../README.md)
