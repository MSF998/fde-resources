# What an agent is: parts and protocols

**Source:** FDE course, technical session 14

**Date:** 2026-07-31 | **Track:** Technical | **Session:** 14

**You are here:** stage 1 of 8 in the [agents flow](./README.md#the-flow). This is the start. **Next: [stage 2, when to use an agent](./when-to-use-an-agent.md).**

**Before you start:** you only need to know that an LLM takes text in and gives text out. Everything else is explained here.

What an agent is, the three parts it is built from, and the protocols that let it talk to people, to other agents and to tools.

```mermaid
flowchart LR
    A["1. What an agent is"] --> B["2. Agentic protocols"]
    B --> C["3. MCP components"]
```

## 1. What an agent is

An **AI agent** is an autonomous software entity powered by LLMs that processes natural language requests. It decides what to do next instead of following a fixed script. The loop it runs is covered in stage 3.

**Agent or not?** A single model call, or a fixed chain of steps you wrote, is not an agent, because the code decides what happens next. It becomes agentic as the model gets more say. The levels of freedom, and how to decide whether you need an agent at all, are the next note (stage 2). The system around the model (tools, memory, guardrails) is called the harness, covered in stage 7.

It is built from three parts:

| Part | What it is | Examples |
| --- | --- | --- |
| **LLM** | The model that reasons and decides | Any chat model |
| **Agentic framework** | The library that runs the loop, the tools and the state | LangChain, LangGraph, Strands |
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

**How mature are they?** In the cohort session on multi-agent systems, A2A handoff was described as not yet mature (buggy, and the hype had died down), so teams often hand off through a shared database or a workflow engine instead. This comes up again in stage 6. I did not check the current state of A2A.

## 3. MCP components

MCP is the one most projects use first. A server exposes three kinds of component:

| Component | What it is |
| --- | --- |
| **Tools** | Functions with a name, a description and a JSON schema for their arguments. The model decides when to call one |
| **Resources** | Read-only data the server makes available, such as files or records |
| **Prompt templates** | Reusable prompts with slots the user fills in, offered by the server |

The MCP session later defined all three: a tool can change things, a resource is read-only, and a prompt template wraps a short user query with the system role and rules.

**Interview line:** "An agent is an LLM, a framework that runs its loop, and protocols for how it talks. AG-UI connects it to people, A2A to other agents and MCP to tools and data."

## Next

**Next: [stage 2, when to use an agent](./when-to-use-an-agent.md).** Now you know what an agent is. The next note helps you decide whether your use case needs one, and how much freedom to give it.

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
- **Added by me:** the stage line, the three-part table, the protocol table and diagram, the A2A maturity pointer, the interview line and the Q&A.
- **Added in the link review:** the "Agent or not?" paragraph. It is a common definition, not from the session. This note has no links to other sections on purpose, only the next stage, so the flow reads in one line.
- **Gap:** the session gave no detail on AG-UI or A2A beyond one line each, so there is none here.

---

[Agents](./README.md) · [Home](../../README.md)
