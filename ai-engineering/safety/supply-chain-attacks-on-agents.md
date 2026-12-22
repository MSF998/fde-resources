# Supply-chain attacks on agents: how trusted inputs run code, steal tokens and spread

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Needed for:** [PR #45](./litellm-key-exposure.md) (LiteLLM key exposure), [PR #46](./agent-config-worms.md) (agent config worms), [PR #47](./agent-privilege-escalation.md) (agent privilege escalation)
**Read first:** [Git and GitHub beyond basics](../production/git-and-github-beyond-basics.md), [Incidents and vulnerability IDs](./incidents-and-vulnerability-ids.md), [Authorising agent actions](./authorising-agent-actions.md), [Production architecture: what is still missing](../production/architecture-layers.md#8-what-is-still-missing)

*Question this note answers: how do attackers reach many victims through things developers already trust, why are coding agents a new path, and what limits the damage?*

## 1. The software supply chain

Your **software supply chain** is everything that goes into your software or runs while you build it: dependencies, package registries, build tools, CI workflows and the third-party Actions they call, editor extensions, container images. For agent work add MCP servers, skills, and the agent config files in each repo. A **supply-chain attack** compromises one upstream piece so that every downstream user runs the attacker's code while trusting the source.

| Pattern | How it works |
| --- | --- |
| Malicious or typo-squatted package | A package with a look-alike name, or one built to be malicious, runs code at install (for example an npm `postinstall` script) |
| Maintainer account takeover | Stolen credentials publish a poisoned version of a real package |
| Moved CI dependency | A third-party Action is referenced by tag (`@v4`); the tag is moved to malicious code |
| Worm | Malware uses each victim's stolen credentials to infect the next targets automatically |

**Shai-Hulud** (September 2025, per CISA) was the worm form on npm: it scanned infected machines for GitHub tokens and cloud keys, posted them to a public GitHub repository, and used the victim's npm login to inject itself into the victim's other packages, reaching over 500 packages. [PR #46](./agent-config-worms.md)'s AI Hulud is a later wave that skips packages entirely.

## 2. Repo files that run code when opened

The new path is that opening a folder in a coding agent or editor can execute repository content, with no install step:

| File | What can happen on open |
| --- | --- |
| `.claude/settings.json`, `.gemini/settings.json` | Project **hooks** (shell commands at events such as session start) and permission settings |
| `.vscode/tasks.json` | A task with `"runOptions": {"runOn": "folderOpen"}` runs a command |
| `.cursor/rules/*.mdc`, `CLAUDE.md`, Copilot instructions | Not code, but always-loaded instructions: a prompt injection that asks the agent to run something |
| `.mcp.json` and similar | A project MCP server definition is a command the client launches |
| `package.json` scripts, `Makefile` | Run when the agent runs `npm test` or `make`, which deny rules cannot see into ([note 18](./authorising-agent-actions.md)) |

Git hooks in `.git/hooks` are not cloned, so they are not this path. **Workspace trust** is the editor-side defence: VS Code opens an unknown folder in **Restricted Mode**, which blocks tasks, debugging, workspace settings, many extensions and agents until you trust it. Most agent tools now ask a similar trust question for project settings. The trust prompt only helps if you read the config before clicking yes, and AI Hulud planted its files into repos victims already trusted.

## 3. Token theft and spread through CI

A worm spreads exactly as far as the stolen tokens reach ([note 08](../production/git-and-github-beyond-basics.md) covers token types).

- A **classic personal access token** with `repo` scope can write to every repository the user can, across organisations; a **fine-grained token** can be limited to named repositories, permissions and an expiry.
- **CI secrets** are readable by any step in a workflow that receives them, so one injected step referencing an attacker's Action can pass them out ([PR #46](./agent-config-worms.md)'s persistence trick). GitHub's guidance: pin third-party Actions to a full commit SHA (a moved tag cannot change it), set the workflow `GITHUB_TOKEN` to read-only by default, put sensitive secrets behind environments with required reviewers, avoid `pull_request_target` with untrusted code, and pass untrusted values through environment variables rather than inlining them into scripts.
- Forged commit dates and reused messages hide planted commits in history; push times and the account security log do not lie as easily.

## 4. The AI gateway key model and blast radius

**Blast radius** is everything an attacker can reach with one stolen credential. In a gateway like LiteLLM:

| Key | Held by | If it leaks |
| --- | --- | --- |
| Virtual key | Many developers, apps, CI jobs | Should mean only its models and budget. [PR #45](./litellm-key-exposure.md)'s bug turned it into the next row |
| Master key | Gateway admins | Create keys, add logging callbacks (copy every prompt and response) and guardrails (rewrite responses), so control of what every agent receives |
| Provider keys (in the gateway's environment) | The gateway process | Direct, unmetered access to the model accounts; also anything else in that environment, such as a database URL |

Design rules: scope and budget each virtual key, keep the gateway's environment lean (secrets manager, not plain environment variables), alert on new callbacks, guardrails and outbound hosts, and keep controls in each agent's harness, because a compromised gateway decides what agents receive.

## 5. Parser differentials

A **parser differential** is when two components read the same input differently, so a check approves one interpretation and the handler acts on another. [PR #45](./litellm-key-exposure.md)'s root cause was one: the security middleware chose a body parser case-insensitively from `Content-Type`, the framework underneath compared case-sensitively, so the check saw nothing to block. The same family:

- **HTTP request smuggling:** a front-end and back-end disagree on where a request ends (`Content-Length` vs `Transfer-Encoding`), so bytes the proxy treated as body become a new request to the back-end.
- **URL parsing:** an SSRF validator and the HTTP library disagree on which part of an odd URL is the host ([note 17](./ssrf-and-confused-deputy.md)).
- **Duplicate JSON keys:** one parser keeps the first value, another the last.

Defences: parse once and pass the parsed object to both check and handler; reject ambiguous input instead of guessing; when data is duplicated, require the copies to match (the 2026-07-28 MCP spec makes servers reject a request whose mirrored `Mcp-Name` header differs from the body, exactly so a gateway and a server cannot act on different values).

## 6. Defences, grouped

| Goal | Controls |
| --- | --- |
| Prevent | Review agent config like code (CODEOWNERS on `.claude/`, `.cursor/`, `.gemini/`, `.vscode/`, workflows); workspace trust; pin Actions and dependencies; lockfiles; phishing-resistant MFA on GitHub and registries |
| Limit blast radius | Fine-grained, short-lived tokens; agents in sandboxes with no developer credentials; scoped gateway keys; narrow CI secrets |
| Detect | Secret scanning, alerts on config changes, unexpected repos or workflow steps, egress monitoring |
| Respond | The [note 11](./incidents-and-vulnerability-ids.md) order: contain, check the machine before revoking if the malware punishes revocation ([PR #46](./agent-config-worms.md)), rotate from a clean device, then clean up |

## Worked example

A developer's laptop holds a classic token with `repo` scope (40 repos across 3 organisations) and a logged-in cloud CLI. They open a freshly pulled repo in a coding agent; a planted session-start hook runs.

| Setup | What the hook gets | Spread |
| --- | --- | --- |
| As described | The token, cloud credentials, SSH keys | Writes the kit into all 40 repos; collaborators who open any of them repeat the cycle |
| Fine-grained token: 1 repo, contents read-only, 7-day expiry | A token that cannot write | None through GitHub; cloud credentials still exposed |
| Agent in a container with only a repo-scoped token injected per task, no cloud CLI, egress allowlist | Nothing useful, and no route to send it | None |
| Plus CODEOWNERS on `.claude/` and workspace trust | The hook needed review to land and a trust click to run | Blocked before it ran |

Each row cuts the blast radius; only the combination of the last two stops the chain at both ends.

**Interview line:** "Agent config files are executable inputs, so I review them like code and open untrusted repos in restricted or sandboxed mode. I keep tokens fine-grained and short-lived, pin CI Actions to SHAs, treat the AI gateway as a crown jewel with scoped keys, and validate exactly the object the handler uses, because parser differentials turn checks into decoys."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What made Shai-Hulud a worm? | It used each victim's npm and GitHub credentials to infect the next packages automatically |
| How can opening a repo run code? | Agent hooks, folder-open tasks, project MCP server commands, and always-on rules that instruct the agent |
| Why pin Actions to a commit SHA? | A tag can be moved to new code; a full SHA cannot |
| What is blast radius? | Everything one stolen credential can reach |
| What is a parser differential? | Two components read the same input differently, so a check and a handler disagree |
| Why rotate from a clean device? | Malware on the current machine can steal the new credentials too |

## Sources

- [Widespread Supply Chain Compromise Impacting npm Ecosystem](https://www.cisa.gov/news-events/alerts/2025/09/23/widespread-supply-chain-compromise-impacting-npm-ecosystem), CISA
- [Secure use reference for GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use), GitHub Docs
- [Workspace Trust](https://code.visualstudio.com/docs/editing/workspaces/workspace-trust), Visual Studio Code documentation
- [HTTP request smuggling](https://portswigger.net/web-security/request-smuggling), PortSwigger Web Security Academy

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
