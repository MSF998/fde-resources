# Harness Engineering

The system around the model. This is stage 7 of the agents flow. The files are numbered in reading order: the four parts of the flow, the harness deep dives between them, then four deep dives that build on the harness.

**You are here:** stage 7 of 8 in the [agents flow](../README.md#the-flow). Before this: [several agents](../06-several-agents/01-multi-agent-systems.md). Next: [build it, stage 8](../08-build/01-applied-project-sales-agent.md).

## The flow

```mermaid
flowchart LR
    H1["1. What a harness is: six areas, debug by symptom, traces"] --> H2["2. Claude Code as a harness"]
    H2 --> H3["3. Running Claude Code unsupervised"]
    H3 --> H4["4. Build an agent loop: tools, several agents"]
```

| Part | Question it answers | Open | Done when you can |
| --- | --- | --- | --- |
| 1. What a harness is | What surrounds the model, and how do I find what failed? | [Harness engineering](./01-what-a-harness-is.md) | Name the six areas, match a symptom to an area, and tell a trace from a span |
| 2. A real harness | What are the working parts of Claude Code? | [Claude Code as a harness](./02-claude-code.md) | Say what a hook, a skill, CLAUDE.md and a sub-agent each do |
| 3. Run it unsupervised | What keeps a long session safe and the code good when I stop watching? | [Running Claude Code unsupervised](./04-claude-code-best-practices.md) | Say what steers, approves, blocks and checks, and why exit code 2 matters in a Stop hook |
| 4. Build one | What is the smallest agent loop, and how do I add agents? | [Build an agent loop](./06-build-an-agent-loop.md) | Write the loop with a step cap, pick the tools, and choose sequential or parallel agents |

### Deep dives

Read each after the part it builds on.

| After part | Open | What it covers |
| --- | --- | --- |
| 2 | [The harness tax](./03-harness-cost.md) | Eight models in three harnesses: the harness barely moves success but moves cost a lot |
| 2 | [Harnesses that break prompt caching](./13-harnesses-breaking-prompt-caching.md) | UT Austin's HOpt found 11 silent cache-breaking issues in four harnesses, worth 5.8% to 80.3% of cost. Read after [API pricing](../../cost/02-api-pricing-and-discounts.md) |
| 3 | [Loop engineering](./05-loop-engineering.md) | Nine principles for several loops that ship work on their own: backpressure, one owner per output, a kill switch |
| 4 | [Programmatic tool calling](./07-programmatic-tool-calling.md) | The model writes a short program that calls tools, instead of one call and wait at a time |
| 4 | [Unhobbling harnesses](./08-unhobbling-harnesses.md) | Removing structure the model no longer needs as models improve |
| 4 | [Bash as a coding agent's only tool](./15-bash-only-coding-agents.md) | 240 runs: bash-only agents passed every task with 20% to 38% fewer input tokens than agents given read, write and edit tools. How to test your own tool list |
| 4 | [Designing tools for agents (AX)](./09-llm-first-interfaces.md) | 16 heuristics for software whose user is an LLM. Read [usability heuristics](../../tools-and-mcp/usability-heuristics.md) first |
| 4 | [Orchestrator pattern](./10-orchestrator-pattern.md) | One coordinating session, sub-orchestrators and workers for several coding agents |
| 4 | [Sharing context with subagents](./11-sharing-context-with-subagents.md) | Give a subagent the original request, not a one-line summary |
| 4 | [Production agent primitives](./12-production-agent-primitives.md) | Infrastructure, chokepoint and identity for each part of an agent |
| 4 | [Taking an agent to production](./14-taking-an-agent-to-production.md) | LangChain's seven questions before you serve an agent: queue and workers, checkpoints, one run per conversation, split memory, a tool gateway for credentials, sandboxes, tracing and evals |

## Jump to

**Part 1: [Harness engineering](./01-what-a-harness-is.md)**
- [What a harness is](./01-what-a-harness-is.md#1-what-a-harness-is), [why a bare model is not enough](./01-what-a-harness-is.md#2-why-a-bare-model-is-not-enough), [the six areas](./01-what-a-harness-is.md#3-the-six-areas)
- [Debug by symptom](./01-what-a-harness-is.md#4-debug-by-symptom), [seeing what the harness did](./01-what-a-harness-is.md#5-seeing-what-the-harness-did)

**Part 2: [Claude Code as a harness](./02-claude-code.md)**
- [The parts and the flow](./02-claude-code.md#1-the-parts-and-the-flow), [context](./02-claude-code.md#2-context-prompt-claudemd-skills), [tools, MCP, hooks, permissions](./02-claude-code.md#3-tools-mcp-hooks-permissions)
- [The loop](./02-claude-code.md#4-orchestration-the-loop), [sub-agents](./02-claude-code.md#5-sub-agents), [hands-on runs](./02-claude-code.md#6-hands-on-runs), [a fast-moving target](./02-claude-code.md#7-a-fast-moving-target)

**Part 3: [Running Claude Code unsupervised](./04-claude-code-best-practices.md)**
- [Prompt to setup](./04-claude-code-best-practices.md#1-the-shift-prompt-to-setup), [steering](./04-claude-code-best-practices.md#2-steering-remove-instructions), [approving](./04-claude-code-best-practices.md#3-approving-auto-mode-deny-rules-sandbox-cloud)
- [Checking](./04-claude-code-best-practices.md#4-checking-pass-or-fail-not-looks-done), [orchestrating](./04-claude-code-best-practices.md#5-orchestrating-one-session-starts-the-others), [applying it as an FDE](./04-claude-code-best-practices.md#6-applying-it-as-an-fde)

**Part 4: [Build an agent loop](./06-build-an-agent-loop.md)**
- [Why build your own](./06-build-an-agent-loop.md#1-why-build-your-own), [one tool](./06-build-an-agent-loop.md#2-one-tool-hard-coded), [the loop](./06-build-an-agent-loop.md#3-the-loop)
- [General tools](./06-build-an-agent-loop.md#4-general-tools), [several agents](./06-build-an-agent-loop.md#5-several-agents), [traces and model changes](./06-build-an-agent-loop.md#6-traces-and-model-changes)

**Deep dives after part 4**
- [Designing tools for agents (AX)](./09-llm-first-interfaces.md), [orchestrator pattern](./10-orchestrator-pattern.md#the-three-roles), [sharing context with subagents](./11-sharing-context-with-subagents.md#how-polyact-handles-context), [production agent primitives](./12-production-agent-primitives.md#the-grid)

**Quick Q&A:** [part 1](./01-what-a-harness-is.md#quick-qa), [part 2](./02-claude-code.md#quick-qa), [part 3](./04-claude-code-best-practices.md#quick-qa), [part 4](./06-build-an-agent-loop.md#quick-qa), [harness tax](./03-harness-cost.md#quick-qa), [prompt caching](./13-harnesses-breaking-prompt-caching.md#quick-qa), [loop engineering](./05-loop-engineering.md#quick-qa), [programmatic tool calling](./07-programmatic-tool-calling.md#quick-qa), [unhobbling](./08-unhobbling-harnesses.md#quick-qa), [orchestrator pattern](./10-orchestrator-pattern.md#quick-qa), [sharing context](./11-sharing-context-with-subagents.md#quick-qa), [primitives](./12-production-agent-primitives.md#quick-qa), [to production](./14-taking-an-agent-to-production.md#quick-qa) · **Also:** [Resources](./resources.md) (AgentCore harness documentation)

## Check yourself

Answer from memory, then open the notes.

1. What is an agent in terms of model and harness, and what are the six areas of a harness?
2. Why does a chat app seem to remember, and what does the model do on its own between two calls?
3. A bot gives different quality on identical input, and another asks for things it knew yesterday. Which area do you check for each?
4. What is a hook, and why use one for a guardrail rather than a prompt?
5. How do a skill and CLAUDE.md differ, and what is a sub-agent's context window?
6. Where do permission and hook checks sit in the loop, and who runs the tool the model asks for?
7. Who steers, approves, says no and checks once you stop watching a Claude Code session, and why can't a CLAUDE.md rule be the last line of defence?
8. Why does a Stop hook exit 2, not 1, when the tests fail?
9. What stops an agent loop, and what do you do with a tool error?
10. When do you run agents in parallel, and when is several agents overkill?
11. How do a trace and a span differ, and how do you safely move to a cheaper model?

---

[Up one level](../README.md) · [Home](../../../README.md)
