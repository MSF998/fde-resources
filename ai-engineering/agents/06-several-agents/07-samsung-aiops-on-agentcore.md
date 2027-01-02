# Samsung's multi-agent AIOps on Bedrock AgentCore

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

This is the closest public case to my own work I have read. Samsung's SRE team built a hierarchy of agents that investigates alerts, checks databases, reviews security and proposes fixes for a system with about 2.1 billion users, on the same AgentCore services EricaAgent uses (Runtime, Memory, Observability, Evaluations). My Accenture platform does the same kind of job for ServiceNow tickets. The design choices they explain are the ones I keep facing: when one agent with many tools stops routing well, how to let agents propose changes without letting them run them, and how to score an agent after each change. It is also a ready-made answer to the interview question "design an AIOps agent for our operations team".

**Source:** [Samsung Account AIOps: Multiagent operations automation journey with Amazon Bedrock AgentCore](https://aws.amazon.com/blogs/machine-learning/samsung-account-aiops-multiagent-operations-automation-journey-with-amazon-bedrock-agentcore/), AWS Machine Learning Blog, 31 December 2026, by Kyutae Park, Muhyun Kim and Youngmin Joung (AWS) with six engineers from the Samsung Account SRE team. Read from a stored copy dated 31 December 2026; the text loaded in full, but the diagrams are images, so their detail comes from captions. This is Part 1 of two; Part 2 was not out. It is a vendor blog co-written with the customer, so expect it to show AWS services in a good light. Picked for the daily AI engineering reading list, 2 January 2027.

**Read first:** [several agents](./01-multi-agent-systems.md), [one agent vs many](./02-one-agent-vs-many.md), [governing groups of agents](./05-multi-agent-governance.md), [making agents robust: human in the loop](../04-keep-it-alive/01-making-agents-robust.md#human-in-the-loop-hitl). Useful beside it: [AgentCore overview](../../cloud/amazon-bedrock/agent-core.md), [AgentCore runtime](../../cloud/amazon-bedrock/agent-core-runtime.md), [AgentCore memory](../../cloud/amazon-bedrock/agent-core-memory.md), [AgentCore observability](../../observability/agent-core-observability.md), [authorising agent actions](../../safety/authorising-agent-actions.md).

*Question this note answers: how do you structure a team of operations agents so that it routes well, can be trusted to change production, and can be measured?*

## The problem

- Samsung Account is the sign-in system behind Samsung devices: microservices across several AWS Regions and accounts, running active-active.
- Incidents cross component boundaries, so finding the cause means joining evidence from many systems.
- Every new stack adds operations and security work, and customer-facing incidents need answers faster than people could investigate by hand.
- They started with one general agent. As tools were added it became less accurate and harder to route, so they moved to a hierarchy.

## The structure

```mermaid
flowchart TD
    S["Slack alerts and requests"] --> Q["SQS queue"]
    W["Web console"] --> Q
    Q --> O["Orchestrator: routing, sessions, memory, guardrails"]
    O --> I["Incident supervisor"]
    O --> D["DB supervisor"]
    O --> Sec["SecOps supervisor"]
    O --> Inf["Infra supervisor"]
    O --> F["FinOps supervisor"]
    O --> T["Task supervisor"]
    O --> G["General assistant and system agents"]
```

| Supervisor | Its agents (from the article) |
| --- | --- |
| Incident | Incident analyzer, dependency mapper, disaster-recovery status checker, failover executor |
| DB | Aurora, DynamoDB and Valkey monitors |
| SecOps | Security inspector (more than 130 checks) |
| Infra | EKS operator, CloudTrail analyzer, infra log analyzer, code reviewer |
| FinOps | Anomaly analyzer, unit-cost manager, reserved-instance and savings-plan manager |
| Task | Planner, reviewer, executor, skills calibrator |

System agents sit beside them: a system manager, an **agent evaluator** and an **agent builder**. Every agent shares one `_common` module for model calls, memory, tools and account access, and agents find each other through a name-to-ARN registry.

## Which AgentCore parts they used

| Part | What it does here |
| --- | --- |
| Runtime | Hosts each agent; each session is isolated in a microVM for up to 8 hours; stable endpoint ARNs give versioning |
| Memory | Extracts facts, user corrections and operating rules; raw events kept 90 days |
| Observability | Trace IDs link spans, tool calls and model calls |
| Evaluations | Scores agents after each change, plus a custom workflow |

Models are Claude through Bedrock, chosen per agent (versions not named). Bedrock Guardrails mask personal data; logs keep masked values and hashes. Tools are plain Python functions (for example fetching Aurora metrics or alarm details). The article does not mention AgentCore Gateway, Identity or MCP.

## Propose, approve, execute

This is the part worth copying.

- **The agent has no write permission.** To change something it registers a task with a separate scheduler.
- **An engineer reads the exact commands or code**, and the scheduler runs only what was approved.
- **Tasks move across a blackboard** in four groups: request, plan, execution, done. A human reviews the plan and the result.
- **Three modes by risk:** plan only, execute only, or plan then execute.
- **Even the agents' own skills change by pull request.** The skills calibrator opens a PR on GitHub; a human reviews and merges it.
- They built trust in steps: read-only investigation first, approved execution later. Their advice: "Start with a small set of read-only investigations."

## How they measure it

One on-demand evaluation of the incident analyzer, 10 test cases, scored by an LLM judge:

| Metric | Average | Lowest case (Valkey memory breach) | Highest case (Aurora CPU spike) |
| --- | --- | --- | --- |
| Goal success rate | 0.86 | 0.62 | 0.95 |
| Helpfulness | 0.83 | 0.58 | 0.92 |
| Tool accuracy | 0.88 | 0.71 | 0.93 |

A dashboard snapshot (20 June 2026) shows 881 calls, 8.0M tokens and an average response of 9.9 seconds; the task domain is slowest (22.4 s) and the orchestrator fastest (3.2 s). The authors say themselves that this is one snapshot, not a before-and-after comparison.

## What to be careful about

- No time-to-resolve, incident counts or cost savings are reported, so there is no evidence yet that it made operations faster.
- Ten test cases and an LLM judge is a smoke test, not a confidence interval.
- "Tool accuracy" is not defined in detail; I'd want to know whether it checks the tool, the arguments, or both.

## What this means for an FDE

- **Split by domain when one agent's tool list stops routing well**, and keep a shared module so model settings and guardrails stay the same across agents.
- **Separate proposing from executing.** For ServiceNow, the agent drafts the change request; the existing change approval runs it. That boundary is easy to explain to a client's security team.
- **Score every agent change** with goal success and tool accuracy on a fixed set of cases, and look first at the lowest case. EricaAgent needs this before it needs more tools.
- **Use traces to cut cost:** they found slow paths and extra tool calls in traces and removed them.
- **Ask for the missing number.** When a client shows you a case like this, ask for time to resolve before and after.

## Quick self-check

1. Why did one general agent stop working as the tool list grew, and what did the hierarchy fix?
2. Draw the propose, approve, execute path. Where exactly does the agent lose the power to change production?
3. The Valkey case scored 0.62 on goal success. What would you do next with that case?
4. Which AgentCore parts did they use, and which common ones are missing from the article?
5. Sketch the same structure for a ServiceNow ticket platform: which supervisors, and which actions need approval?

---

[Agents](../README.md) · [Tree](../../learning-tree.md)
