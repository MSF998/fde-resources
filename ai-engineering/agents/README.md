# Agents

What an agent is, how it runs, how it stays safe, how it remembers, how several work together, and how to build one. Eight stages, one folder each, with one main note per stage and deep dives after some of them. Read them in this order.

## The flow

Each note opens with a "You are here" line that says the stage number, what comes before and what comes next.

```mermaid
flowchart TD
    A["1. What an agent is: parts and protocols"] --> B["2. Decide: do you need an agent, and how much freedom?"]
    B --> C["3. One agent runs: loops"]
    C --> D["4. Keep it alive: checkpoints, human in the loop"]
    D --> E["5. Remember: memory and the context window"]
    E --> F["6. Several agents: orchestrator, critic, deadlock"]
    F --> G["7. Look inside: the harness"]
    G --> H["8. Build it: two worked projects"]
```

Each stage has its own numbered folder, and the files inside are numbered in reading order: the main note is always `01`, and the deep dives follow. Read each stage's deep dives after its main note.

| Stage | Folder | Main note | Deep dives, in order |
| --- | --- | --- | --- |
| 1. What an agent is | [01-what-an-agent-is](./01-what-an-agent-is/) | [What an agent is](./01-what-an-agent-is/01-what-is-an-agent.md): the three parts (model, framework, protocols), AG-UI, A2A and MCP | none |
| 2. Decide | [02-decide](./02-decide/) | [When to use an agent](./02-decide/01-when-to-use-an-agent.md): the agency spectrum, working backwards, the design process, design patterns | none |
| 3. One agent runs | [03-loops](./03-loops/) | [Agent loops](./03-loops/01-agent-loops.md): OTA, Ralph, ReAct, plan and execute, and how to choose | none |
| 4. Keep it alive | [04-keep-it-alive](./04-keep-it-alive/) | [Making agents robust](./04-keep-it-alive/01-making-agents-robust.md): file system as context, checkpoint and resume, idempotency, human in the loop | [Goal drift](./04-keep-it-alive/02-goal-drift-in-long-running-agents.md) (agents that run for weeks), [durable execution](./04-keep-it-alive/03-durable-execution-for-agents.md) (one short checkpointed workflow per turn), [what survives an aborted tool call](./04-keep-it-alive/04-what-survives-an-aborted-tool-call.md) (zero duplicates is not recovery) |
| 5. Remember | [05-memory](./05-memory/) | [Agent memory](./05-memory/01-agent-memory.md): memory types, eviction, summarization, external storage, writing and decaying memory | [Memory controls](./05-memory/02-memory-controls.md) (does "forget that" work), [memory vs cached context](./05-memory/03-memory-vs-cached-context.md) (is a memory layer worth it), [Eggshell: memory as a cache](./05-memory/04-eggshell-memory-as-a-cache.md) (evidence pinned to file hashes), [search is not learning](./05-memory/05-search-is-not-learning.md) (notes from graded runs), [always-on agents](./05-memory/06-always-on-agents.md) (inbox, timers, memory, permissions, outbox), [persistent agent patterns](./05-memory/07-persistent-agent-patterns.md) (watch mode, goal files, heartbeat, nightly memory merge), [sessions and conversation state](./05-memory/08-sessions-and-conversation-state.md) (where chat history lives, one turn, two requests at once), [user preferences and long-term memory](./05-memory/09-user-preferences-and-long-term-memory.md) (profile vs memory items, extract and update, inject) |
| 6. Several agents | [06-several-agents](./06-several-agents/) | [Several agents](./06-several-agents/01-multi-agent-systems.md): when to split, orchestrator and specialist, critic, mixture of agents, deadlock | [One agent vs many](./06-several-agents/02-one-agent-vs-many.md) (a real nine-to-one merge), [swarms at scale](./06-several-agents/03-swarms-at-scale.md) (hundreds of agents), [group behaviour of agents](./06-several-agents/04-group-behaviour-of-agents.md) (why sensible agents fail together), [governing groups of agents](./06-several-agents/05-multi-agent-governance.md) (five collective failures and their fixes), [self-managing agent teams](./06-several-agents/06-self-managing-agent-teams.md) (agents recruit and pause teammates, no orchestrator), [Samsung's multi-agent AIOps on AgentCore](./06-several-agents/07-samsung-aiops-on-agentcore.md) (orchestrator, six supervisors, agents propose and engineers approve) |
| 7. Look inside | [07-harness](./07-harness/) | [Harness engineering](./07-harness/README.md#the-flow), four parts: [what a harness is](./07-harness/01-what-a-harness-is.md), [Claude Code](./07-harness/02-claude-code.md), [running it unsupervised](./07-harness/04-claude-code-best-practices.md), [build an agent loop](./07-harness/06-build-an-agent-loop.md) | Harness: [the harness tax](./07-harness/03-harness-cost.md), [loop engineering](./07-harness/05-loop-engineering.md), [programmatic tool calling](./07-harness/07-programmatic-tool-calling.md), [unhobbling harnesses](./07-harness/08-unhobbling-harnesses.md). Building on it: [designing tools for agents (AX)](./07-harness/09-llm-first-interfaces.md), [orchestrator pattern](./07-harness/10-orchestrator-pattern.md), [sharing context with subagents](./07-harness/11-sharing-context-with-subagents.md), [production agent primitives](./07-harness/12-production-agent-primitives.md) |
| 8. Build it | [08-build](./08-build/) | [Sales agent](./08-build/01-applied-project-sales-agent.md), then [recovery agent](./08-build/02-applied-project-recovery-agent.md): discovery, tools, Redis memory, tool loop, PRD.md and architecture.md for an AI coding agent | none |

Stages 1 to 6 build on each other. Always-on agents also uses stage 4. Stage 7 needs a working agent to debug, and its later deep dives use the four harness parts. Stage 8 uses everything before it, so do the sales agent first. The agent system designs (paper to code, incident remediation) are in [worked designs](../evals/worked-designs.md). They are good practice after stage 6.

The [learning path](../learning-tree.md#the-learning-path) says what to read before the deep dives that need extra background (group behaviour before governing groups, usability heuristics before AX).

## Where am I?

| If you can already... | Start at |
| --- | --- |
| Say what an agent is and name its parts | Stage 2 |
| Choose a loop for a task | Stage 4 |
| Explain how an agent survives a crash | Stage 5 |
| Pick a memory strategy | Stage 6 |
| Decide between one agent and many | Stage 7 |
| Name the six areas of a harness | Stage 8 |

## Also here

| Open | What it covers |
| --- | --- |
| [Stanford CS 329Z](./cs329z-agentic-systems-course.md) | A study map for engineering AI agents that spans every stage. Read it after stage 8 (it is in phase 3 of the learning progress checklist) |

## Jump to

**1. What an agent is**
- [What an agent is](./01-what-an-agent-is/01-what-is-an-agent.md#1-what-an-agent-is), [agentic protocols](./01-what-an-agent-is/01-what-is-an-agent.md#2-agentic-protocols)

**2. Decide**
- [The agency spectrum](./02-decide/01-when-to-use-an-agent.md#1-the-agency-spectrum), [where my use case fits](./02-decide/01-when-to-use-an-agent.md#2-where-does-my-use-case-fit), [work backwards](./02-decide/01-when-to-use-an-agent.md#3-the-work-backwards-method), [design patterns](./02-decide/01-when-to-use-an-agent.md#5-agent-design-patterns)

**3. One agent runs**
- [The four loops at a glance](./03-loops/01-agent-loops.md#the-four-loops-at-a-glance)
- [OTA](./03-loops/01-agent-loops.md#observe-think-act-ota-loop), [Ralph](./03-loops/01-agent-loops.md#ralph-loop), [OTA vs Ralph](./03-loops/01-agent-loops.md#ota-vs-ralph-how-to-choose), [ReAct](./03-loops/01-agent-loops.md#react-reason-and-act), [plan and execute](./03-loops/01-agent-loops.md#plan-and-execute)

**4. Keep it alive**
- [File system as context](./04-keep-it-alive/01-making-agents-robust.md#file-system-as-context)
- [Checkpoint and resume](./04-keep-it-alive/01-making-agents-robust.md#checkpoint-and-resume)
- [Human in the loop (HITL)](./04-keep-it-alive/01-making-agents-robust.md#human-in-the-loop-hitl)
- Deep dive: [goal drift in long-running agents](./04-keep-it-alive/02-goal-drift-in-long-running-agents.md), [the four drift patterns](./04-keep-it-alive/02-goal-drift-in-long-running-agents.md#the-four-drift-patterns)
- Deep dive: [durable execution](./04-keep-it-alive/03-durable-execution-for-agents.md), [why one long workflow is not enough](./04-keep-it-alive/03-durable-execution-for-agents.md#why-one-long-workflow-is-not-enough), [what a durable object is](./04-keep-it-alive/03-durable-execution-for-agents.md#what-a-durable-object-is)
- Deep dive: [what survives an aborted tool call](./04-keep-it-alive/04-what-survives-an-aborted-tool-call.md), [file vs pipe results](./04-keep-it-alive/04-what-survives-an-aborted-tool-call.md#experiment-2-three-writes-killed-at-different-points)

**5. Remember**
- [Memory types](./05-memory/01-agent-memory.md#memory-types)
- [Managing the context window](./05-memory/01-agent-memory.md#managing-the-context-window)
- [Compression, weighted retention and writing](./05-memory/01-agent-memory.md#memory-compression-weighted-retention-and-writing)
- [Evolving memory demo](./05-memory/01-agent-memory.md#evolving-memory-demo)
- Deep dives: [memory controls](./05-memory/02-memory-controls.md), [the three kinds of control](./05-memory/02-memory-controls.md#the-three-kinds-of-control); [memory vs cached context](./05-memory/03-memory-vs-cached-context.md), [the two things memory must do](./05-memory/03-memory-vs-cached-context.md#the-two-things-memory-must-do); [search is not learning](./05-memory/05-search-is-not-learning.md), [the learning pipeline](./05-memory/05-search-is-not-learning.md#how-the-learning-pipeline-works); [always-on agents](./05-memory/06-always-on-agents.md), [event inbox](./05-memory/06-always-on-agents.md#1-event-inbox), [timers](./05-memory/06-always-on-agents.md#2-timers); [sessions and conversation state](./05-memory/08-sessions-and-conversation-state.md), [where state can live](./05-memory/08-sessions-and-conversation-state.md#2-where-the-state-can-live); [user preferences](./05-memory/09-user-preferences-and-long-term-memory.md), [write path](./05-memory/09-user-preferences-and-long-term-memory.md#3-write-path-extract-dedupe-update)

**6. Several agents**
- [Multi-agent systems](./06-several-agents/01-multi-agent-systems.md#multi-agent-systems)
- [Orchestrator and specialist](./06-several-agents/01-multi-agent-systems.md#orchestrator-and-specialist-pattern)
- [Critic and refiner, mixture of agents, deadlock](./06-several-agents/01-multi-agent-systems.md#critic-and-refiner-mixture-of-agents-deadlock)
- Deep dive: [one agent vs many](./06-several-agents/02-one-agent-vs-many.md), [what they changed after measuring](./06-several-agents/02-one-agent-vs-many.md#what-they-changed-after-measuring)
- Deep dive: [swarms at scale](./06-several-agents/03-swarms-at-scale.md), [who talks to whom](./06-several-agents/03-swarms-at-scale.md#2-who-talks-to-whom), [verify with a different model](./06-several-agents/03-swarms-at-scale.md#4-verify-with-a-different-model)

**7. Look inside**
- [What a harness is](./07-harness/01-what-a-harness-is.md#1-what-a-harness-is), [the six areas](./07-harness/01-what-a-harness-is.md#3-the-six-areas), [debug by symptom](./07-harness/01-what-a-harness-is.md#4-debug-by-symptom), [seeing what it did](./07-harness/01-what-a-harness-is.md#5-seeing-what-the-harness-did)
- [Claude Code as a harness](./07-harness/02-claude-code.md), [running Claude Code unsupervised](./07-harness/04-claude-code-best-practices.md), [build an agent loop](./07-harness/06-build-an-agent-loop.md)
- Harness deep dives: [the harness tax](./07-harness/03-harness-cost.md), [loop engineering](./07-harness/05-loop-engineering.md), [programmatic tool calling](./07-harness/07-programmatic-tool-calling.md), [unhobbling harnesses](./07-harness/08-unhobbling-harnesses.md)
- Deep dives: [orchestrator pattern](./07-harness/10-orchestrator-pattern.md), [the three roles](./07-harness/10-orchestrator-pattern.md#the-three-roles); [sharing context with subagents](./07-harness/11-sharing-context-with-subagents.md), [how PolyAct handles context](./07-harness/11-sharing-context-with-subagents.md#how-polyact-handles-context); [production agent primitives](./07-harness/12-production-agent-primitives.md), [the grid](./07-harness/12-production-agent-primitives.md#the-grid)

**8. Build it**
- [Discovery](./08-build/01-applied-project-sales-agent.md#1-discovery-finding-the-problem), [two-layer check](./08-build/01-applied-project-sales-agent.md#2-the-two-layer-check-before-you-build), [Redis memory per lead](./08-build/01-applied-project-sales-agent.md#5-memory-one-thread-per-lead)
- [Two mindsets](./08-build/02-applied-project-recovery-agent.md#1-two-mindsets), [PRD.md](./08-build/02-applied-project-recovery-agent.md#2-prdmd-for-an-ai-coding-agent), [architecture.md](./08-build/02-applied-project-recovery-agent.md#3-architecturemd)

**Quick Q&A:** [what an agent is](./01-what-an-agent-is/01-what-is-an-agent.md#quick-qa), [when to use](./02-decide/01-when-to-use-an-agent.md#quick-qa), [loops](./03-loops/01-agent-loops.md#quick-qa), [robust](./04-keep-it-alive/01-making-agents-robust.md#quick-qa), [goal drift](./04-keep-it-alive/02-goal-drift-in-long-running-agents.md#quick-qa), [durable execution](./04-keep-it-alive/03-durable-execution-for-agents.md#quick-qa), [aborted tool call](./04-keep-it-alive/04-what-survives-an-aborted-tool-call.md#quick-qa), [memory](./05-memory/01-agent-memory.md#quick-qa), [memory controls](./05-memory/02-memory-controls.md#quick-qa), [memory vs cached context](./05-memory/03-memory-vs-cached-context.md#quick-qa), [search is not learning](./05-memory/05-search-is-not-learning.md#quick-qa), [always-on](./05-memory/06-always-on-agents.md#quick-qa), [several agents](./06-several-agents/01-multi-agent-systems.md#quick-qa), [one vs many](./06-several-agents/02-one-agent-vs-many.md#quick-qa), [swarms](./06-several-agents/03-swarms-at-scale.md#quick-qa), [harness](./07-harness/01-what-a-harness-is.md#quick-qa), [Claude Code](./07-harness/02-claude-code.md#quick-qa), [unsupervised](./07-harness/04-claude-code-best-practices.md#quick-qa), [build a loop](./07-harness/06-build-an-agent-loop.md#quick-qa), [orchestrator pattern](./07-harness/10-orchestrator-pattern.md#quick-qa), [sharing context](./07-harness/11-sharing-context-with-subagents.md#quick-qa), [primitives](./07-harness/12-production-agent-primitives.md#quick-qa), [sales agent](./08-build/01-applied-project-sales-agent.md#quick-qa), [recovery agent](./08-build/02-applied-project-recovery-agent.md#quick-qa)

## Check yourself

Answer from memory, then open the notes.

1. What are an agent's three parts, and what do AG-UI, A2A and MCP each connect?
2. How do you decide whether a use case needs an agent, and which level of the spectrum fits?
3. What is the observe, think, act loop, and when do you add a Ralph loop around it?
4. What is the difference between ReAct and plan and execute?
5. How do you make an agent survive a crash, and what must be idempotent?
6. What are the main types of agent memory, and how do eviction, summarization and external storage differ?
7. What does an orchestrator do, and how do you stop two agents from deadlocking?
8. What is a harness, what are its six areas, and how does a trace differ from a span?
9. What stops an agent loop, and when are several agents overkill?
10. For a new project, what do you test first, and what goes in the PRD?

## Related

- [Frameworks](../frameworks/): LangChain, LangGraph and others that run these loops
- [AgentCore](../cloud/amazon-bedrock/): where agents run on AWS
- [Observability](../observability/): seeing what an agent did

---

[Up one level](../README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
