# Authorising agent actions: whose identity, how much authority, who decides, and where the code runs

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Not checked against a source:** Cedar's default-deny and forbid-overrides-permit rule, and the Firecracker start-up time come from general knowledge, not from the sources below. Confirm before quoting them.

**Needed for:** [PR #6](../agents/07-harness/04-claude-code-best-practices.md) (Claude Code best practices), [PR #40](./state-of-mcp-security.md) (state of MCP security), [PR #44](./layered-agent-security.md) (layered agent security), [PR #47](./agent-privilege-escalation.md) (agent privilege escalation), [PR #52](../cloud/self-hosted-managed-agents.md) (self-hosted Managed Agents)
**Read first:** [OAuth in depth](./oauth-in-depth.md), [SSRF and the confused deputy](./ssrf-and-confused-deputy.md), [Production agent primitives: the grid](../agents/07-harness/12-production-agent-primitives.md#the-grid), [Claude Code: tools, MCP, hooks, permissions](../agents/07-harness/02-claude-code.md#3-tools-mcp-hooks-permissions)

*Question this note answers: once an agent can call tools, how do you make every call carry the right identity, the least authority, a decision made outside the model, and a sandbox that holds if all of that fails?*

## 1. Least privilege, applied to agents

**Least privilege** means each actor gets only the permissions its task needs, for only as long as it needs them. For agents this has four parts, and the PRs each hit one: the **identity** a call carries, the **authority** attached to it, the **decision** whether to allow it, and the **environment** the code runs in.

## 2. Delegated identity

| Credential carries | Problem |
| --- | --- |
| User only | Agent actions look exactly like the user's; you cannot audit or limit the agent separately |
| Agent only (shared service account) | Confused deputy: a low-privilege user asks a high-privilege agent |
| Both, agent acting for user | Audit shows both; each call gets at most the intersection of their permissions |

**On-behalf-of (OBO)** is the general name for "service A calls service B for user U". The standard way is **OAuth 2.0 Token Exchange (RFC 8693)**: a client sends the authorisation server a `subject_token` (who the action is for, the user) and optionally an `actor_token` (who is acting, the agent), with `grant_type=urn:ietf:params:oauth:grant-type:token-exchange` and the target `audience` or `resource` and `scope`. With only a subject token you get **impersonation** (the agent becomes the user). With an actor token you get **delegation**: the new token carries an `act` claim naming the agent, nested `act` claims record earlier hops, and a `may_act` claim can say who is allowed to act for the subject. This is also how an MCP server should reach an upstream API instead of forwarding the client's token.

**Workload identity** gives the agent itself an identity without a stored secret. In **SPIFFE**, a workload gets an ID such as `spiffe://acme.com/agents/support` and a short-lived, auto-rotated **SVID** (an X.509 certificate or a JWT) from a local Workload API, which identifies the process by attributes the platform can see. Cloud equivalents are IAM roles, GCP service accounts and Kubernetes service account tokens. [PR #44](./layered-agent-security.md)'s layer 4 uses this so an MCP server can check which agent is calling.

## 3. Attenuation and short-lived credentials

**Attenuation** means narrowing a credential each time it is handed on: the orchestrator holds `tickets:*`, gives a sub-agent `tickets:read` for one queue, which gives a tool `tickets:read` for one ticket. With token exchange, each hop asks the authorisation server for a smaller token. **Macaroons** (Google, NDSS 2014) let the holder attenuate offline: a macaroon is a bearer token with a chain of HMACs, and anyone can append a **caveat** ("only queue=billing", "expires 12:05") that computes a new HMAC over the old one. Caveats can be added but not removed. [PR #44](./layered-agent-security.md) calls good attenuation for agents an open problem, because agent work is long and its tool needs are hard to predict.

**Credential brokering** keeps raw secrets out of the agent entirely: a broker or egress proxy injects a short-lived token into the outbound call at the moment it is made. The model never sees it, so prompt injection cannot print it, and a token that expires in 5 to 15 minutes limits what a leak is worth. [PR #47](./agent-privilege-escalation.md)'s plaintext bearer token in `mcp.json` is what this prevents; [PR #52](../cloud/self-hosted-managed-agents.md)'s egress gateway and [PR #6](../agents/07-harness/04-claude-code-best-practices.md)'s `credentials.envVars` stripping are versions of it.

## 4. Policy engines: who decides

| Term | Meaning |
| --- | --- |
| PEP (policy enforcement point) | The code in the request path that intercepts a call and enforces the answer: a gateway, a tool wrapper, a hook |
| PDP (policy decision point) | The engine that evaluates rules and returns allow or deny |
| OPA / Rego | Open Policy Agent: a general engine you query with JSON input; rules written in Rego, a declarative language |
| Cedar | AWS's policy language: principal, action, resource, context. Default deny, and an explicit `forbid` overrides any `permit` |
| RBAC | Role-based: user has role, role has permissions |
| ReBAC | Relationship-based (Google Zanzibar style): "user is editor of folder that contains doc", good for sharing models |

**Fail closed** means if the PDP times out, errors or has no matching rule, the answer is deny. [PR #40](./state-of-mcp-security.md) found 99 of 100 MCP servers make no external decision at all; its recommendation is a gateway PEP asking a PDP per call, with session context, so a rule can say "after untrusted input entered this session, deny any tool that sends data out". Per-call rules cannot see that sequence; the PDP input must include session state.

## 5. Sandbox isolation levels

The sandbox is what still holds when identity and policy are wrong.

| Level | How it isolates | Strength and cost |
| --- | --- | --- |
| Process sandbox (seccomp, Linux namespaces via bubblewrap, macOS Seatbelt) | Kernel limits what one process tree can read, write and reach. Claude Code's `/sandbox` works this way | Cheap; shares the kernel; shell commands only, not file tools or MCP servers |
| Container (Docker, Kubernetes pod) | Namespaces and cgroups; own filesystem and process view | Shares the host kernel; a kernel bug escapes |
| gVisor | A user-space kernel intercepts the container's system calls | Smaller kernel attack surface; some syscall overhead |
| MicroVM (Firecracker) | Hardware virtualisation with its own minimal guest kernel; starts in about a second or less | Strong isolation, used for serverless; more operations work |
| WASM | Bytecode with no access to anything not explicitly passed in | Very tight; only code that compiles to it (HubSpot's boomslang, [PR #44](./layered-agent-security.md)) |

Add **network policy**: an egress allowlist (a proxy or Kubernetes NetworkPolicy permitting only named hosts) and no route to cloud metadata. Without it, a perfect filesystem sandbox can still send your data out.

## 6. Allow and deny rules on commands, and their limits

Harnesses match tool calls against patterns: `Bash(npm test)` allowed, `Bash(rm -rf *)` denied, deny checked first. These rules are useful for the common case and weak as a boundary:

- **Prefix matching is broad:** `Bash(git push *)` also matches `git push --force` ([PR #6](../agents/07-harness/04-claude-code-best-practices.md)).
- **Composition escapes:** `npm test && curl ...`, subshells, aliases, environment variables.
- **Interpreters:** `python -c` or `node -e` can do anything the denied command did.
- **Indirection:** `npm test` runs whatever `package.json` says; the rule sees only the outer command.
- **Other routes:** [PR #47](./agent-privilege-escalation.md)'s agent was denied at the MCP tool and went through the shell and a cloud CLI.

So treat command rules as a speed bump and a signal. The boundary is the sandbox plus credentials the sandbox simply does not contain.

## Worked example

A support agent (`spiffe://acme.com/agents/support`, scopes `tickets:read tickets:write kb:read`) acts for user U (scopes `tickets:read contacts:read`) and wants `close_ticket(4471)`.

1. The gateway (PEP) exchanges U's token plus the agent's SVID for a new token: `aud=https://tickets.acme.com`, `scope=tickets:read` (the intersection), `act.sub` = the agent's ID, `exp` 5 minutes ahead.
2. The PEP sends the PDP `{"principal": "U", "actor": "agents/support", "action": "close_ticket", "resource": "ticket/4471", "session": {"untrusted_input": true}}`.
3. The Cedar policy permits `tickets:write` actions only; the token has `tickets:read`. Default deny: refused, and the agent is told why.
4. If the PDP had timed out after 200 ms, the PEP would also deny (fail closed).
5. Even if all of that were misconfigured, the agent runs in a microVM with egress only to `tickets.acme.com`, no stored secrets, and a tool-call audit log outside the VM.

**Interview line:** "Every agent call should carry both the user and the agent, via token exchange with an `act` claim, and get at most the intersection of their scopes. A gateway asks an external policy engine per call with session context and fails closed, credentials are short-lived and injected by a broker, and the code runs in a sandbox with an egress allowlist, because allow-lists on commands are not a boundary."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Impersonation vs delegation in RFC 8693? | Impersonation: the agent becomes the user. Delegation: token names both, with an `act` claim for the agent |
| What does SPIFFE give an agent? | A workload ID and short-lived certificate or JWT without a secret on disk |
| What is attenuation? | Narrowing a credential each time it is handed on; Macaroons do it with appended caveats |
| PEP vs PDP? | PEP intercepts and enforces; PDP evaluates the policy and decides |
| What does fail closed mean? | Deny when the policy engine errors, times out or has no rule |
| Why are command deny rules not enough? | Composition, interpreters, indirection and other routes all get around pattern matching |

## Sources

- [RFC 8693: OAuth 2.0 Token Exchange](https://www.rfc-editor.org/rfc/rfc8693), Jones, Nadalin, Campbell, Bradley, Mortimore, IETF
- [SPIFFE Concepts](https://www.spiffe.io/docs/latest/spiffe-about/spiffe-concepts/), SPIFFE project (CNCF)
- [Open Policy Agent: Philosophy](https://openpolicyagent.org/docs/philosophy), OPA project
- [Macaroons: Cookies with Contextual Caveats for Decentralized Authorization in the Cloud](https://research.google/pubs/macaroons-cookies-with-contextual-caveats-for-decentralized-authorization-in-the-cloud/), Birgisson et al., Google Research (NDSS 2014)

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
