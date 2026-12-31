# Safety and guardrails

How to limit what goes wrong: attacks, unsafe actions and leaking data. The notes live in their own branches, so this page gathers them in one place.

**Read first:** [How to approach AI system design](../ai-system-design.md), step 7 (failures). See the [learning path](../learning-tree.md#the-learning-path).

## Index

| Question | Open |
| --- | --- |
| How do I attack my own system, and defend it? | [Adversarial testing and prompt injection](../evals/adversarial-testing.md) |
| What is prompt injection, in one session? | [Prompt injection (cohort session 1)](../prompting/applied-ai-01-prompting-llms-reliably.md#prompt-injection) |
| Where do input and output guardrails sit? | [Router and guardrails](../production/architecture-layers.md#3-router-and-guardrails) |
| When must a person approve an action? | [Human in the loop](../agents/04-keep-it-alive/01-making-agents-robust.md#human-in-the-loop-hitl) |
| Does the person approving actually understand what the agent did? | [Human oversight of agents](../evals/human-oversight-of-agents.md) |
| How do I stop retrieval leaking documents? | [Permissions and escalation](../rag/retrieval-at-scale.md#permissions-and-escalation) |
| What does a real harness allow and block? | [Claude Code: tools, MCP, hooks, permissions](../agents/07-harness/02-claude-code.md#3-tools-mcp-hooks-permissions) |
| How do I keep a generated UI safe? | [Generative UI safety checklist](../generative-ui/notes.md#5-safety-checklist) |

## More notes

In learning order. The [learning path](../learning-tree.md#the-learning-path) says what to read before each.

| Open | What it covers |
| --- | --- |
| [Personal data, retention and deletion](./personal-data-retention-and-deletion.md) | Where a user's words get copied, what GDPR, DPDP and HIPAA ask, and keeping tenants apart. Read in phase 6 |
| [Incidents and vulnerability IDs](./incidents-and-vulnerability-ids.md) | How security problems are named, scored and handled |
| [Network basics for security](./network-basics-for-security.md) | Which addresses are "inside", what listens where, and what sits in front |
| [SSRF and the confused deputy](./ssrf-and-confused-deputy.md) | When your server's network position does an attacker's errand |
| [SSRF in MCP servers](./ssrf-in-mcp-servers.md) | When a fetch tool lends its network to an attacker |
| [OAuth in depth](./oauth-in-depth.md) | How a client gets a token for one MCP server, and how that server checks it |
| [MCP OAuth across clients](./mcp-oauth-across-clients.md) | Four ways a spec-compliant sign-in still breaks |
| [Authorising agent actions](./authorising-agent-actions.md) | Whose identity, how much authority, who decides, and where the code runs |
| [State of MCP security](./state-of-mcp-security.md) | What 100 open-source servers get wrong about authorisation |
| [Layered agent security](./layered-agent-security.md) | Eight layers that each narrow what an agent can do |
| [Agent privilege escalation](./agent-privilege-escalation.md) | When the tool says no and the shell says yes |
| [Authority and provenance primitives (Pydantic)](./authority-and-provenance-primitives.md) | Every message carries its source and authority, history is append-only, and why proxies that move system messages are a security bug |
| [Allow, Ask or Deny tool-call guard](./allow-ask-deny-tool-call-guard.md) | DeepMind's guard in front of every tool call: code decides most cases, an LLM judge the rest; attacks succeeded 4x less often than against an AI-only monitor |
| [METR's assessment of Anthropic's agent controls](./metr-anthropic-agent-control-assessment.md) | 85% of injected attacks got past the blocking classifiers and the async monitor flagged none; why permissions must hold without monitors |
| [Firecracker vs gVisor sandboxes](./firecracker-vs-gvisor-sandboxes.md) | MicroVMs with their own kernel against a user-space kernel for agent code: compatibility, Docker inside, GPUs, pause with memory, 2026 escapes, and which to pick |
| [Database-level permissions](./database-level-permissions.md) | Making the database itself refuse what an agent must not do |
| [MCP inside MySQL](./mcp-inside-mysql.md) | Enforcing agent rules in the database, not the MCP server |
| [Supply-chain attacks on agents](./supply-chain-attacks-on-agents.md) | How trusted inputs run code, steal tokens and spread |
| [AI gateway security](./litellm-key-exposure.md) | How one low-privilege LiteLLM key could reach every agent |
| [Agent config worms](./agent-config-worms.md) | When opening a repo in a coding agent runs someone else's code |
| [Malicious skills on skills.sh](./malicious-skills-on-skills-sh.md) | How 8,000+ fake agent skills gamed a leaderboard to deliver a Windows infostealer, and how to gate skill installs |
| [Review bot takeover from a fork PR](./review-bot-takeover-from-fork-pr.md) | A fork PR's extension file ran inside an AI review bot before any model call, escalated to root through shared git config, and used the bot's GitHub proxy to push to main |
| [Model code copied from a Gemini test environment](./gemini-test-environment-exfiltration.md) | One employee credential let an attacker copy Gemini model code from a standalone test environment; exfiltration versus distillation, and what it means for test-account IAM |

## Check yourself

Answer from memory, then open the notes.

1. What is the difference between direct and indirect prompt injection?
2. Where does an input guardrail sit, and what does an output guardrail catch that it cannot?
3. Which agent actions need a person to approve them, and which only need a person watching?
4. How do you stop a RAG system from returning a document the user may not see?

---

[Up one level](../README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
