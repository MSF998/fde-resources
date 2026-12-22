# Several agents: orchestrators, critics and deadlock

**Source:** Applied AI cohort, session 4 (part 2)

**You are here:** stage 6 of 8 in the [agents flow](../README.md#the-flow). Before this: [agent memory](../05-memory/01-agent-memory.md). Next: [harness engineering](../07-harness/).

*Question this note answers: when is one agent not enough, and how do agents work together without going wrong?*

```mermaid
flowchart LR
    A[Why several agents] --> B[Orchestrator and specialist]
    B --> C[Critic and refiner]
    B --> D[Mixture of agents]
    B --> E[Deadlock]
```

The pattern names (workflow, parallel, loop, review and critique) came in stage 2, and the protocols agents use to talk (A2A, AG-UI, MCP) in stage 1.

## Multi-agent systems

Treat agents like microservices: each has one job, its own tools, context, and even its own model. The cost is complexity, tokens and a handoff problem.

- **Use multi-agent when** the task splits into independent parallel sub-tasks, different models suit different parts (planning on Opus, execution on Sonnet, multilingual on another), you want tool isolation (a metrics agent has no log tools) or clear responsibilities (refund, shipping, Go reviewer, Java reviewer).
- **Agents vs skills:** skills inside one agent work if the agents share tools. Use separate agents when you need role-based access control or isolation. Skills need an agent SDK that runs the loop for you.
- **Handoff** is not a tool call to an external system. The orchestrator starts a sub-agent that runs its own agentic loop (a Python subprocess, a goroutine, or a separate worker) and returns only its final output. The orchestrator should not peek at the sub-agent's internals.

**Interview line:** "I split into agents for parallelism, specialization or tool isolation, and I treat each as a microservice that returns one final result."

## Orchestrator and specialist pattern

An orchestrator plans and splits the task, hands sub-tasks to specialist agents, collects their outputs into its own context, and decides what next. Examples: ticket triage (payment agent, refund agent) and incident triage (metrics, logs and code agents run in parallel).

**Demo (deep research on why Pluto stopped being a planet):**

- A planner agent returns a Pydantic schema: 2 to 3 sub-tasks, each with a title, description and agent type (web search or self-knowledge), complementary and non-overlapping.
- Each sub-task runs through the same function with different system instructions. asyncio.gather runs them in parallel (scatter and gather, like WaitGroup.wait or joining threads).
- A critic agent reviews the reports for gaps and conflicts, then a synthesizer writes the final report.

**Across machines:** write sub-tasks to a shared database and have workers poll for tasks, or use a durable engine (Temporal, Airflow DAGs, n8n, Agno, DBOS). A2A handoff was not yet mature (buggy, hype died down). Waiting for all sub-tasks should be a plain polling loop in code, not an LLM tool call that burns tokens.

**Deterministic vs agentic orchestration:** use the LLM for intelligence, not orchestration. If you know the flow, code it in a workflow engine. A flow that is deterministic (identify the language, then pick one of a fixed set of agents) is fine, but an agent that spawns 10 or 1,000 others has no predictable SLO. Start with skills and an agent SDK in the MVP, then convert stable parts to deterministic workflows when cost and scale demand it. Agent SDK runs can be much slower and costlier.

**Interview line:** "An orchestrator emits a structured plan, sub-agents run in parallel with their own contexts, and I gather results. If the flow is known I put it in a workflow engine, not in an LLM loop."

## Critic and refiner, mixture of agents, deadlock

- **Critic and refiner:** one agent critiques the output (factual accuracy via web search, format, query performance), another fixes it. Each can be a full loop. Use where correctness matters more than speed, since it costs tokens and time. The same idea as the fact-checking system from session 1. People tend to ignore AI code review comments if the critic does not add value.
- **Mixture of agents:** run the same task on several agents or models (for example three deep-research agents), then a synthesizer merges the best parts. Expensive. Evals tell you whether it is worth it.
- **Deadlock:** agent A hands off to B and B hands back to A forever. Example: the refund agent says "if damaged, confirm fault with shipping", and the shipping agent says "if refund requested, confirm approval with refund agent first". Different teams own each prompt. Fixes: cap iterations, set convergence criteria (block a third repeat, or default to a decision), or run a supervisor that polls the delegation table and detects cycles deterministically or by asking an LLM. Make prompts unambiguous.

**Interview line:** "I cap every loop and add cycle detection or a supervisor for any agents that can delegate to each other, and use critic loops only where correctness justifies the cost."

## Cost, handoffs and other failures

**What it costs.** Anthropic reports that an agent typically uses about **4 times** the tokens of a chat, and a multi-agent system about **15 times**. The task has to be valuable enough to pay for that.

**What goes into a handoff.** Each sub-agent needs:

- an **objective**
- an **output format**
- guidance on which **tools and sources** to use
- clear **task boundaries**, so two sub-agents do not repeat the same work

**When not to split.** Anthropic says work where all agents need the same context, or with many dependencies between agents, is a poor fit today. Cognition argues the same point with two principles: share context (full agent traces, not single messages), and remember that actions carry implicit decisions, so two agents that decide separately can conflict.

**How else they fail.** A Berkeley study (MAST) found 14 failure modes in three groups. The examples are mine:

| Group | Example |
| --- | --- |
| System design issues | A role or stop condition is vague |
| Inter-agent misalignment | One agent ignores or misreads what another sent |
| Task verification | Nobody checks the final result properly |

**A sub-agent fails or times out.** Set a timeout, retry a limited number of times, resume from a checkpoint, and if you continue with partial results, say so in the answer.

**Testing and tracing.** Start evaluating early with a small set of cases. Test each agent alone and then the whole system, judge the end result, and trace every handoff so you can see why a run failed.

**Interview line:** "I avoid splitting when agents would need the same context. When I do split, every handoff has an objective, an output format, tools and boundaries, and I trace and evaluate the whole system."

**Going further:** [swarms at scale](./03-swarms-at-scale.md) covers what breaks with hundreds of agents (state in chat, self-grading, broadcast chatter) and the runtime design that fixes it.

**Next: [stage 7, harness engineering](../07-harness/).** It covers the system around all of this.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Why multi-agent? | Parallelism, specialization, tool isolation and ownership. Like microservices |
| Agents vs skills? | Skills within one agent if tools are shared. Agents when you need isolation or access control |
| How do agents hand off across machines? | Shared state in a database with polling workers, or Temporal, Airflow or n8n. A2A is immature |
| LLM orchestration or a workflow engine? | The LLM for intelligence, the engine for orchestration when the flow is known, for predictability and cost |
| What is a deadlock in agents and how do you fix it? | Agents delegate to each other forever. Cap iterations, convergence rules, or a supervisor with cycle detection |
| When use critic and refiner or mixture of agents? | When correctness justifies the extra tokens and latency, and evals show a gain |
| When should you not use several agents? | When they need the same context or depend heavily on each other |
| How much more does multi-agent cost? | Anthropic reports about 15 times the tokens of a chat, against 4 times for an agent |
| What does a sub-agent need in a handoff? | Objective, output format, tools and sources, and task boundaries |

## Notes

- **Split out** of the old "Session 4: memory and multi-agent" note. This is the second half. Headings keep their names.
- **Moved out:** the incident auto-remediation design lives in the worked designs note, which is not part of this flow.
- **Added by me:** the diagram above and the pointers to agentic patterns and protocols.
- **Added from the web, not the session:** "Cost, handoffs and other failures" and the last three Q&A rows. The MAST examples, the timeout and partial-result advice and the interview line are my suggestions. Sources, read on 2026-12-19: [Anthropic's multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system), [Cognition, Don't Build Multi-Agents](https://cognition.com/blog/dont-build-multi-agents), [MAST paper](https://arxiv.org/abs/2503.13657). The Anthropic and Cognition posts date from June 2025.
- **Gap:** the A2A handoff was called immature in the session. I did not check the current state of the protocol.

---

[Agents](../README.md) · [Home](../../../README.md) · [Tree](../../learning-tree.md)
