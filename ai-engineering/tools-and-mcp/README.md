# Tools and MCP

How a model reaches live data and takes actions: tool calling, and the protocol that standardizes it.

**Read first:** [Agents](../agents/). See the [learning path](../learning-tree.md#the-learning-path).

## Index

| Open | What it covers |
| --- | --- |
| [Model Context Protocol](./model-context-protocol/) | Why MCP, host, client and server, primitives, building a server, an enterprise server, with example code |
| [Code graphs for coding agents](./code-graphs-for-coding-agents.md) | SpannerCG: a code graph served over MCP instead of grep, up to 50% fewer tokens and 65% fewer tool calls |
| [Tool calling in LangChain](../frameworks/langchain/tool-calling.md) | How a model picks and calls a tool, in code |
| [Cohort session 2: tool use and RAG](../rag/applied-ai-02-tool-use-and-rag.md) | Tool use alongside retrieval |
| [Usability heuristics](./usability-heuristics.md) | What they are and how they carry over to tools an LLM uses |
| [Code graphs and ASTs](./code-graphs-and-asts.md) | How a tool turns source code into a graph an agent can query |
| [Oversized tool results](./oversized-tool-results.md) | What a tool should return when its answer is too big: five options, a size budget filled in priority order, a list of what was left out, and stopping rules for "call again" |
| [Agentic Resource Discovery 1.0 and Banyan](./agentic-resource-discovery.md) | Agents search a catalog for tools, skills and datasets at runtime, then fetch live figures from the publisher; 56% fewer tokens and 65% less time in Hugging Face's test, accuracy claimed but not shown |

## Related

- [Production failure modes](../frameworks/langchain/production-failure-modes.md) for when a tool call goes wrong
- [Claude Code: tools, MCP, hooks, permissions](../agents/07-harness/02-claude-code.md#3-tools-mcp-hooks-permissions) for how a real harness wires tools
- [Safety](../safety/) for tool permissions and human approval

---

[Up one level](../README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
