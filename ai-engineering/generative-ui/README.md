# Generative UI

The model builds the interface for each answer at runtime, instead of replying in plain text. How ChatGPT does it, and how to do the same on your own APIs.

## Index

| Open | What it covers |
| --- | --- |
| [Notes](./notes.md) | ChatGPT's intelligent UI (format, compiler, sandbox, native renderers), three levels you can build, the architecture on your own APIs with FastAPI and React code, streaming, safety, evals, and A2UI, MCP Apps and AG-UI |

## Jump to

- [How ChatGPT does it](./notes.md#2-how-chatgpt-does-it-from-the-article)
- [Three levels you can build](./notes.md#3-three-levels-you-can-build)
- [The architecture on your own APIs](./notes.md#4-the-architecture-on-your-own-apis-my-design)
- [Safety checklist](./notes.md#5-safety-checklist)
- [Open standards](./notes.md#7-open-standards-you-can-use-instead-of-your-own-schema)

## Check yourself

Answer from memory, then open the notes.

1. Why did Markdown, inline HTML and prebuilt cards each fall short?
2. Name the three stages of ChatGPT's rendering pipeline.
3. How does it keep a moved slider from resetting while the answer streams?
4. What is the difference between level 2 and level 3, and why is level 3 expensive?
5. A button in a generated UI closes a ticket. Who decides whether the close happens?
6. Why store components as a flat list with ids?
7. When would you pick A2UI, AG-UI or MCP Apps?

## Related

- [Pydantic and structured output](../frameworks/langchain/pydantic-and-structured-output.md): the same validation idea, used here for UI.
- [MCP](../tools-and-mcp/model-context-protocol/): MCP Apps puts a tool's UI inside Claude or ChatGPT.
- [Adversarial testing](../evals/adversarial-testing.md): prompt injection through the data a UI shows.

---

[Up one level](../README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
