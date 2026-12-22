# Counting tokens before you build

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Read first:** [Tokens, IDs and decoding](../foundations/tokens-ids-and-decoding.md) (what a token is)

*Question this note answers: before a single line of code exists, how many tokens will one request use?*

## Why it matters to me

Every cost question a client asks ("what will this cost a month?") comes down to tokens times price times volume. At Accenture my ServiceNow flows send a system prompt, a ticket, retrieved KB text and tool results on every call, and the bill is driven by the parts I never think about (history, tool results, thinking), not by the ticket. If I can list the parts of a request and put a number on each, I can estimate any system on paper in ten minutes.

## 1. Words to tokens: the rules of thumb

From OpenAI's help page (English text):

| Rule | Use it for |
| --- | --- |
| 1 token ≈ 4 characters | Strings, JSON, logs |
| 1 token ≈ ¾ of a word, so 100 tokens ≈ 75 words | Prose |
| 1 paragraph ≈ 100 tokens, 1,500 words ≈ 2,048 tokens | Documents |

So **tokens ≈ words × 1.33**. The repo's cohort notes say 1.3 to 1.5 tokens per word; use 1.33 for a first pass and 1.5 when you want a safe estimate.

Three things break the rule:

- **Different tokenisers give different counts.** Anthropic says Claude 4.7 and later models use a newer tokeniser that produces about 30 percent more tokens for the same text than earlier Claude models. A count made on one model family is not valid on another.
- **Other languages cost more.** OpenAI notes the split is language dependent and that a higher token-to-character ratio makes non-English use more expensive. For Hindi, Tamil or Arabic text, do not guess: count a sample.
- **Code, JSON, IDs and numbers** tokenise worse than prose. A ServiceNow record with sys_ids and timestamps will be well above 1.33 tokens per word.

**Count, don't guess, once you have real text.** Anthropic's token counting endpoint takes the same input as a real message (system prompt, tools, images, PDFs as base64) and returns the input token count. It is free but rate limited, and the count is an estimate that can differ slightly from the bill. OpenAI points to its Tokenizer tool and the `tiktoken` library.

## 2. What is inside one request

A model call is billed on everything you send and everything it writes, not only the user's message.

| Part | Sent on | Typical size (my working numbers, replace with yours) |
| --- | --- | --- |
| System prompt | every call | 500 to 3,000 tokens |
| Tool definitions (name, description, JSON schema) | every call when tools are passed | 150 to 500 per tool |
| Provider's hidden tool-use prompt | every call with tools | Anthropic lists 286 tokens for Claude Opus 5.5 and Sonnet 5.5 |
| Retrieved RAG chunks | every RAG call | chunks × chunk size, for example 5 × 400 = 2,000 |
| Conversation history | every turn after the first | grows each turn (section 3) |
| Tool results fed back | every agent step after a tool call | 200 to 5,000 per result |
| Images, PDFs, web pages | when attached | Anthropic's example: a 10 kB web page is about 2,500 tokens. Images: [V4, section 5](../vision/04-ocr-vs-vision-models-and-image-costs.md#5-what-an-image-costs-on-each-provider) |
| Output (the answer) | once | set a `max_tokens` cap |
| Reasoning (thinking) tokens | once per call | billed as output (section 4) |

The provider-specific numbers come from Anthropic's pricing page: the hidden tool-use system prompt is 286 tokens on Opus 5.5 and Sonnet 5.5, and built-in tools add their own (bash adds 325 tokens, the text editor 974, on Claude 4.7 and later).

## 3. Growth: history and agent loops

Models are stateless. A chat or an agent resends everything so far on every call, so input grows each turn and **total input grows with the square of the number of turns**.

**Chat.** Each turn adds a question q and an answer a. Turn k sends the fixed part F plus (k − 1)(q + a) of history. Over n turns:

```
total input = n × F + (q + a) × n(n − 1) / 2
```

**Agent loop.** Each step adds one tool call (o) and one tool result (r). With prefix P (system prompt and tools), task T and s tool calls, the model is called s + 1 times (the last call writes the answer):

```
total input = (s + 1)(P + T) + (o + r) × s(s + 1) / 2
```

Doubling the steps roughly quadruples the second term. That is why agents cost far more than one-shot calls, and why [agent memory](../agents/05-memory/01-agent-memory.md) strategies (summarise, evict, keep tool results out of history) are also cost strategies.

## 4. Output and reasoning tokens

- **Output is priced at 5 to 6 times input** on every Claude, OpenAI and Gemini model listed in [API pricing](./02-api-pricing-and-discounts.md). A small output count can still be a large share of the bill.
- **Thinking is output.** Anthropic: "The tokens that Claude uses to think are billed as output tokens, whether or not the response shows them." The bill uses the full thinking even when you only see a summary. Thinking blocks that stay in the context on later turns are billed as input at full length. Gemini's price list says the same: "Output (incl. thinking)".
- **Budget it explicitly.** Anthropic's thinking budget is a target, not a cap; only `max_tokens` is a hard limit. Read `usage.output_tokens_details.thinking_tokens` in a prototype to get a real number before you estimate.

## Worked example: one ServiceNow triage call

A bot reads a new incident and returns category, priority and assignment group as JSON.

| Part | How I sized it | Tokens |
| --- | --- | --- |
| System prompt and rules | 900 words × 1.33 | 1,200 |
| Category list and 20 assignment groups | 600 words × 1.33 | 800 |
| Three few-shot examples | 3 × 170 | 500 |
| **Stable prefix** | | **2,500** |
| Ticket short description and description | 300 words × 1.33 | 400 |
| **Input per call** | | **2,900** |
| JSON output with a one-line reason | 110 words × 1.33 | 150 |

No tools, no thinking, one call per ticket. The prefix (2,500) is the same on every call, which is what makes it cacheable; the 400 ticket tokens change every time. [API pricing](./02-api-pricing-and-discounts.md) turns these numbers into dollars.

**Interview line:** "Before I price anything I list what is in one request: system prompt, tool definitions, retrieved context, history, tool results, output and thinking. I size each with words times 1.33, then confirm with the provider's token counter on real text, because tokenisers differ by up to about 30 percent and agents resend history every step."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Rule of thumb for English? | About 4 characters or ¾ of a word per token; tokens ≈ words × 1.33 |
| Why recount when you switch models? | Tokenisers differ; Claude 4.7+ produces about 30 percent more tokens for the same text |
| Why do agents cost so much more than one call? | Each step resends everything so far, so input grows with the square of the steps |
| How are thinking tokens billed? | As output, at full length, even if you only see a summary |
| What hidden tokens come with tools? | Each tool's schema plus a provider tool-use prompt (286 tokens on Claude Opus 5.5 and Sonnet 5.5) |

## Interview questions

1. A client says "our tickets are short, so it'll be cheap". What else is in each request, and which part usually dominates?
2. Write the formula for total input tokens of a 10-step agent. What happens to cost if it needs 20 steps?
3. Why can the same prompt cost 30 percent more after a model upgrade with the same per-token price?
4. How would you estimate tokens for Hindi or Tamil ticket text?

## Sources

All read on 21 December 2026.

- [What are tokens and how to count them?](https://help.openai.com/en/articles/4936856-what-are-tokens-and-how-to-count-them), OpenAI Help Center
- [Pricing](https://platform.claude.com/docs/en/about-claude/pricing), Claude Platform docs (tokeniser change, tool-use tokens, web page sizes)
- [Token counting](https://platform.claude.com/docs/en/build-with-claude/token-counting), Claude Platform docs
- [Thinking pricing](https://platform.claude.com/docs/en/build-with-claude/thinking/pricing), Claude Platform docs
- [Gemini Developer API pricing](https://ai.google.dev/gemini-api/docs/pricing), Google AI for Developers

---

[Up one level](./README.md) · [Next: API pricing](./02-api-pricing-and-discounts.md) · [Tree](../learning-tree.md)
