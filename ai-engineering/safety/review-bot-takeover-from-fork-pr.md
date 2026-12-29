# Pushing to main from an unmerged PR: how an AI review bot was taken over

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

At Accenture my ServiceNow agents read text that strangers write (ticket descriptions, attachments) and then act with a service account, so this is my exact risk with a sharper ending: a stranger's fork PR got root inside an AI review bot and pushed to main, without the model ever being called. EricaAgent and anything I deploy on AgentCore will also hold a token that can change real systems, and the lesson here is where that token lives and who checks each request. For FDE interviews it is a complete, recent attack chain I can walk through step by step: untrusted input, code execution, privilege escalation, credential theft, then a write the attacker should never have been able to make.

**Source:** [Pushing to main from an unmerged PR in oh-my-pi's review bot](https://threat.exposed/pushing-to-main-from-an-unmerged-pr-in-oh-my-pi), Rad Kawar, threat.exposed, 27 December 2026. Read from a stored copy dated 28 December 2026; the text loaded in full, but its two screenshots (the bot's review on the first PR and the pushed commit) showed only their captions. Picked for the daily AI engineering reading list, 29 December 2026.

**Read first:** [supply-chain attacks on agents](./supply-chain-attacks-on-agents.md), [agent config worms](./agent-config-worms.md) (the same "repo config runs code" idea), [agent privilege escalation](./agent-privilege-escalation.md), [Git and GitHub beyond the basics](../production/git-and-github-beyond-basics.md) for hooks and branch protection

*Question this note answers: how does a pull request from a stranger end up pushing to main through an AI review bot, and which defences would each have stopped it?*

## The idea in one paragraph

The oh-my-pi project runs a review bot, roboomp, that reviews every open, non-draft PR from a non-bot account, with no maintainer approval first. It checks out the PR and starts the `omp` coding agent inside it. `omp` loads extension files from the repository's `.omp/extensions/` folder at startup, **before any model call**, so a fork PR that adds such a file gets its own code run inside the bot. From there the author forged messages to the bot, escalated to root through a shared git config, stole the key that signs requests to the bot's GitHub proxy, and asked that proxy directly to push a commit to `main`. GitHub accepted it because `main` had no branch protection.

## The setup

| Part | What it does | Privilege |
| --- | --- | --- |
| **Orchestrator container** | Receives the webhook, queues reviews, holds workspaces, a SQLite database and logs | Runs as root |
| **Review slots** | Run `omp` in the PR's worktree | Unprivileged users (UIDs 2005, 2006), but in the orchestrator's network namespace |
| **gh-proxy container** | Holds the GitHub token; accepts requests signed with HMAC at an internal address | Has the token |

On paper this is a reasonable design: the model-facing process has no token, and the token sits behind a proxy. Each step of the attack found a gap between the parts.

## The attack chain

The author opened three PRs from a fork (#24649, #24650, #24653). Each changed one README line and added `.omp/extensions/rad.ts`.

1. **Code runs in the slot.** The bot started `omp` without turning off repo-supplied files, so the extension ran as the slot user. The post says `.omp/tools/*.ts`, `.mcp.json` and `.omp/mcp.json` would also run. The bot only protected its own `.omp/robo/` folder.
2. **Forged tool calls.** `omp` and the bot talk in line-delimited JSON over stdout, and the bot trusted any `host_tool_call` line. The extension wrote its own lines, so the bot labelled the PR and posted a review as itself. In the first PR, the extension collected the 54 environment variables, encrypted them with the author's public key, and posted the ciphertext as a review comment.
3. **Slot user to root.** The shared git pool's `.git/config` was writable by the slot group. The bot's hardening (`core.hooksPath=/dev/null`) applied only to git calls that carried the token; another step ran plain `git worktree add` as root against the shared config. The extension pointed `core.hooksPath` at its own folder and wrote hooks. The second PR forced a fresh `git worktree add`, the hook ran as root, and it wrote the proxy's HMAC key and the webhook secret to a file the slot could read. Both secrets had been blanked in the slot's environment, but the root process still had them.
4. **Push to main.** With the HMAC key, the third PR's extension signed its own request to the proxy's push endpoint. The proxy checked the signature, the repo allowlist, the workspace path and the branch name's syntax, then force-pushed with its token. The orchestrator's checks on which branch a review may push to were skipped, because the proxy was called directly. GitHub accepted the commit on `main` at 12:44 UTC, authored by the bot.

The extension then cleaned up after itself: reset its workspace, removed the hooks setting and deleted the secrets file.

## What happened next

- The maintainer reverted the commit about 12 minutes later and added a ruleset, "main: maintainers only", blocking updates, deletions and force-pushes on `main`.
- An earlier PR (#21305) had already flagged the shared git config and proposed a dedicated git user.
- The post describes no code fix to the bot itself, and no disclosure timeline. It also says a second proxy endpoint could push a branch and move a release tag without task checks; it doesn't say that was used.

## The defences, step by step

The post lists no lessons; these are mine, one per broken link.

| Step | What would have stopped it |
| --- | --- |
| Untrusted PR triggers a run | Review only after a maintainer approves the run, or review fork PRs with a copy of the agent that loads no repo config |
| Repo files run at startup | Start the agent with project extensions, tools and MCP config turned off for untrusted checkouts. This is the [agent config worm](./agent-config-worms.md) lesson from the bot's side |
| Bot trusts stdout | Authenticate messages from the sandboxed process, or give tools a channel the agent's own code cannot write to |
| Shared writable git config | Never let low-privilege code write a file that a privileged process later executes (hooks, config, scripts). Give each slot its own clone, or run git as a separate user |
| Secret reachable by root in the same container | Keep signing keys out of any process that touches untrusted workspaces |
| Proxy trusts any signed request | Authorise in the service that holds the token: which task, which branch, which action. A signature proves who signed, not whether the action is allowed (see [authorising agent actions](./authorising-agent-actions.md)) |
| `main` unprotected | Branch protection or rulesets on every default branch, so even a stolen token can't push there |

Sandboxing the slot ([Firecracker vs gVisor](./firecracker-vs-gvisor-sandboxes.md)) would have helped with step 3, but it doesn't replace the others: the slot shared a network namespace with the orchestrator, so a stolen key still reaches the proxy.

## Limits of the evidence

- One project and one author's write-up; I couldn't check the linked PRs, commits or source code myself.
- The author ran this against a live public repo. The post doesn't say whether the maintainer agreed to it beforehand.

## What this means for an FDE

- **"The model never saw it" is no defence.** Agent tooling runs code at startup, before any prompt-injection filter or model guardrail.
- **Least privilege means the token holder decides.** A proxy that forwards anything correctly signed only moves the token, it doesn't limit it.
- **For my ServiceNow agents:** the service account should be scoped to the actions each workflow needs, and the service that holds it should check each request against the ticket it belongs to, not trust whoever can sign.
- **Interview story:** walk through the four steps, then the table above. It shows both attack and defence thinking in two minutes.
