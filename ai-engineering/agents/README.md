# Agents

What an agent is, how it runs, how it stays safe, how it remembers, how several work together, and how to build one. Eight stages, one main note each, with deep dives after some of them. Read them in this order.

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

| Stage | Open | What it covers |
| --- | --- | --- |
| 1. What an agent is | [What an agent is](./what-is-an-agent.md) | The three parts (model, framework, protocols), AG-UI, A2A and MCP |
| 2. Decide | [When to use an agent](./when-to-use-an-agent.md) | The agency spectrum, where your use case fits, working backwards, the design process, design patterns |
| 3. One agent runs | [Agent loops](./agent-loops.md) | OTA, Ralph, ReAct, plan and execute, and how to choose |
| 4. Keep it alive | [Making agents robust](./making-agents-robust.md) | File system as context, checkpoint and resume, idempotency, human in the loop. Deep dives: [goal drift](./goal-drift-in-long-running-agents.md) for agents that run for weeks, [durable execution](./durable-execution-for-agents.md) for an agent that lives for months with one short checkpointed workflow per turn |
| 5. Remember | [Agent memory](./agent-memory.md) | Memory types, eviction, summarization, external storage, writing and decaying memory. Deep dives: [memory controls](./memory-controls.md) (does "forget that" work), [memory vs cached context](./memory-vs-cached-context.md) (is a memory layer worth it), [search is not learning](./search-is-not-learning.md) (notes from graded runs), [always-on agents](./always-on-agents.md) (inbox, timers, memory, permissions, outbox) |
| 6. Several agents | [Several agents](./multi-agent-systems.md) | When to split, orchestrator and specialist, critic, mixture of agents, deadlock. Deep dives: [one agent vs many](./one-agent-vs-many.md) (a real nine-to-one merge), [swarms at scale](./swarms-at-scale.md) for hundreds of agents |
| 7. Look inside | [Harness engineering](./harness-engineering/) | What surrounds the model, the six areas, debug by symptom, Claude Code, running it unsupervised, build a loop (four parts), plus four harness deep dives in that folder. Deep dives here: [orchestrator pattern](./orchestrator-pattern.md) and [sharing context with subagents](./sharing-context-with-subagents.md) (several coding agents), [production agent primitives](./production-agent-primitives.md) (infrastructure, chokepoint and identity per part) |
| 8. Build it | [Sales agent](./applied-project-sales-agent.md), [recovery agent](./applied-project-recovery-agent.md) | Discovery, tools, Redis memory, tool loop. PRD.md and architecture.md for an AI coding agent |

Stages 1 to 6 build on each other. Read each stage's deep dives after its main note. Always-on agents also uses stage 4, and the stage 7 deep dives use the harness notes. Stage 7 needs a working agent to debug. Stage 8 uses everything before it, so do the sales agent first. The agent system designs (paper to code, incident remediation) are in [worked designs](../evals/worked-designs.md). They are good practice after stage 6.

## Where am I?

| If you can already... | Start at |
| --- | --- |
| Say what an agent is and name its parts | Stage 2 |
| Choose a loop for a task | Stage 4 |
| Explain how an agent survives a crash | Stage 5 |
| Pick a memory strategy | Stage 6 |
| Decide between one agent and many | Stage 7 |
| Name the six areas of a harness | Stage 8 |

## More notes

In learning order. The [prerequisites tree](../prerequisites-tree.md) says what to read before each.

| Open | What it covers |
| --- | --- |
| [Group behaviour of agents](./group-behaviour-of-agents.md) | Why sensible agents fail together, and the ideas used to fix it |
| [Designing tools for agents (AX)](./llm-first-interfaces.md) | 16 heuristics for software whose user is an LLM |
| [Governing groups of agents](./multi-agent-governance.md) | Five collective failures and the fixes that worked |
| [Stanford CS 329Z](./cs329z-agentic-systems-course.md) | A study map for engineering AI agents |
| [Persistent agent patterns](./persistent-agent-patterns.md) | Watch mode, goal files, shared skills, heartbeat, nightly memory merge and async subagents for agents that run for days |
| [Eggshell: memory as a cache](./eggshell-memory-as-a-cache.md) | Agent memory that keeps exact evidence pinned to file hashes and stops reusing it when a file changes; about 70% fewer tokens in the author's Codex benchmark |

## Jump to

**1. What an agent is**
- [What an agent is](./what-is-an-agent.md#1-what-an-agent-is), [agentic protocols](./what-is-an-agent.md#2-agentic-protocols)

**2. Decide**
- [The agency spectrum](./when-to-use-an-agent.md#1-the-agency-spectrum), [where my use case fits](./when-to-use-an-agent.md#2-where-does-my-use-case-fit), [work backwards](./when-to-use-an-agent.md#3-the-work-backwards-method), [design patterns](./when-to-use-an-agent.md#5-agent-design-patterns)

**3. One agent runs**
- [The four loops at a glance](./agent-loops.md#the-four-loops-at-a-glance)
- [OTA](./agent-loops.md#observe-think-act-ota-loop), [Ralph](./agent-loops.md#ralph-loop), [OTA vs Ralph](./agent-loops.md#ota-vs-ralph-how-to-choose), [ReAct](./agent-loops.md#react-reason-and-act), [plan and execute](./agent-loops.md#plan-and-execute)

**4. Keep it alive**
- [File system as context](./making-agents-robust.md#file-system-as-context)
- [Checkpoint and resume](./making-agents-robust.md#checkpoint-and-resume)
- [Human in the loop (HITL)](./making-agents-robust.md#human-in-the-loop-hitl)
- Deep dive: [goal drift in long-running agents](./goal-drift-in-long-running-agents.md), [the four drift patterns](./goal-drift-in-long-running-agents.md#the-four-drift-patterns)
- Deep dive: [durable execution](./durable-execution-for-agents.md), [why one long workflow is not enough](./durable-execution-for-agents.md#why-one-long-workflow-is-not-enough), [what a durable object is](./durable-execution-for-agents.md#what-a-durable-object-is)

**5. Remember**
- [Memory types](./agent-memory.md#memory-types)
- [Managing the context window](./agent-memory.md#managing-the-context-window)
- [Compression, weighted retention and writing](./agent-memory.md#memory-compression-weighted-retention-and-writing)
- [Evolving memory demo](./agent-memory.md#evolving-memory-demo)
- Deep dives: [memory controls](./memory-controls.md), [the three kinds of control](./memory-controls.md#the-three-kinds-of-control); [memory vs cached context](./memory-vs-cached-context.md), [the two things memory must do](./memory-vs-cached-context.md#the-two-things-memory-must-do); [search is not learning](./search-is-not-learning.md), [the learning pipeline](./search-is-not-learning.md#how-the-learning-pipeline-works); [always-on agents](./always-on-agents.md), [event inbox](./always-on-agents.md#1-event-inbox), [timers](./always-on-agents.md#2-timers)

**6. Several agents**
- [Multi-agent systems](./multi-agent-systems.md#multi-agent-systems)
- [Orchestrator and specialist](./multi-agent-systems.md#orchestrator-and-specialist-pattern)
- [Critic and refiner, mixture of agents, deadlock](./multi-agent-systems.md#critic-and-refiner-mixture-of-agents-deadlock)
- Deep dive: [one agent vs many](./one-agent-vs-many.md), [what they changed after measuring](./one-agent-vs-many.md#what-they-changed-after-measuring)
- Deep dive: [swarms at scale](./swarms-at-scale.md), [who talks to whom](./swarms-at-scale.md#2-who-talks-to-whom), [verify with a different model](./swarms-at-scale.md#4-verify-with-a-different-model)

**7. Look inside**
- [What a harness is](./harness-engineering/notes.md#1-what-a-harness-is), [the six areas](./harness-engineering/notes.md#3-the-six-areas), [debug by symptom](./harness-engineering/notes.md#4-debug-by-symptom), [seeing what it did](./harness-engineering/notes.md#5-seeing-what-the-harness-did)
- [Claude Code as a harness](./harness-engineering/claude-code.md), [running Claude Code unsupervised](./harness-engineering/claude-code-best-practices.md), [build an agent loop](./harness-engineering/build-an-agent-loop.md)
- Harness deep dives: [the harness tax](./harness-engineering/harness-cost.md), [loop engineering](./harness-engineering/loop-engineering.md), [programmatic tool calling](./harness-engineering/programmatic-tool-calling.md), [unhobbling harnesses](./harness-engineering/unhobbling-harnesses.md)
- Deep dives: [orchestrator pattern](./orchestrator-pattern.md), [the three roles](./orchestrator-pattern.md#the-three-roles); [sharing context with subagents](./sharing-context-with-subagents.md), [how PolyAct handles context](./sharing-context-with-subagents.md#how-polyact-handles-context); [production agent primitives](./production-agent-primitives.md), [the grid](./production-agent-primitives.md#the-grid)

**8. Build it**
- [Discovery](./applied-project-sales-agent.md#1-discovery-finding-the-problem), [two-layer check](./applied-project-sales-agent.md#2-the-two-layer-check-before-you-build), [Redis memory per lead](./applied-project-sales-agent.md#5-memory-one-thread-per-lead)
- [Two mindsets](./applied-project-recovery-agent.md#1-two-mindsets), [PRD.md](./applied-project-recovery-agent.md#2-prdmd-for-an-ai-coding-agent), [architecture.md](./applied-project-recovery-agent.md#3-architecturemd)

**Quick Q&A:** [what an agent is](./what-is-an-agent.md#quick-qa), [when to use](./when-to-use-an-agent.md#quick-qa), [loops](./agent-loops.md#quick-qa), [robust](./making-agents-robust.md#quick-qa), [goal drift](./goal-drift-in-long-running-agents.md#quick-qa), [durable execution](./durable-execution-for-agents.md#quick-qa), [memory](./agent-memory.md#quick-qa), [memory controls](./memory-controls.md#quick-qa), [memory vs cached context](./memory-vs-cached-context.md#quick-qa), [search is not learning](./search-is-not-learning.md#quick-qa), [always-on](./always-on-agents.md#quick-qa), [several agents](./multi-agent-systems.md#quick-qa), [one vs many](./one-agent-vs-many.md#quick-qa), [swarms](./swarms-at-scale.md#quick-qa), [harness](./harness-engineering/notes.md#quick-qa), [Claude Code](./harness-engineering/claude-code.md#quick-qa), [unsupervised](./harness-engineering/claude-code-best-practices.md#quick-qa), [build a loop](./harness-engineering/build-an-agent-loop.md#quick-qa), [orchestrator pattern](./orchestrator-pattern.md#quick-qa), [sharing context](./sharing-context-with-subagents.md#quick-qa), [primitives](./production-agent-primitives.md#quick-qa), [sales agent](./applied-project-sales-agent.md#quick-qa), [recovery agent](./applied-project-recovery-agent.md#quick-qa)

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
