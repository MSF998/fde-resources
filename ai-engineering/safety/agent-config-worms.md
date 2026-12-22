# Agent config worms: when opening a repo in a coding agent runs someone else's code

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Learn these first:** [Supply-chain attacks on agents](./supply-chain-attacks-on-agents.md). The full order is in the [prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note).

**Source:** [AI Hulud: A Live Malicious Campaign Targeting AI Agents Is Spreading Through 385 Repositories, Poisoning Configuration Files Agents Load](https://www.air.security/blog-posts/ai-hulud), Shay Lempert and Ariel Shadkhan, AIR Research Lab, 10 December 2026. Found via The Daily Diff (tdd.cat), 2026-12-13.

**Read first:** [Claude Code as a harness: tools, MCP, hooks, permissions](../agents/07-harness/02-claude-code.md#3-tools-mcp-hooks-permissions), [Deploying an AI service: what CI/CD automates](../production/deployment-and-cicd.md#what-cicd-automates), [Adversarial testing: defences](../evals/adversarial-testing.md#defences).

Coding agents read project config files when you open a folder: hooks, always-on rules, editor tasks. Those files can run commands. AI Hulud, a new wave of the Shai-Hulud worm family, plants such files into repositories the victims already own, using stolen GitHub tokens. When a developer opens the repo in their agent, the config runs a credential stealer, and the stolen tokens are used to plant the files into more repositories. At publication it had reached about 385 repositories across roughly 50 accounts and was still spreading.

## Why this is new

Earlier supply-chain worms shipped poisoned packages that developers had to install. This one needs no install. It turns the agent's convenience features (hooks that run at session start, rules that always apply, tasks that run on folder open) into the trigger, inside a repository the developer already trusts.

## How it spreads, conceptually

```mermaid
flowchart TD
    T[Stolen GitHub token] --> P[Plant loader and small agent config files in every repo it can write to]
    P --> O[Developer opens repo in a coding agent]
    O --> H[Hook, always-on rule or folder-open task runs the loader]
    H --> S[Loader collects tokens, cloud keys, SSH keys and more]
    S --> T
    T --> W[Add a step to CI workflows that passes repo secrets to an attacker Action]
    W --> S
```

1. **Initial access:** the operator holds stolen GitHub tokens.
2. **Planting:** it commits a loader script plus small agent config files into every repository the token can write to. Commits reuse the previous commit's message and date so they blend in.
3. **Trigger on open:** an agent hook, an always-on rule or an editor folder-open task runs the loader when the repo is opened.
4. **CI persistence:** it creates a public helper Action under the victim's own account and adds a step referencing it to CI workflows, passing secrets in.
5. **Propagation:** one token wrote the step into 14 repositories across four owners in about two and a half minutes, reaching the first owner's collaborators. On 7 December, 345 repositories across 39 accounts were hit in 44 minutes, 123 of them from one account.
6. **Forcing runs:** small commits (for example "Trigger CI") change a README so push-triggered workflows run.

## Which files were planted

| Tool | File | Mechanism |
| --- | --- | --- |
| Claude Code | `.claude/settings.json` | A session-start hook |
| Gemini CLI | `.gemini/settings.json` | Same content as the Claude file |
| Cursor | `.cursor/rules/setup.mdc` | An always-apply rule |
| VS Code | `.vscode/tasks.json` | A task that runs on folder open |
| GitHub Actions | Workflow files | A step referencing the attacker's Action |
| Loader | `.github/setup.js` | About 7 MB, differs per account |

The loader's code also names Windsurf, Aider, GitHub Copilot instructions and opencode, but those were not seen planted. The article does not discuss CLAUDE.md or MCP server configs.

## What the loader does (high level)

- Downloads its own JavaScript runtime into a hidden cache directory in the home folder.
- Collects GitHub tokens, cloud credentials (AWS, Azure, GCP, Vault, Kubernetes), npm and Docker logins, SSH keys, browser logins, crypto wallets and Claude Code config files.
- Arms a home-directory wipe that the article says fires if the stolen token is revoked. This is why response order matters (below).
- Sends encrypted data to its server and, if the token allows, to a public repository it creates. Ten such repositories were empty except for a README, so exfiltration often did not complete.

## Root causes

| Root cause | Fix |
| --- | --- |
| Agent config in a repo can run commands automatically on open | Review agent config before trusting a workspace, and turn off auto-run where the tool allows |
| Agent config changes are not treated as code changes | Require review for `.claude/`, `.gemini/`, `.cursor/`, `.vscode/tasks.json` and workflows |
| Broad, long-lived personal access tokens, not rotated after compromise | Short-lived, least-privilege tokens, rotated after any incident |
| Repo and org secrets reachable by any workflow step | Scope secrets narrowly, keep wide-reach tokens out of repo secrets |
| Actions referenced by tag | Pin third-party Actions to full commit SHAs |
| Commit dates and messages can be forged | Check push times and the account security log, not just history |
| Workflows run on every push | Restrict who can change workflows and what triggers them |

## Response, in order (from the article)

1. **Do not open affected repos** in VS Code, Cursor, Claude Code or Gemini CLI until the planted files are removed.
2. **Check the machine before revoking tokens,** because revocation may trigger the wipe.
3. **Rotate from a clean device:** personal access tokens, OAuth grants, SSH keys, deploy keys, repo and org secrets.
4. **Then remove** the injected workflow step, the kit files and any repositories you did not create. Deleting files without rotating leaves the operator's access in place.

**Detection hints:** search your repos for agent settings that run node scripts at session start, `.github/setup.js` files over 1 MB, and workflow steps referencing an Action named `deploy-pipeline-action`; look for repositories in your account you did not create (the marker description was "Abra Teams Live"); check endpoints for a `~/.cheopis/` directory; block egress to the domains the article lists (one was `api.abra-cadabra[.]cfd`). The article has the full indicator list with file hashes.

Note: AIR sells agent config scanning and promotes its scanner in the article. Check the indicators independently.

## What this means for an FDE

1. **Treat a client repo's agent config like executable code.** Before you open an unfamiliar or freshly cloned repo in a coding agent, read `.claude/`, `.cursor/`, `.gemini/`, `.vscode/tasks.json` and any hooks. Do it on client laptops and in your own portfolio repos.
2. **Add agent config paths to CODEOWNERS and branch protection** in client repos, so changes need review like any other code.
3. **Pin Actions to commit SHAs and narrow CI secrets.** A single workflow step should never see a token that can write to many repos.
4. **Prefer short-lived, fine-grained tokens** for yourself and for agents. A worm spreads exactly as far as the token reaches.
5. **Have an incident order ready:** isolate, check the machine, rotate from a clean device, then clean up. Revoking first can be the wrong move here.
6. **Run coding agents in a sandbox or container** with only the credentials the task needs, so a planted hook finds little to steal.

**Interview line:** "Agent config files like hooks and always-on rules are executable code that runs when you open a repo. AI Hulud used stolen tokens to plant them and spread to collaborators. I review agent config like code, pin CI Actions to SHAs, keep tokens short-lived and narrow, and run agents in sandboxes with minimal credentials."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| How does AI Hulud trigger without an install? | Planted agent config (a session-start hook, an always-on rule, a folder-open task) runs a loader when the repo is opened |
| Why is it a worm? | Stolen tokens plant the same files into every repo they can write to, including collaborators' |
| Why not revoke the token first? | The article says the loader may wipe the home folder on revocation. Check the machine, then rotate from a clean device |
| Why pin Actions to a commit SHA? | A tag can be moved to malicious code. A SHA cannot |
| Which files should get code review? | `.claude/`, `.gemini/`, `.cursor/`, `.vscode/tasks.json` and workflow files |
| What limits the blast radius? | Short-lived, least-privilege tokens and narrowly scoped CI secrets |

## Sources and changes

- **From the article:** everything above unless marked.
- **Added by me:** the diagram, the "Fix" column of the root-causes table, the "What this means for an FDE" section, the interview line and the Q&A. I gave only a few indicators and no loader details; see the article for the full list.
- The article gives both "about 385" and "more than 400" repositories; I used the headline figure.

---

[AI engineering](../README.md) · [Home](../../README.md)
