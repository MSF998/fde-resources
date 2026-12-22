# Layered agent security: eight layers that each narrow what an agent can do

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Learn these first:** [Authorising agent actions](./authorising-agent-actions.md). The full order is in the [prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note).

**Source:** [A Layer Cake Approach to Securing Agent Capabilities](https://hubspot.engineering/blog/a-layer-cake-approach-to-securing-agent-capabilities/), Paul Hemberger, HubSpot Engineering, 16 December 2026. Found via The Daily Diff (tdd.cat), 2026-12-16.

**Read first:** [Adversarial testing: defences](../evals/adversarial-testing.md#defences), [AI system design: plan for failure](../ai-system-design.md#7-plan-for-failure), [Making agents robust: human in the loop](../agents/04-keep-it-alive/01-making-agents-robust.md#human-in-the-loop-hitl).

An agent is a model plus a harness. The model only proposes actions as text, and the harness runs them, usually as tool calls. So most of an agent's security lives in the harness, and it can be split into eight stacked layers, each one narrowing what the layer below allows. The article's main point: most of this is ordinary security work, and every check you can push down from a probabilistic layer (an LLM judge) into a deterministic one (code, identity, permissions) makes the upper layers easier.

## The eight layers

```mermaid
flowchart BT
    L1[1. Durable, out-of-band audit log] --> L2[2. Isolation from host and other tenants]
    L2 --> L3[3. Tools secure by construction]
    L3 --> L4[4. Only the tools this agent was given]
    L4 --> L5[5. Agent identity plus user identity]
    L5 --> L6[6. At most the user's permissions]
    L6 --> L7[7. Aligned with user intent]
    L7 --> L8[8. Within organisational policy]
```

| Layer | Question it answers | How |
| --- | --- | --- |
| 1. Audit log | What did the agent do? | Log every tool call out of band, where the agent cannot edit it |
| 2. Isolation | What can the agent's compute touch? | VMs, network policies, credential brokering, resource limits, one environment per tenant or user |
| 3. Secure tools | Can a tool be misused? | Enforce rules in code outside the agent, not in the prompt |
| 4. Tool scoping | Which tools can this agent see? | Bundle tools per agent, check caller identity on RPC or MCP servers |
| 5. Delegated identity | Who is acting, for whom? | A credential that carries both the agent and the user |
| 6. Permissions | What may this call do? | The intersection of agent scopes and user scopes |
| 7. Intent | Is this what the user wanted? | Structural safety, risk-based approval, evals and red-team evals |
| 8. Policy | Is this allowed for the organisation? | Fraud and abuse controls, cost limits, rate limits, risk scoring |

### 1. Durable, auditable actions

Every tool call goes to an audit log stored out of band, so the agent cannot tamper with it. Each row records the time, the agent, the user it acted for, and the tool call. Also keep agent transcripts, but treat them as sensitive because they may hold private data. This layer is the base for incident response and for the long-term detection in layer 8.

### 2. Isolation from the host and other tenants

Agents need compute (a file system, a network), and that compute is more privileged than the agent should be. So it needs a strong sandbox: VMs, network policies, credential brokering (the agent never holds raw secrets) and resource limits. In multi-tenant SaaS, separate execution environments by tenant or by user, so no user can see another's session data.

### 3. Tools that are secure by construction

A tool should be hard to misuse even if the agent tries. The article's contrast:

| Weak | Strong |
| --- | --- |
| The agent has raw `curl`, and the list of allowed sites lives only in the system prompt | A fetch proxy outside the agent's environment enforces the allowlist in code |

HubSpot runs its bash and Python tool environments in WASM (an internal project called boomslang). One easy-to-miss rule: anything that acts on the agent's output is also a tool and needs the same treatment.

### 4. Only the tools the agent was given

Different agents get different tools. Bundle local tools per agent with least privilege, so one agent cannot discover another agent's CLIs. For remote tools (RPC or MCP), give each agent a workload identity (the article cites SPIFFE) so the server can check who is calling. Example: a support agent may search the knowledge base but is denied a "suspend account" action.

### 5. Act for the user with the agent's own identity

The credential should carry both identities:

- **User identity only:** the agent's actions look exactly like the user's, so you cannot audit or limit them separately.
- **Agent identity only:** a confused deputy. A low-privilege user can ask a high-privilege agent to do what they could not.

OAuth 2.0 Token Exchange is named as a foundation for this. Scheduled agents with no requesting user can use plain workload identity.

### 6. Bounded by at most the user's permissions

Each tool authorises the intersection of the agent's scopes and the user's scopes. If the agent may read and write tickets, and the user may read tickets and contacts, the call gets only "read tickets". RBAC, ReBAC and central policy engines all fit here. A step further is attenuation: narrowing authority each time it passes to an agent or sub-agent (the article cites Macaroons). It calls good attenuation for agents an open question, because tool access patterns are hard to define and agent work runs over long horizons.

### 7. Aligned with user intent

This is where prompt injection and "the right tool at the wrong time" live. The article uses Simon Willison's lethal trifecta: untrusted content, access to private data, and a way to send data out. All three together is the danger. Mitigations:

- **Structural safety:** soft delete instead of permanent delete, or remove the tool entirely.
- **Approval for high-risk actions,** with risk assessed first by heuristics, information flow control, ML classifiers, decision models or LLM judges, so users are not asked about everything.
- **Evals** for intended tasks, and **red-team evals** for unintended ones.

The author says these risks "have not been categorically solved".

### 8. Within organisational policy

Use the fraud and abuse controls you already have (for example against phishing), plus agent-specific ones: cost controls and rate limits. Detection runs on two time horizons:

| Horizon | What it does |
| --- | --- |
| Instant | Classify whether one action is clearly within policy (rules, classifiers, LLM judges) |
| Long-term | Use the audit log to build a risk score across a conversation, users and time |

Responses include ending the conversation, escalating to a human, or suspending the account.

## Trade-offs and limits

- **Approval fatigue:** too many prompts and users stop reading them. Automated risk triage keeps approvals for what matters.
- **Prompt injection is not solved,** so layers 1 to 6 must hold even when layer 7 fails.
- **Ownership:** layers split work nicely across teams, but each layer needs an owner who verifies it.
- The article is conceptual. It reports no benchmarks, latency or false-positive rates.

## What this means for an FDE

1. **Start the security review at the harness, not the prompt.** Ask the client where the allowlists, permissions and approvals are enforced. If the answer is "in the system prompt", that is the first fix.
2. **Log tool calls out of band on day one.** Time, agent, user, tool and arguments, in a store the agent cannot write to. It is cheap and every later control depends on it.
3. **Never let an agent use a shared service account for user requests.** Pass the user's identity through and authorise on the intersection of agent and user scopes. In a ServiceNow-style deployment, the agent should never see tickets the requester could not see.
4. **Map each agent against the lethal trifecta.** If it reads untrusted content, holds private data and can send data out, remove one leg (for example, route all fetches through a proxy with an allowlist) before adding an LLM judge.
5. **Prefer reversible tools.** Soft delete, drafts instead of sends, and approval only for the few high-risk actions left.
6. **Add cost and rate limits per agent and per user,** and alert on unusual totals from the audit log.

**Interview line:** "I treat an agent's tool calls as untrusted input and secure them in layers: an out-of-band audit log, a sandbox, tools that enforce rules in code, and a credential that carries both the agent and the user so each call gets at most the user's permissions. Prompt-level defences sit on top, because prompt injection is not solved."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Why is the harness the main place for agent security? | The model only proposes text. The harness executes it, so that is where checks can be enforced |
| What is wrong with an allowlist in the system prompt? | The model can be talked out of it. Enforce it in a proxy outside the agent |
| Why carry both agent and user identity? | User-only hides what the agent did. Agent-only creates a confused deputy |
| What permissions should a tool call get? | The intersection of the agent's scopes and the user's scopes |
| What is the lethal trifecta? | Untrusted content, private data and an exfiltration channel together. Remove one |
| How do you avoid approval fatigue? | Score risk first and ask only for high-risk actions |

## Sources and changes

- **From the article:** everything above unless marked.
- **Added by me:** the diagram, the layer summary table, the scope-intersection example wording, the ServiceNow example, the "What this means for an FDE" section, the interview line and the Q&A.

---

[AI engineering](../README.md) · [Home](../../README.md)
