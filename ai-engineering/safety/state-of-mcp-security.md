# State of MCP security: what 100 open-source servers get wrong about authorisation

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Learn these first:** [OAuth in depth](./oauth-in-depth.md), [Authorising agent actions](./authorising-agent-actions.md). The full order is in the [prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note).

**Source:** [State of MCP Security](https://www.michaelcgood.com/research/state-of-mcp-security/), Michael Good (Vector Access Group), 16 December 2026. Found via The Daily Diff (tdd.cat), 2026-12-16.

**Read first:** [MCP: authorisation](../tools-and-mcp/model-context-protocol/notes.md#authorisation), [MCP: two transports](../tools-and-mcp/model-context-protocol/notes.md#two-transports), [Adversarial testing: defences](../evals/adversarial-testing.md#defences).

A static scan of 100 popular open-source MCP servers found that 99 make no external authorisation decision: once a caller has a token, every tool is open. About half expose the "lethal trifecta" of reading private data, taking in untrusted content, and sending data out or changing state, with no per-tool check. The report argues this is an architecture problem, not a list of bugs, and that the fix is a per-call policy decision made outside the server.

## How the study was done

- **Corpus:** 100 entries from 94 public repositories found on GitHub on 2026-12-16: non-fork, non-archived, over 300 stars, in TypeScript, JavaScript, Python or Go. SDKs, clients, gateways, registries, tutorials and single-IDE plugins were excluded. The official reference monorepo was split into seven servers.
- **Tools:** 5,066 tools. Tools could be extracted statically for 94 entries; 6 register tools dynamically or proxy a hosted service and were left out of the capability check only.
- **Method:** deterministic static analysis of pinned commits. Nothing was installed, built or run, and each finding links to a file and line.
- **Strict vs broad:** "strict" counts need evidence from code, the tool's own description or corroborated names. "Broad" also counts name-only guesses, as an upper bound.
- **Disclosure:** the author co-authors Raivana, the Apache-2.0 toolkit used for the scanner and policy packs. The report says the repositories it names illustrate patterns and are not ranked.

## The five checks and what they found

### 1. Lethal trifecta (n = 94)

The trifecta is three capabilities that together let an injected instruction steal data: read private data, ingest untrusted content, and egress or change state (mapped to OWASP Agentic ASI01).

| Finding | Count |
| --- | --- |
| All three capabilities exposed | 49/94 (52.1%) strict, 57/94 (60.6%) broad |
| All three with no per-tool authorisation check | 45/94 (47.9%) |
| Two or more with no per-tool check | 68/94 (72.3%) |
| A single tool with all three | 10/94 (10.6%) |
| Any per-tool authorisation check at all | 4/94 (4.3%) |

### 2. Static credentials (n = 100)

- 61/100 read static secrets, including 3 using personal access tokens, 5 using service-account key files and 3 with hardcoded vendor-prefixed secrets.
- 29/100 show no short-lived token exchange or expiry handling.

### 3. Authentication on remote servers (n = 63 using HTTP or SSE)

| Finding | Count |
| --- | --- |
| No inbound authentication | 24/63 (38.1%) |
| Authenticated, but the token's audience (`aud`) not checked | 28/63 (44.4%) |
| Authenticated, but expiry (`exp`) not checked | 23/63 (36.5%) |
| One token unlocks every tool | 34/63 (54.0%) |
| Per-tool scope mapping | 5/63 (7.9%) |

An unchecked audience means a token issued for some other service can be replayed here. An unchecked expiry means a leaked token works forever.

### 4. Unbounded primitives (n = 100)

| Primitive | Count |
| --- | --- |
| Shell or code execution with no command allowlist | 8/100 |
| Filesystem tools taking paths with no confinement to a root | 4/100 |
| Raw SQL without read-only enforcement on by default | 2/100 (of 4 with a raw SQL tool) |
| Broad OAuth scopes | 12/100 |
| Any unbounded primitive | 24/100 |

### 5. External policy decision (n = 100)

99/100 make no externalised authorisation decision. The one that passes sends every call through pre-execution policy middleware that fails closed.

**Typical risky shapes the report describes:** workspace, chat and code-hosting integrations that put read, untrusted-content and send tools under one credential; browser automation that combines untrusted pages, session cookies and form or script actions; local developer tools that combine file reads, web fetches and shell in one process.

## Why: authorisation in the wrong place

The report's core argument is that servers treat authorisation as a property of the transport ("a token was presented") or of the client ("the user approved the tool"), instead of a decision made for each call, with session context, by policy outside the server. Three patterns recur:

1. A token lets the caller in, and then every tool is available.
2. Operator settings (read-only modes, toolset flags, allow and deny lists) are fixed at deploy time and cannot express rules that depend on the session.
3. Approval is left to the MCP client, which the server cannot verify, and autonomous agents often run with approvals off.

Per-tool checks alone cannot stop the trifecta either, because each call may be legitimate on its own and only the sequence is dangerous.

```mermaid
flowchart LR
    A[Agent / MCP client] --> PEP[Gateway: policy enforcement point]
    PEP -- tool, user, scopes, session state --> PDP[Policy decision point: OPA or Cedar]
    PDP -- allow or deny, fail closed --> PEP
    PEP -- allowed calls only --> S[MCP server: read-only roles, allowlists, path roots, sandbox]
```

## Recommendations

**For server builders and platform operators:**

- Put per-call authorisation in a policy enforcement point (a gateway) that asks a policy decision point, for example OPA with Rego or Cedar, using the OpenID AuthZEN COAZ-MCP binding. Fail closed.
- Verify the token's signature, issuer and an audience bound to this server, and require a present, unexpired `exp`.
- Map each tool to a required scope and deny any tool that is not mapped.
- Issue short-lived, audience-bound tokens per user and per server instead of shared long-lived keys.
- Enforce session-aware rules, for example deny egress once private data and untrusted input are both in the session.
- Keep server-side limits too: read-only database roles, command allowlists, path confinement, OS sandboxes.

**Adoption path for teams using MCP servers:**

1. **Inventory** every server, its tools and the credentials it holds.
2. **Observe:** route calls through a gateway and log decisions without enforcing.
3. **Enforce authentication:** audience-bound, expiring tokens and per-tool scopes.
4. **Enforce session guards,** with step-up authentication before private data leaves.
5. **Bound primitives:** command allowlists, read-only SQL, path roots.

## Limits of the study

Static analysis sees code, not deployments: hosted gateways, platform OAuth, network policy and loopback-only binding are invisible to it. Matching is lexical, not data-flow, and strict evidence partly relies on tool descriptions. A mitigation being present does not prove it works. Private, commercial and hosted-only servers are out of scope. Some AuthZEN specifications cited are working-group drafts.

## What this means for an FDE

1. **Assume a third-party MCP server has no authorisation beyond its token,** because 99 of 100 did not. Put the control in front of it, not inside it.
2. **Draw the trifecta for every agent you deploy.** List which tools read private data, which take untrusted input and which can send or write. If one session can reach all three, add a session rule that blocks egress after untrusted input, or split the agent.
3. **Do not use one shared, long-lived key for everything.** Ask for short-lived, per-user, audience-bound tokens and per-tool scopes; check `aud` and `exp` in any server you write.
4. **Do not rely on client approval prompts** for production agents. Autonomous runs often turn them off, and the server cannot verify them.
5. **Start in observe mode** with a gateway that logs decisions, then turn on enforcement once the policy matches real traffic.
6. **Keep the old-fashioned limits:** read-only DB roles, command allowlists and path roots still matter when a policy is wrong.

**Interview line:** "Most MCP servers treat a valid token as permission for every tool. I put a gateway in front that asks a policy engine about each call with the session context, fails closed, and blocks the lethal trifecta: private data plus untrusted input plus egress in the same session."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is the lethal trifecta? | A session that can read private data, ingest untrusted content and send data out or change state; an injection can then exfiltrate |
| How common was it? | All three exposed in 52.1% of servers (strict); 47.9% with no per-tool check |
| How many servers externalise authorisation? | 1 of 100 |
| What auth mistakes do remote servers make? | 38.1% have no auth, 44.4% skip the audience check, 36.5% skip expiry, 54.0% let one token open every tool |
| Why are per-tool checks not enough? | Each call can be fine alone; only the sequence is dangerous, so rules must see the session |
| Where should authorisation live? | In a gateway that asks an external policy engine (OPA, Cedar) per call and fails closed |

## Sources and changes

- **From the article:** everything above unless marked.
- **Added by me:** the mermaid diagram, the plain-language explanation of unchecked `aud` and `exp`, the "What this means for an FDE" section, the interview line and the Q&A wording.

---

[AI engineering](../README.md) · [Home](../../README.md)
