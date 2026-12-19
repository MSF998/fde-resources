# Choosing an agent framework

Which framework to pick, and how agents built in different ones work together. Page 1 of 2.

**You are here:** page 1 of 2. Before: [MCP](../tools-and-mcp/model-context-protocol/enterprise-servers.md). Next: [One pipeline, three frameworks](./framework-masterclass.md).

```mermaid
flowchart TD
    Q{"What do you need?"}
    Q -->|"one agent with tools"| LC["LangChain create_agent"]
    Q -->|"control of every step"| LG["LangGraph"]
    Q -->|"a team with roles and tasks"| CR["CrewAI"]
    Q -->|"Microsoft stack, .NET"| MAF["Microsoft Agent Framework"]
```

## 1. Choose by way of thinking

The class rule still holds: do not ask what one can do that another cannot. Ask which way of thinking fits your team and your constraints.

| Framework | The picture | You define | Pick it when |
| --- | --- | --- | --- |
| **LangChain** `create_agent` | One agent and its tools | Model, tools, middleware | One agent is enough (start here) |
| **LangGraph** | A state machine | State, nodes, edges | You need control: branches, loops, approval, recovery |
| **CrewAI** | A team | Agents with role, goal and backstory, plus tasks | The work reads like job descriptions. **Flows** add event-driven control |
| **Microsoft Agent Framework** | Agents joined by workflows | Agents, then a sequential, concurrent, handoff, group chat or Magentic (manager-led) pattern | You build on Microsoft or .NET |

**AutoGen**, taught in class as the group chat option, was **archived on 20 November 2026** and gets no more fixes. Its successor is Microsoft Agent Framework, which also replaces Semantic Kernel. Do not start a new project on AutoGen.

## 2. Others you will hear about

| Name | In one line |
| --- | --- |
| **OpenAI Agents SDK** | A light library: agents, handoffs and guardrails |
| **Google ADK** | Agents plus graph workflows, with a choice of models and languages |
| **Strands Agents** | An open-source agent toolkit with swarm and graph patterns, common on AWS |

## 3. Mixed teams: A2A

**A2A** (agent to agent) lets an agent built in one framework call an agent built in another. Version 1.0 is current.

| Term | Meaning |
| --- | --- |
| **Agent Card** | A description of what an agent can do, published at `/.well-known/agent-card.json` |
| **Task** | One unit of work, with states such as working, input required, completed and failed |

**MCP connects an agent to tools. A2A connects an agent to other agents.**

## 4. What to say in an interview

"I start with one agent. I move to LangGraph when I need explicit control and recovery, or to a role-based framework when the team thinks that way. Before choosing I check that the project is still maintained. A2A lets different frameworks work together."

## Quick Q&A

| Question | Answer |
| --- | --- |
| LangGraph or CrewAI? | Explicit state and control, or roles and tasks |
| Is AutoGen still a choice? | No. It is archived. Use Microsoft Agent Framework |
| MCP or A2A? | Tools, or other agents |

## Check yourself

1. Name the signal that would move you from `create_agent` to LangGraph.
2. What does an Agent Card tell a client?

## Notes

- **Source:** cohort session on subgraphs and multi-framework agents (2026-10-13), instructor Vinay Kumar.
- **Updated 2026-12-19:** AutoGen's archiving, Microsoft Agent Framework and A2A 1.0.
- **Corrected:** the class said CrewAI uses LangGraph and LangChain inside. None of the CrewAI pages checked say so.
- **Added by me:** the diagram and the other-frameworks table.
- **Docs:** [CrewAI](https://docs.crewai.com/), [Agent Framework](https://learn.microsoft.com/en-us/agent-framework/overview/), [AutoGen repository](https://github.com/microsoft/autogen), [A2A](https://a2a-protocol.org/latest/), [A2A and MCP](https://a2a-protocol.org/latest/topics/a2a-and-mcp/).

**Next: [One pipeline, three frameworks](./framework-masterclass.md)** See the same job built three ways.

---

[Frameworks](./README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
