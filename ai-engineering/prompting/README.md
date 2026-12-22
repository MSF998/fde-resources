# Prompting

Writing, structuring and managing prompts. The notes form one flow, so read them in this order.

## The flow

```mermaid
flowchart LR
    S1["1. Think: why a harness, prompt anatomy"] --> S2["2. Write: styles and habits"]
    S2 --> S3["3. Make it reliable: schemas, injection, voting"]
    S3 --> S4["4. Manage: templates and versions"]
    S4 --> S5["5. Prove it and ship it: evals and practices"]
```

| Stage | Question it answers | Open | Done when you can |
| --- | --- | --- | --- |
| 1. Think | Why is a prompt not enough in production, and what goes in one? | [Part 1: Think](./applied-ai-01-prompting-llms-reliably.md#part-1-think-stage-1) | Name the three parts of a prompt and choose direct, chain-of-thought or few-shot with numbers |
| 2. Write | Which style do I write it in? | [Writing prompts](./writing-prompts.md) | Pick a style by what the output is for, and name the 7 tags |
| 3. Make it reliable | What stops bad output? | [Part 2: Make it reliable](./applied-ai-01-prompting-llms-reliably.md#part-2-make-it-reliable-stage-3) | Defend against injection in layers, and say when to use a schema or majority voting |
| 4. Manage | How do I keep prompts out of code and versioned? | [Managing prompts](./managing-prompts.md) | Choose a versioning option and render retrieved docs with citations |
| 5. Prove it and ship it | How do I change a prompt without breaking production? | [Part 3: Prove it and ship it](./applied-ai-01-prompting-llms-reliably.md#part-3-prove-it-and-ship-it-stage-5) | Explain evals first, a regression harness and provider switching |

The cohort note is one file with three parts, so you move between it and the other two notes. Each part ends with a "Next" line that tells you where to go.

## More notes

In learning order. The [prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) says what to read before each.

| Open | What it covers |
| --- | --- |
| [Prompt optimisation and data flywheels](./prompt-optimisation-and-data-flywheels.md) | Tuning prompts against a metric, and feeding production back into it |

## Jump to

**Stage 1: Think**
- [Core idea: build a harness, not a prompt](./applied-ai-01-prompting-llms-reliably.md#core-idea-build-a-harness-not-a-prompt)
- [Prompt anatomy](./applied-ai-01-prompting-llms-reliably.md#prompt-anatomy)
- [Direct, chain-of-thought and few-shot](./applied-ai-01-prompting-llms-reliably.md#direct-chain-of-thought-and-few-shot)

**Stage 2: Write**
- [Habits to remember](./writing-prompts.md#1-habits-to-remember)
- [Choosing a style](./writing-prompts.md#2-choosing-a-style)
- [7 tag](./writing-prompts.md#3-the-7-tag-technique), [Markdown](./writing-prompts.md#4-markdown-prompting), [keyword](./writing-prompts.md#5-keyword-prompting), [JSON style](./writing-prompts.md#6-json-style-prompting)
- [A production system prompt (GPT-5)](./writing-prompts.md#7-what-a-production-system-prompt-looks-like-gpt-5-insights)

**Stage 3: Make it reliable**
- [Structured outputs](./applied-ai-01-prompting-llms-reliably.md#structured-outputs)
- [Failure modes and defenses](./applied-ai-01-prompting-llms-reliably.md#failure-modes-and-defenses): [hallucination](./applied-ai-01-prompting-llms-reliably.md#hallucination), [prompt injection](./applied-ai-01-prompting-llms-reliably.md#prompt-injection), [sycophancy](./applied-ai-01-prompting-llms-reliably.md#sycophancy)
- [Self-consistency and majority voting](./applied-ai-01-prompting-llms-reliably.md#self-consistency-and-majority-voting)

**Stage 4: Manage**
- [Jinja2 for prompt templating](./managing-prompts.md#1-jinja2-for-prompt-templating)
- [Prompt versioning strategies](./managing-prompts.md#2-prompt-versioning-strategies)
- [Working with docs in RAG prompts](./managing-prompts.md#3-working-with-docs-in-rag-prompts)
- [Docs are structured data, not files](./managing-prompts.md#4-docs-are-structured-data-not-files)

**Stage 5: Prove it and ship it**
- [Production practices](./applied-ai-01-prompting-llms-reliably.md#part-3-prove-it-and-ship-it-stage-5)
- [Quick Q&A](./applied-ai-01-prompting-llms-reliably.md#quick-qa)

**Related:** the fact-checking agent design now lives in [worked designs](../evals/worked-designs.md#system-design-fact-checking-agent).

## Check yourself

Answer from memory, then open the notes.

1. Why is "build a harness, not a prompt" the core idea, and what are the three parts of every production prompt?
2. When would you choose chain-of-thought over a direct answer, and what does each cost?
3. Name the parts of the 7 tag technique.
4. Which style would you use for an image model, for output that code parses, and for an advice prompt?
5. What is prompt injection, and what are the layered defenses?
6. When do you use a schema, and when majority voting?
7. Why keep prompts in template files instead of code, and what do you log on every call?
8. What do you do before changing a prompt or a model in production?

## Further reading

- [GPT-5 system prompt leaked: 7 prompt engineering tricks](https://medium.com/data-science-in-your-pocket/gpt-5-system-prompt-leaked-7-prompt-engineering-tricks-to-learn-85532a647cdf)
- [Jinja2 prompting guide](https://medium.com/@alecgg27895/jinja2-prompting-a-guide-on-using-jinja2-templates-for-prompt-management-in-genai-applications-e36e5c1243cf)

---

[Up one level](../README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
