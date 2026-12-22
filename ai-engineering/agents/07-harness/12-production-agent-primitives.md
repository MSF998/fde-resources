# Production agent primitives: infrastructure, chokepoint and identity for each part

**Source:** [Agent Infrastructure Primitives for 2027](https://www.evantahler.com/blog/post/2026-12-13-agent-infrastructure-primitives-for-2027), Evan Tahler (Head of Engineering, Arcade.dev), 13 December 2026. Found via The Daily Diff (tdd.cat), 2026-12-15.

**Read first:** [What an agent is](../01-what-an-agent-is/01-what-is-an-agent.md#1-what-an-agent-is), [Harness engineering: the six areas](./01-what-a-harness-is.md#3-the-six-areas), [Making agents robust: checkpoint and resume](../04-keep-it-alive/01-making-agents-robust.md#checkpoint-and-resume)

Agents look different on the surface, but the same infrastructure needs keep showing up underneath. Drawing on Arcade's own agents (which write most of its code and handle support) and on customers using its tool runtime and MCP gateway, the author proposes a grid. An agent is four parts in a loop: **LLM, Context, Harness, Tools**. Each part needs three things: **infrastructure** to run on, a **network chokepoint** every request passes through (routing, policy, observability), and **identity** (which agent acts for whom). An orchestrator sits above all four. The closing test: "The empty boxes are where your incidents will come from."

## The four parts

| Part | What it is | Buzzwords that live here |
| --- | --- | --- |
| LLM | Reads the context and decides what to do. Guardrails mostly live here | Model vendors, guardrails |
| Context | Everything the model sees: system prompt, history, retrieved material, memories | Prompts, RAG, memory |
| Harness | The loop: call the model, run tools, feed results back, decide when done | Claude Code, Codex, LangChain, n8n, Temporal, sandboxes |
| Tools | How the agent touches the world | MCP, skills, CLIs, A2A |

He expects the LLM and Tools to commoditise fastest, so the value moves to the platforms that run and govern agents. Load grows as **agents times tools times users**, which he calls a scary curve for on-call engineers.

## The grid

| Part | Infrastructure | Chokepoint | Identity |
| --- | --- | --- | --- |
| **LLM** | Plan for several models that change every few months. Use the cheapest one that works | **LLM router**: one place for all model calls. Strong models for planning, cheap ones for routine work. Enables A/B tests and evals on past tasks | One key per agent, for spend tracking, quotas and shutting one agent down. The router holds provider keys and enforces zero data retention. "Agents shouldn't share one company-wide API key" |
| **Context** | **Research over memory.** Memory is a cache, and "like every cache, it goes stale". Prefer re-reading systems of record (Linear, GitHub). Unused memories should decay | **RAG and memory service**: all retrieval and memory writes go through one service, for scoping, decay and audit. Good RAG is like a data warehouse that refreshes from systems of record | Scope memory so one Slack channel's learnings don't leak elsewhere. RAG must import upstream permissions, not just content |
| **Harness** | Don't build your own: use Claude Code, Codex, pi or Hermes and encode your process as plugins. Sandboxes must be durable, resumable, walled (disk and network limits, egress allowlist) and secret-free | **Event bus**: routes external events (new issue, Slack mention, failed deploy) to start or wake runs, and routes human replies to the right paused run. Agents talk to each other through systems of record (tickets, PRs), not new protocols | Agents are users with real service accounts. The agent that wrote a PR opens it. Short-lived tokens are injected through a proxy, "the hard part" |
| **Tools** | MCP servers that hide complexity to save tokens: one "change-account-status" tool instead of separate read, write, email and database calls | **MCP gateway**: picks relevant tools from hundreds, checks policy on every call, logs who did what for whom. Defends against the "lethal trifecta" (private data, untrusted content, external communication). Can host a skills router | Fetch credentials per action, scoped to the run and the steering human, from the identity provider, never files in the sandbox |

The Claude Code team is cited as finding agentic search beat a local vector-database RAG on staleness, security and reliability.

**Skills are code.** They are instructions that act with your credentials, so version and review them, scope them by role, track where they came from, and ship changes only when evals show improvement.

## Above and across the grid

- **Orchestrator.** Decides which agents run, when and where. Long jobs must resume from checkpoints without duplication, and agents add a new need: waiting days for a human. So it persists state durably and wakes runs through the event bus. It is an ordinary always-on service with a database.
- **Headless and multiplayer.** Work arrives from Linear, Slack or tickets and results go back to systems of record, often with no chat window. A PM shapes the plan, an engineer steers, a reviewer comments, and runs pause at gates. The platform must know every human and machine actor and keep a full record.
- **Agents all the way down.** Each part can host its own agent (a router that compresses context, a memory-refresh agent). Inner agents need the same three things, and their actions must trace back to the human who started the run.
- **Observability.** OpenTelemetry covers latency and errors. Agents add turns, tokens and cost per task, and tools add arguments and authority. Agentic tracing is unsolved. Export data to systems you own and plan for storage cost.

```mermaid
flowchart TB
    O[Orchestrator + event bus] --> H[Harness in a sandbox]
    H -->|model calls| R[LLM router] --> M[Models]
    H -->|retrieval, memory writes| C[RAG and memory service] --> S[Systems of record]
    H -->|tool calls| G[MCP gateway] --> T[MCP servers and skills]
    I[Identity provider] -.-> R
    I -.-> C
    I -.-> G
```

## Build vs buy

Buy models, harnesses and sandboxes. Own identity across all parts, the skills and memory that describe how the company works, the gateways where policy lives, and telemetry. Examples named: LiteLLM (router), Arcade (MCP gateway), Render Sandboxes. Note the author works at Arcade, which sells one of the boxes.

## What this means for an FDE

1. **Walk the grid in discovery.** For each of LLM, Context, Harness and Tools, ask the client: where does it run, what is the chokepoint, and whose identity does it use? Empty cells are the risks to raise.
2. **Give each agent its own model key** through a router, so you can track spend and switch one agent off.
3. **Prefer re-reading systems of record** (ServiceNow, Jira, GitHub) over long-lived memory, and decay what you do keep.
4. **Keep secrets out of sandboxes.** Inject short-lived, per-run credentials through a proxy or gateway.
5. **Put a gateway in front of tools** that checks policy and logs every call with the acting human.
6. **Route agent-to-agent work through tickets or PRs** so humans can see it.

**Interview line:** "I think of an agent as LLM, context, harness and tools, and for each I want to name the infrastructure, the chokepoint and the identity. Per-agent keys through a router, a memory service with scoping, an event bus for waking runs, and an MCP gateway with per-call credentials."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What are the four parts of an agent? | LLM, Context, Harness, Tools, with an orchestrator above |
| What three things does each part need? | Infrastructure, a network chokepoint, and identity |
| Why prefer research over memory? | Memory is a cache and goes stale. Systems of record are current |
| What does the MCP gateway do? | Selects tools, checks policy per call, logs who did what, defends against the lethal trifecta |
| Why one key per agent? | Spend tracking, quotas, and shutting one misbehaving agent down |
| What should a company own, not buy? | Identity, skills and memory, gateways and telemetry |

## Sources and changes

- **From the article:** everything above unless marked.
- **Added by me:** the grid table layout (a summary of the article's sections), the diagram, the note on the author's employer, the "What this means for an FDE" section and the interview line.

---

[Agents](../README.md) · [Home](../../../README.md)
