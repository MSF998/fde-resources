# Agents

What agents are, how they loop, remember and work together. The notes form one flow, so read them in this order.

## The flow

```mermaid
flowchart LR
    S1["1. What and where: what an agent is, does my use case need one"] --> S2["2. One agent's loops: OTA, Ralph, ReAct, plan and execute"]
    S2 --> S3["3. Make it robust: checkpoints, human in the loop"]
    S3 --> S4["4. Memory: what it remembers"]
    S4 --> S5["5. Several agents: orchestrator, critic, deadlock"]
    S5 --> S6["6. The harness: the system around the model"]
```

| Stage | Question it answers | Open | Done when you can |
| --- | --- | --- | --- |
| 1. What and where | What is an agent, and does my use case need one? | [Agentic AI](./notes.md), [Agentic patterns](./agentic-patterns.md) | Name an agent's three parts, say what AG-UI, A2A and MCP each connect, and pick a level on the agency spectrum |
| 2. One agent's loops | How does one agent run? | [Session 3, part 1](./applied-ai-03-building-agents.md#part-1-how-one-agent-runs-stage-2) | Choose between OTA, Ralph, ReAct and plan and execute for a task |
| 3. Make it robust | What if it crashes or a step is risky? | [Session 3, part 2](./applied-ai-03-building-agents.md#part-2-make-it-robust-stage-3) | Explain checkpoint and resume with idempotency, and four ways to add a human |
| 4. Memory | What should it remember, and how do I keep the context small? | [Session 4, part 1](./applied-ai-04-memory-and-multi-agent.md#part-1-memory-stage-4) | Name the memory types, and pick eviction, summarization or external storage |
| 5. Several agents | When is one agent not enough? | [Session 4, part 2](./applied-ai-04-memory-and-multi-agent.md#part-2-several-agents-stage-5) | Describe an orchestrator and specialists, and stop a deadlock |
| 6. The harness | What surrounds the model, and how do I see what it did? | [Harness engineering](./harness-engineering/) | List the parts of a harness, and tell a trace from a span |

Sessions 3 and 4 are single files with two parts each, so you move between them. Each part ends with a "Next" line that tells you where to go. The agent system designs (paper to code, incident remediation) are in [worked designs](../evals/worked-designs.md).

## Jump to

**Stage 1: What and where**
- [What an agent is](./notes.md#1-what-an-agent-is), [agentic protocols](./notes.md#2-agentic-protocols), [MCP components](./notes.md#3-mcp-components)
- [The agency spectrum](./agentic-patterns.md#1-the-agency-spectrum), [where my use case fits](./agentic-patterns.md#2-where-does-my-use-case-fit), [work backwards](./agentic-patterns.md#3-the-work-backwards-method), [design patterns](./agentic-patterns.md#5-agent-design-patterns)

**Stage 2: One agent's loops**
- [What an agent is (the loop)](./applied-ai-03-building-agents.md#what-an-agent-is), [the four loops at a glance](./applied-ai-03-building-agents.md#the-four-loops-at-a-glance)
- [OTA](./applied-ai-03-building-agents.md#observe-think-act-ota-loop), [Ralph](./applied-ai-03-building-agents.md#ralph-loop), [OTA vs Ralph](./applied-ai-03-building-agents.md#ota-vs-ralph-how-to-choose), [ReAct](./applied-ai-03-building-agents.md#react-reason-and-act), [plan and execute](./applied-ai-03-building-agents.md#plan-and-execute)

**Stage 3: Make it robust**
- [File system as context](./applied-ai-03-building-agents.md#file-system-as-context)
- [Checkpoint and resume](./applied-ai-03-building-agents.md#checkpoint-and-resume)
- [Human in the loop (HITL)](./applied-ai-03-building-agents.md#human-in-the-loop-hitl)

**Stage 4: Memory**
- [Memory types](./applied-ai-04-memory-and-multi-agent.md#memory-types)
- [Managing the context window](./applied-ai-04-memory-and-multi-agent.md#managing-the-context-window)
- [Compression, weighted retention and writing](./applied-ai-04-memory-and-multi-agent.md#memory-compression-weighted-retention-and-writing)
- [Evolving memory demo](./applied-ai-04-memory-and-multi-agent.md#evolving-memory-demo)

**Stage 5: Several agents**
- [Multi-agent systems](./applied-ai-04-memory-and-multi-agent.md#multi-agent-systems)
- [Orchestrator and specialist](./applied-ai-04-memory-and-multi-agent.md#orchestrator-and-specialist-pattern)
- [Critic and refiner, mixture of agents, deadlock](./applied-ai-04-memory-and-multi-agent.md#critic-and-refiner-mixture-of-agents-deadlock)

**Stage 6: The harness**
- [What a harness is](./harness-engineering/notes.md#1-what-a-harness-is)
- [Seeing what the harness did](./harness-engineering/notes.md#2-seeing-what-the-harness-did)

**Quick Q&A:** [Agentic AI](./notes.md#quick-qa), [patterns](./agentic-patterns.md#quick-qa), [session 3](./applied-ai-03-building-agents.md#quick-qa), [session 4](./applied-ai-04-memory-and-multi-agent.md#quick-qa), [harness](./harness-engineering/notes.md#quick-qa)

## Check yourself

Answer from memory, then open the notes.

1. What are an agent's three parts, and what do AG-UI, A2A and MCP each connect?
2. How do you decide whether a use case needs an agent, and which level of the spectrum fits?
3. What is the observe, think, act loop, and when do you add a Ralph loop around it?
4. What is the difference between ReAct and plan and execute?
5. How do you make an agent survive a crash, and what must be idempotent?
6. What are the main types of agent memory, and how do eviction, summarization and external storage differ?
7. What does an orchestrator do, and how do you stop two agents from deadlocking?
8. What is a harness, and how does a trace differ from a span?

## Related

- [Frameworks](../frameworks/)
- [AgentCore](../cloud/amazon-bedrock/)
- [Observability](../observability/)

---

[Up one level](../README.md) · [Home](../../README.md)
