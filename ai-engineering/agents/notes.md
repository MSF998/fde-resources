# Agentic AI

**Source:** FDE course, technical session 14

**Date:** 2026-07-31 | **Track:** Technical | **Session:** 14

**You are here:** stage 1 of 6 in the [agents flow](./README.md#the-flow), part one. Next: [agentic patterns](./agentic-patterns.md) (where a use case fits), then [building agents](./applied-ai-03-building-agents.md).

**Read first:** [Foundations](../foundations/), [Prompting](../prompting/), [tool use](../rag/applied-ai-02-tool-use-and-rag.md). See the [learning path](../learning-tree.md#the-learning-path).

What an agent is, the three parts it is built from, and the protocols that let it talk to people, to other agents and to tools.

```mermaid
flowchart LR
    A["1. What an agent is"] --> B["2. Agentic protocols"]
    B --> C["3. MCP components"]
```

## 1. What an agent is

An **AI agent** is an autonomous software entity powered by LLMs that processes natural language requests. It decides what to do next instead of following a fixed script. The loop it runs, and the patterns for it, are in [building agents](./applied-ai-03-building-agents.md#what-an-agent-is).

It is built from three parts:

| Part | What it is | Where to learn it |
| --- | --- | --- |
| **LLM** | The model that reasons and decides | [Foundations](../foundations/) |
| **Agentic framework** | The library that runs the loop, the tools and the state | [LangChain](../frameworks/langchain/), [LangGraph](../frameworks/langgraph/), [Strands](../frameworks/strands-agents-sdk/) |
| **Agentic protocols** | The rules for how the agent talks to people, other agents and tools | Section 2 below |

## 2. Agentic protocols

**Agentic protocols** are the communication standards and rules that define how different systems, agents and components interact. A protocol means any two pieces that follow it can work together without custom glue.

| Protocol | It connects | What it does |
| --- | --- | --- |
| **AG-UI** | A human and an agent | Standardises how human instructions are handled and how UI updates are streamed back |
| **A2A** (agent to agent) | An agent and another agent | Lets agents communicate to collaborate. The session compared it to TCP/IP |
| **MCP** (Model Context Protocol) | An agent and its tools and data | Standardises tool calls and context handling across different models |

```mermaid
flowchart LR
    U[User] <-->|AG-UI| AG[Agent]
    AG <-->|A2A| AG2[Another agent]
    AG <-->|MCP| T[Tools and data]
```

The diagram is my summary of the table above.

**How mature are they?** In the cohort session on multi-agent systems, A2A handoff was described as not yet mature (buggy, and the hype had died down), so teams often hand off through a shared database or a workflow engine instead. See [session 4](./applied-ai-04-memory-and-multi-agent.md#orchestrator-and-specialist-pattern). I did not check the current state of A2A.

## 3. MCP components

MCP is the one most projects use first. A server exposes three kinds of component:

| Component | What it is |
| --- | --- |
| **Tools** | Functions with a name, a description and a JSON schema for their arguments. The model decides when to call one |
| **Resources** | Data the server makes available for the model to read, such as files or records (my one-line definition) |
| **Prompt templates** | Reusable prompts the server offers (my one-line definition) |

The session listed all three but defined only tools. The definitions of resources and prompt templates are standard MCP descriptions that I added. For the full notes and a small server and client, see [Model Context Protocol](../frameworks/model-context-protocol/).

**Interview line:** "An agent is an LLM, a framework that runs its loop, and protocols for how it talks. AG-UI connects it to people, A2A to other agents and MCP to tools and data."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is an AI agent? | An autonomous software entity powered by an LLM that processes natural language requests and decides its own next steps |
| What are an agent's main parts? | The LLM, an agentic framework and agentic protocols |
| What is an agentic protocol? | A standard for how systems, agents and components interact |
| AG-UI, A2A and MCP: what is each for? | AG-UI between human and agent, A2A between agents, MCP between an agent and its tools and data |
| What does an MCP server expose? | Tools, resources and prompt templates |
| What is a tool in MCP? | A function with a name, a description and a JSON schema for its arguments |

## Notes

- **Restructured** from a nested outline into prose and tables, as the first note in the agents flow. The session's content is all kept.
- **Added by me:** the stage line, the three-part table, the protocol table and diagram, the A2A maturity pointer, the one-line definitions of MCP resources and prompt templates (flagged above), the interview line and the Q&A.
- **Gap:** the session gave no detail on AG-UI or A2A beyond one line each, so there is none here.

---

[Agents](./README.md) · [Home](../../README.md)
