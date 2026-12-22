# When to use an agent: spectrum, fit and design patterns

**Source:** FDE course, technical session 14

**You are here:** stage 2 of 8 in the [agents flow](../README.md#the-flow). Before this: [what an agent is](../01-what-an-agent-is/01-what-is-an-agent.md). Next: [agent loops](../03-loops/01-agent-loops.md), how one agent runs.

**Read first:** [What an agent is](../01-what-an-agent-is/01-what-is-an-agent.md). See the [learning path](../../learning-tree.md#the-learning-path).

*Question this note answers: does my use case need an agent at all, and if so, which pattern?*

```mermaid
flowchart LR
    A["1. The agency spectrum"] --> B["2. Where does my use case fit?"]
    B --> C["3. Work backwards"]
    C --> D["4. Design process"]
    D --> E["5. Design patterns"]
```

## 1. The agency spectrum

Not every automation needs an agent. Systems range from rigid scripts to fully autonomous agents, and you should pick the lowest level that does the job.

| Level | What it does | Human oversight |
| --- | --- | --- |
| **Rule-based RPA** | Follows fixed rules | More oversight needed |
| **Generative AI assistant** | Achieves a specific, predefined goal and understands natural language | |
| **Goal-driven AI agent** | Works towards a high-level objective and adapts to context | |
| **Fully autonomous agentic system** | Sets and executes its own goals independently | Minimal oversight |

The source gave oversight only for the first and last levels, so the middle cells are empty.

## 2. Where does my use case fit?

Ask four questions to find the level:

| Question | How it points |
| --- | --- |
| **How predictable is the problem?** | Highly structured: RPA should be enough. Open-ended: you need higher agency |
| **How much human oversight can I provide?** | The source said low oversight means higher agency. My reading: the less a human can check, the more the system must act alone, so the more guardrails you need |
| **How complex is it?** | More complex tasks need more reasoning and tools |
| **How much adaptation is needed?** | The more the situation changes, the more agency you need |

## 3. The work-backwards method

Start from what the use case must do, and work back to the design. It identifies the primary functions of a use case. Check these dimensions:

| Dimension | Question | What it suggests |
| --- | --- | --- |
| **Steps** | Can the task be completed in steps? | Yes: a **workflow** |
| **Open-endedness** | Is it open-ended, with dynamic decisions? | Yes: **multi-agent** |
| **Budget** | How much can each run cost? | Limits tokens, calls and agents |
| **Latency and performance** | Can the use case tolerate delay, or does it need fast answers? | Fast answers rule out long loops |
| **Risk** | Are the decisions high stakes? | Add a **human in the loop** for human judgement. See [HITL](../04-keep-it-alive/01-making-agents-robust.md#human-in-the-loop-hitl) |

## 4. The design process

1. **Define the requirements.**
2. **Review the common agent design patterns** (section 5).
3. **Select a pattern.**
4. **Improve** it, using evals.

## 5. Agent design patterns

### Single agent

One LLM with access to tools and a system prompt. The system prompt holds the **persona**, the **guardrails** and the **reasoning process**.

- Do not add too many tools.
- Keep the agent's tasks specific.

### Multi-agent patterns

| Pattern | How it works | Use when | Watch out |
| --- | --- | --- | --- |
| **Workflow (sequential)** | A sequential agent calls sub-agents in order, and each agent's output is the next one's input | A highly structured, repeatable process | Not flexible, less adaptable |
| **Parallel** | Agents work at the same time and their outputs are synthesised into a final response | Concurrent tasks | Higher token consumption |
| **Loop** | Agents call each other in a loop until a termination condition is met | Work that needs repeated passes | You must set a termination condition |
| **Review and critique** | A generator creates, a critic sub-agent reviews it and passes feedback back, in a loop agent | You want a dedicated verification step | More tokens and time |

```mermaid
flowchart TD
    A{Does the task follow fixed steps every time?} -->|Yes| W[Workflow, sequential]
    A -->|No| B{Are the sub-tasks independent?}
    B -->|Yes| P[Parallel, then synthesise]
    B -->|No| C{Does the output need checking?}
    C -->|Yes| R[Review and critique]
    C -->|No, it needs repeated passes| L[Loop with a termination condition]
```

The chooser diagram is my summary of the table. It is a starting point, not a rule.

For how these play out in practice (orchestrator and specialist, critic and refiner, mixture of agents, deadlock), see [several agents](../06-several-agents/01-multi-agent-systems.md). Critic and refiner is the same idea as review and critique.

**Interview line:** "I start from the use case: how predictable it is, how much oversight I can give, and the cost, latency and risk. I pick the least agency that works, a single agent first, and add a workflow, parallel or review pattern only when the task needs it."

## Next

**Next: [stage 3, agent loops](../03-loops/01-agent-loops.md).** You have decided you need an agent. The next note shows what runs inside one.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| How do you decide if you need an agent? | Ask how predictable the problem is, how much oversight you can give, how complex it is and how much adaptation it needs. Structured problems may only need RPA |
| What is the work-backwards method? | Start from what the use case must do and check steps, open-endedness, budget, latency and risk |
| When do you add a human in the loop? | For high-stakes decisions that need human judgement |
| Workflow vs parallel pattern? | Workflow is sequential, each output feeds the next. Parallel runs agents at once and synthesises, at higher token cost |
| What is the review and critique pattern? | A generator creates, a critic reviews and sends feedback, until the output passes. It adds a verification step |
| Single agent or multi-agent? | Start with a single agent. Go multi-agent for structured repeatable flows or open-ended work with dynamic decisions |

## Notes

- **Restructured** from a nested outline into tables, a design-process list and two diagrams. The session's points are all kept. I fixed two typos ("independantly", "parallely").
- **Added by me:** the stage line, the four-question table's "how it points" column, the "use when" and "watch out" entries for the loop and review rows, the chooser diagram, the interview line and the Q&A.
- **My reading, flagged:** "low human oversight = higher agency" is explained in section 2 as a trade-off and not a recommendation.
- **Gap:** the source did not say what the middle two spectrum levels need in terms of oversight, so I left those cells empty.

---

[Agents](../README.md) · [Home](../../../README.md)
