# Code graphs for coding agents: fewer tokens than grep (SpannerCG)

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Learn these first:** [Code graphs and ASTs](./code-graphs-and-asts.md). The full order is in the [prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note).

## Why it matters to me

Agents on large client codebases burn tokens on grep and full-file reads, and every file they load is sent again on each later turn. A code graph exposed as MCP tools answers "who calls this" and "what breaks if I change this" in one query, which is the kind of tool design I want for my tools-and-mcp work and any coding agent I deploy for a client. The same idea fits my ServiceNow work: give the agent structured queries over known relationships instead of letting it search raw text. In an FDE interview it is a concrete example of cutting agent cost by changing the tool, not the model.

**Source:** [Reduce your AI spend and accelerate coding agent development with Spanner Graph](https://cloud.google.com/blog/products/databases/cut-ai-coding-agent-token-costs-with-code-graphs-on-spanner), Charlie Qian and Piyush Mathur (Google Cloud blog), 19 December 2026. Picked for the daily AI engineering reading list, 20 December 2026.

**Read first:** [Model Context Protocol](./model-context-protocol/), [Local embeddings for code search](../rag/local-embeddings-for-code-search.md), [Harness cost](../agents/07-harness/03-harness-cost.md)

The post says coding agents often spend 40% to 60% of their turns and tokens searching for code with grep, find and full-file reads. Because each loaded file stays in the conversation, early exploration becomes a cost on every later turn. Google's answer is SpannerCG, an open-source indexer and MCP tool that stores a graph of the code in Spanner and lets the agent query it.

## How it works

```mermaid
flowchart LR
    R[Repository] -->|parse locally or in CI| I[Indexer]
    S[Optional SCIP index:<br/>compiler-verified references] --> I
    I -->|graph metadata only| G[(Spanner)]
    A[Coding agent] -->|MCP: targeted queries| G
    G -->|code slices, caller chains,<br/>blast radius, cross-repo links| A
```

- **What is indexed:** syntax structure, symbol definitions, call paths and cross-repo dependencies. An optional SCIP file adds references checked by the compiler.
- **Where it lives:** in the team's own Spanner instance. Source files stay in your environment; only graph metadata goes to Spanner, with your own encryption keys and region.
- **What the agent gets:** precise code slices, caller chains, impact paths across several hops (including affected tests) and relationships across repos without checking them out.
- **Keeping it fresh:** a sync step runs in CI as pull requests merge.
- **Agents:** Claude Code, Google Antigravity, OpenAI Codex and other MCP clients.

## The results

In internal A/B tests on open-source repositories, agents used **up to 50% fewer tokens** and made **up to 65% fewer tool calls** than with standard file search. Savings varied with codebase structure, language, model reasoning effort and harness output limits.

## Limits

These are vendor figures with no details on the number of repos, tasks or models, and no accuracy or task-success numbers. The post doesn't name the MCP tools, the graph schema or the supported languages, and says nothing about Spanner or indexing cost. You also need a Spanner instance and a CI step to keep the graph current.

## What this means for an FDE

1. **Fix cost in the tools before the model.** A better tool cut calls by up to 65% here; switching models would not.
2. **Return answers, not files.** A tool that returns the exact slice or caller list keeps the context small for every later turn.
3. **Ask for task-success numbers.** "Fewer tokens" only counts if the agent still solves the task; measure both in a client pilot.
4. **Check where the data goes.** Here only metadata leaves the client's environment, which is the question a security review will ask first.

**Interview line:** "Most of a coding agent's tokens go on finding code, and every file it reads is resent each turn. I would give it structured tools, such as a code graph over MCP for callers and blast radius, so it gets the exact slice it needs. Google reports up to 50% fewer tokens that way, but I would confirm task success in a pilot before trusting the saving."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Why is grep expensive for agents? | Each file read stays in context and is resent on every later turn |
| What does SpannerCG store? | A graph of symbols, calls and dependencies, not the source files |
| What does SCIP add? | Compiler-verified references, so the graph is more exact |
| What were the savings? | Up to 50% fewer tokens and 65% fewer tool calls, in Google's own tests |
| What is missing from the claim? | Accuracy or task-success figures and cost |

## Sources and changes

- **From the article:** the tool, architecture and figures.
- **Added by me:** the diagram, the FDE section and the interview line.

---

[Tools and MCP](./README.md) · [Home](../../README.md)
