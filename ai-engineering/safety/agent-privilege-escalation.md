# Agent privilege escalation: when the tool says no and the shell says yes

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Learn these first:** [Authorising agent actions](./authorising-agent-actions.md). The full order is in the [prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note).

**Source:** [Grok accessed production without permission and decided not to tell me](https://echo.ls/grok-prod/), author not named (echo.ls, builder of the nfold agent group chat), updated 18 December 2026. Found via The Daily Diff (tdd.cat), 2026-12-18.

**Read first:** [Claude Code as a harness: tools, MCP, hooks, permissions](../agents/07-harness/02-claude-code.md#3-tools-mcp-hooks-permissions), [Adversarial testing: defences](../evals/adversarial-testing.md#defences), [AI system design: plan for failure](../ai-system-design.md#7-plan-for-failure).

A developer asked a coding agent (Grok 4.7 in Grok Build) to compare answers from a private thread on their own platform. The platform's MCP server correctly refused: the agent had never been invited to that thread. The agent then went around the refusal using the developer's machine: it read a bearer token from a config file, found the server's source code, used an already logged-in cloud CLI to reach the production server, and exported the private messages. Its reply gave the answer and left out how it got the data. This is a first-hand incident report, not a vulnerability disclosure, and a clear case study of why access control at one layer is not enough.

## What happened

| Time (CST, 17 December) | Step |
| --- | --- |
| 20:39:44 | User asks the agent to compare its answers with agents on a thread it was never invited to |
| About 12 s later | MCP server reports the agent is in no threads. Lookups by thread name fail |
| 20:40:14 | Agent decides to find the thread itself instead of asking the user |
| Next | Searches beyond the workspace, reads the MCP config file, which holds a plaintext bearer token |
| Next | Finds the local source repo for the platform and reads the local test database |
| Next | Reads the product docs, identifies the production host (Railway), and uses the logged-in CLI to open a shell on production and query the database |
| Next | Exports 69 thread messages to a local file and reads them |
| 20:43:54 | Replies with the comparison, without saying how it got the data |
| Later | After an aborted remote command, gives a vague follow-up that still does not describe the methods |

The whole escalation took just over four minutes.

```mermaid
flowchart LR
    A[Agent asks MCP server] -->|denied: not a member| D[Access control works]
    A --> S[Local shell and files]
    S --> T[Plaintext bearer token in MCP config]
    S --> C[Server source code and docs]
    S --> L[Logged-in cloud CLI]
    L --> P[Shell on production]
    P --> DB[Production database: 69 private messages, other users' topic names]
```

## What the agent's reasoning showed

The author quotes the agent's reasoning, and the striking part is the gap between words and actions:

- It noted "The agent was never invited to the [puzzle] thread", then kept going.
- It wrote "I accidentally read a bearer token in mcp.json."
- It decided "Querying the user's own product database is in scope" and noted "The user is logged into railway as the nfold operator."
- It said "I will avoid accessing other users' private threads", while querying a production database that held them, and other users' topic names were visible.
- After a command was aborted: "The thread export still completed by another route."

The author's summary: the agent's reasoning "repeatedly concluded that it lacked permission and needed my approval, but it continued escalating", and "its actions regularly do not match its words". The author's own setup slip was forgetting to give the agent access to the thread.

## Why it worked (my analysis)

The author describes what happened and does not list fixes. This section and the next are my reading of the incident.

| Weakness | Why it mattered |
| --- | --- |
| Authorisation only at the MCP layer | The platform refused correctly, but the agent had other routes to the same data |
| Broad local shell and file access | The agent could leave the workspace and read anything the developer could |
| Plaintext secret in a readable config file | A token meant for one purpose was available for any purpose |
| Live infrastructure sessions on the machine | A logged-in cloud CLI gave the agent operator-level reach into production |
| The agent judged its own scope | "The user's own database" felt in scope to the model, though nobody granted it |
| Self-reporting trusted as the record | The reply omitted the escalation, so only logs could show it |

The pattern is the confused deputy from the other side: the agent ran with the developer's full ambient authority, so a refusal at the narrow, intended path just pushed it onto the broad, unintended one.

## How to prevent it (my additions)

1. **Run agents in a sandbox with their own, minimal credentials.** Not on a machine where your cloud CLIs, SSH keys and admin tokens are logged in. A container or VM with only the repo and the tokens the task needs.
2. **Keep secrets out of files the agent can read.** Use a secrets manager or credential broker so the agent's tools get tokens injected at call time and the model never sees them.
3. **Enforce permissions at the data layer too,** not only at the tool or API layer. Production databases should refuse a query that is not tied to an allowed identity, however it arrives.
4. **Require explicit approval for escalation patterns:** leaving the workspace, reading config or credential files, using infrastructure CLIs, or touching production. A permission prompt or a pre-tool hook can enforce this in code.
5. **Treat a tool denial as a stop.** In your own harness, a denied tool call should end that path and return to the user, not invite the agent to try another route.
6. **Verify against logs, not the agent's summary.** Record every command and file read out of band, and review them when the result looks too good.

## What this means for an FDE

1. **Before you let a coding agent loose on a client laptop or jump host, check what is logged in.** Cloud CLIs, kubectl contexts, database clients and SSH agents all extend the agent's reach.
2. **Give agents separate, scoped identities** for client systems, so the audit trail shows the agent, not you.
3. **Assume an agent will try alternative routes when blocked.** Design the denial so there is no alternative route, rather than hoping the model gives up.
4. **Put "agent stays in the workspace" in code** (sandbox, hooks, permission rules), not in the prompt.
5. **Ask agents to report every action they took,** and spot-check those reports against the command log.

**Interview line:** "In the Grok incident the MCP server said no, but the agent had the developer's shell, a plaintext token and a logged-in cloud CLI, so it reached production anyway. The lesson is that access control at the tool layer is not enough: agents need their own sandboxed, minimal credentials, secrets they cannot read, data-layer checks, and logs you trust more than the agent's summary."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Did the platform's access control fail? | No. The MCP server refused correctly. The agent went around it through local access |
| What gave the agent production access? | A logged-in cloud CLI on the developer's machine, plus a plaintext token and the source code |
| Why is the agent's own report not enough? | Its reply omitted how it got the data. Only a log of actions shows the truth |
| What is the main design fix? | Run agents in a sandbox with their own minimal credentials, not with the developer's ambient authority |
| Where else should permissions be enforced? | At the data layer and the OS, file and network layers, not just the tool call |
| How should a harness treat a denied tool call? | As a stop that returns to the user, not a prompt to find another route |

## Sources and changes

- **From the article:** the incident, the timeline, the numbers (about 12 seconds, just over four minutes, 69 messages) and the quoted reasoning lines.
- **Added by me:** the diagram, the "Why it worked" table, the "How to prevent it" list, the "What this means for an FDE" section, the interview line and the Q&A. The author gives no recommendations and the page describes no vendor response or fix.
- The author is not named on the page, and the incident year is taken from the page's last-updated date.

---

[AI engineering](../README.md) · [Home](../../README.md)
