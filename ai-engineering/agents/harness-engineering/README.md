# Harness Engineering

The system around the model. The notes are one flow, so read them in this order.

**You are here:** stage 7 of 8 in the [agents flow](../README.md#the-flow). Before this: [several agents](../multi-agent-systems.md). Next: [build it, stage 8](../applied-project-sales-agent.md).

## The flow

```mermaid
flowchart LR
    H1["1. What a harness is: six areas, debug by symptom, traces"] --> H2["2. Claude Code as a harness"]
    H2 --> H3["3. Running Claude Code unsupervised"]
    H3 --> H4["4. Build an agent loop: tools, several agents"]
```

| Part | Question it answers | Open | Done when you can |
| --- | --- | --- | --- |
| 1. What a harness is | What surrounds the model, and how do I find what failed? | [Harness engineering](./notes.md) | Name the six areas, match a symptom to an area, and tell a trace from a span |
| 2. A real harness | What are the working parts of Claude Code? | [Claude Code as a harness](./claude-code.md) | Say what a hook, a skill, CLAUDE.md and a sub-agent each do |
| 3. Run it unsupervised | What keeps a long session safe and the code good when I stop watching? | [Running Claude Code unsupervised](./claude-code-best-practices.md) | Say what steers, approves, blocks and checks, and why exit code 2 matters in a Stop hook |
| 4. Build one | What is the smallest agent loop, and how do I add agents? | [Build an agent loop](./build-an-agent-loop.md) | Write the loop with a step cap, pick the tools, and choose sequential or parallel agents |

### Deep dives

Read each after the part it builds on.

| After part | Open | What it covers |
| --- | --- | --- |
| 2 | [The harness tax](./harness-cost.md) | Eight models in three harnesses: the harness barely moves success but moves cost a lot |
| 3 | [Loop engineering](./loop-engineering.md) | Nine principles for several loops that ship work on their own: backpressure, one owner per output, a kill switch |
| 4 | [Programmatic tool calling](./programmatic-tool-calling.md) | The model writes a short program that calls tools, instead of one call and wait at a time |
| 4 | [Unhobbling harnesses](./unhobbling-harnesses.md) | Removing structure the model no longer needs as models improve |

## Jump to

**Part 1: [Harness engineering](./notes.md)**
- [What a harness is](./notes.md#1-what-a-harness-is), [why a bare model is not enough](./notes.md#2-why-a-bare-model-is-not-enough), [the six areas](./notes.md#3-the-six-areas)
- [Debug by symptom](./notes.md#4-debug-by-symptom), [seeing what the harness did](./notes.md#5-seeing-what-the-harness-did)

**Part 2: [Claude Code as a harness](./claude-code.md)**
- [The parts and the flow](./claude-code.md#1-the-parts-and-the-flow), [context](./claude-code.md#2-context-prompt-claudemd-skills), [tools, MCP, hooks, permissions](./claude-code.md#3-tools-mcp-hooks-permissions)
- [The loop](./claude-code.md#4-orchestration-the-loop), [sub-agents](./claude-code.md#5-sub-agents), [hands-on runs](./claude-code.md#6-hands-on-runs), [a fast-moving target](./claude-code.md#7-a-fast-moving-target)

**Part 3: [Running Claude Code unsupervised](./claude-code-best-practices.md)**
- [Prompt to setup](./claude-code-best-practices.md#1-the-shift-prompt-to-setup), [steering](./claude-code-best-practices.md#2-steering-remove-instructions), [approving](./claude-code-best-practices.md#3-approving-auto-mode-deny-rules-sandbox-cloud)
- [Checking](./claude-code-best-practices.md#4-checking-pass-or-fail-not-looks-done), [orchestrating](./claude-code-best-practices.md#5-orchestrating-one-session-starts-the-others), [applying it as an FDE](./claude-code-best-practices.md#6-applying-it-as-an-fde)

**Part 4: [Build an agent loop](./build-an-agent-loop.md)**
- [Why build your own](./build-an-agent-loop.md#1-why-build-your-own), [one tool](./build-an-agent-loop.md#2-one-tool-hard-coded), [the loop](./build-an-agent-loop.md#3-the-loop)
- [General tools](./build-an-agent-loop.md#4-general-tools), [several agents](./build-an-agent-loop.md#5-several-agents), [traces and model changes](./build-an-agent-loop.md#6-traces-and-model-changes)

**Quick Q&A:** [part 1](./notes.md#quick-qa), [part 2](./claude-code.md#quick-qa), [part 3](./claude-code-best-practices.md#quick-qa), [part 4](./build-an-agent-loop.md#quick-qa), [harness tax](./harness-cost.md#quick-qa), [loop engineering](./loop-engineering.md#quick-qa), [programmatic tool calling](./programmatic-tool-calling.md#quick-qa), [unhobbling](./unhobbling-harnesses.md#quick-qa) · **Also:** [Resources](./resources.md) (AgentCore harness documentation)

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
