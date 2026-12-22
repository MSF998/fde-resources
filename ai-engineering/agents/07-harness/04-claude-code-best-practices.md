# Running Claude Code unsupervised

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Learn these first:** [Git and GitHub beyond the basics](../../production/git-and-github-beyond-basics.md), [Testing beyond unit tests](../../production/testing-beyond-unit-tests.md), [Authorising agent actions](../../safety/authorising-agent-actions.md). The full order is in the [prerequisites tree](../../learning-tree.md#the-prerequisites-tree-note-by-note).

**Source:** Lydia Hallie, ["Rethinking Claude Code best practices"](https://claude.dev/blog/rethinking-claude-code-best-practices/), Claude blog, Playbooks (2026-12-16)

**You are here:** stage 7 of 8 in the [agents flow](../README.md#the-flow), part 3 of 4 in the [harness flow](./README.md#the-flow). Before this: [Claude Code as a harness](./02-claude-code.md). Next: [build an agent loop](./06-build-an-agent-loop.md).

*Question this note answers: when I stop watching every step, what keeps the code good and the session safe, and which part of the harness does each job?*

```mermaid
flowchart LR
    A["1. The shift: prompt to setup"] --> B["2. Steering"]
    B --> C["3. Approving"]
    C --> D["4. Checking"]
    D --> E["5. Orchestrating"]
    E --> F["6. Applying it as an FDE"]
```

The [previous note](./02-claude-code.md) named the parts of Claude Code. This one is about how to set those parts up so a session can run for hours without you. It also updates some of the advice in that note, which came from earlier in the year.

## 1. The shift: prompt to setup

Earlier in the year **you were in the loop**: you approved most tool calls, told the model to keep going and wrote IMPORTANT in CLAUDE.md. Now models understand intent and run for hours, many sessions run in parallel, some in the cloud, and some start other sessions.

Steering, approving and checking still have to happen. When you step out, one of three things has to take over:

| Who takes over | Example |
| --- | --- |
| **The model** | It understands what you meant without step-by-step instructions |
| **The harness** (Claude Code) | Auto mode, deny rules, hooks |
| **The environment** (laptop, sandbox, cloud machine) | What a command can read, write and reach |

The article asks two questions: how do we keep code quality high, and how do we keep unsupervised sessions safe? Its answer has four parts.

| Job | Who used to do it | Who does it now |
| --- | --- | --- |
| Steering | You, through long prompts | The model, with a short CLAUDE.md |
| Approving | You, click by click | Auto mode |
| Saying no | You | Deny rules and the environment |
| Checking | You, reading the diff | Tests, hooks, CI and a fresh reviewer |
| Starting sessions | You | You, or a coordinator session |

## 2. Steering: remove instructions

**Old advice:** heavy emphasis and step-by-step instructions in CLAUDE.md. Older models needed it.

**Now:** heavy emphasis causes **overreach**. `IMPORTANT: always use the auth helper` makes the model use the helper where it does not belong.

| Remove from CLAUDE.md | Why |
| --- | --- |
| Descriptions of the code, such as folder structure | Claude reads the code, and descriptions go stale |
| "Think hard", "be thorough" | Use the effort setting |
| IMPORTANT and MUST in capitals | Applied too broadly. Write the rule as a normal sentence |
| Step-by-step procedures | Put a real procedure, such as a release, in a skill |
| Fixes for old mistakes | Probably made by a different model. Test whether they are still needed |
| Anything a tool can check, such as formatting | A linter or hook enforces it every time |

What stays: only what Claude cannot see from the code, such as an undocumented legacy dependency or the exact test command.

- **Give the reason.** "Use the auth helper in API routes, because it refreshes expired tokens" also tells Claude where the helper does not apply.
- **A rule in a prompt is a suggestion.** If it truly cannot be broken, make it a deny rule, a hook or a CI check. This is the same point as [hooks for guardrails](./02-claude-code.md#3-tools-mcp-hooks-permissions).
- **Audit on every model change.** `/doctor prompt-audit` checks CLAUDE.md and skills against the current model and proposes removals. `/context` shows how much room CLAUDE.md takes.

## 3. Approving: auto mode, deny rules, sandbox, cloud

Four layers, each catching what the one before cannot.

```mermaid
flowchart LR
    CALL["Tool call"] --> DENY["Deny rules: blocked before anything else"]
    DENY --> AUTO["Auto mode classifier: allow, block or ask"]
    AUTO --> SBX["Sandbox: limits what the command can read, write, reach"]
    SBX --> CLOUD["Cloud machine: your secrets are not there at all"]
```

### Auto mode

**Old:** approve nearly every edit and command, or turn checks off with `--dangerously-skip-permissions`.

**Now:** auto mode is the default (since August). A separate **classifier** model reviews every action except reading and editing project files.

- It allows safe actions: running tests, installing from the lock file.
- It blocks force pushes or `git reset --hard` unless you asked for them.
- After three blocks in a row, or twenty in total, it asks you.
- Article's numbers: in a study of 1,053 testers, about 14% caught a planted dangerous command in a permission prompt. Auto mode blocked 89%. That says people are bad at reviewing prompts. It does not say how often such commands happen. **Review high-stakes changes, such as production infrastructure, yourself.**

Clean up old "Yes, and don't ask again" allow rules (`/permissions` or `.claude/settings.local.json`). Broad ones like `Bash(*)` are ignored by auto mode, but specific ones still skip the classifier, and `Bash(git push *)` also matches `git push --force`.

Tell auto mode what you trust with `autoMode` in `~/.claude/settings.json`: `environment` (trusted repos, buckets, domains), `allow`, `soft_deny` (blocked unless asked for), `hard_deny` (always blocked). Each entry is a plain sentence. Keep `"$defaults"` in each list, or your list replaces the built-in rules. `/auto-mode-setup` drafts it and `claude auto-mode critique` flags vague rules.

Auto mode reviews what Claude **wants to do**. It does not make an untrusted repo or package safe.

### Deny rules: for what you cannot undo

Deny rules are enforced by the harness **before** the classifier. A matching call is blocked and the classifier never sees it.

**The one question:** if Claude gets this wrong once, can I take it back? A wrong edit can be reverted, so leave it to the model. Lost uncommitted work or a key printed in the transcript cannot, so those get rules.

```json
{
  "permissions": {
    "deny": [
      "Read(/.env)",
      "Bash(git * --hard*)",
      "Bash(git checkout -- *)",
      "Bash(git clean *)",
      "Bash(gh pr merge *)"
    ]
  }
}
```

Limits to remember:

- Bash rules match the **command text** only. `Bash(git checkout -- *)` blocks `git checkout -- .` but not `git checkout .` or `sh -c '...'`.
- A Read rule covers `cat` or `head` only when they name the file. `grep -r` or a script can still print it.
- `Read(/.env)` covers the repo root only. `Read(.env)` covers nested files.
- Start Claude from the repo root or the repo's `.claude/settings.json` is not loaded.
- A rule said in chat ("don't push until I've seen it") can be lost at compaction.
- `/rewind` undoes Claude's file edits, not changes a shell command made.

Put home-directory rules such as `Read(~/.ssh/**)` and `Read(~/.aws/**)` in personal settings.

### Sandbox: for what the command runs

**The gap:** a deny rule sees `npm test`, not the dependency `npm test` runs. That dependency can read `.env` or send data out. You cannot deny `npm test`, because Claude needs it to check its work.

**The fix:** `/sandbox`. The operating system limits what every process the command starts can read, write and reach.

| A dependency tries to | Without sandbox | With sandbox |
| --- | --- | --- |
| Open `.env` | Works | Blocked by the deny rule |
| Write outside the project | Works | Blocked, except the temp folder |
| Send data to a server | Works | Blocked unless the host is allowed |
| Read SSH keys | Works | Blocked by default |
| Read tokens exported in your shell | Works | Still works until you add a rule |

Recommended settings: `enabled: true`, `autoAllowBashIfSandboxed: false` (commands still go through rules and the classifier), `allowUnsandboxedCommands: false` (no retry outside), `failIfUnavailable: true`, and `credentials.envVars` to strip named tokens before a command runs.

- **It is not a security boundary.** Malicious code may escape, and by default it can read much of the machine.
- A cloned repo's `.claude/settings.json` can loosen these, so read it after cloning.
- Git over SSH stops working. Use HTTPS or a repo-scoped token. Linux needs `bubblewrap` and `socat`. Native Windows has no sandbox.
- Test it: run with the sandbox on and ask Claude to `touch ../hello.txt`. It should fail.

### Cloud sessions: for long runs

**The limit:** the sandbox covers shell commands only. Claude's file tools, MCP servers and hooks still run on your machine.

**The fix:** a cloud session runs on its own machine with a fresh clone. Your `.env`, SSH keys and GitHub token are not there. It keeps running with the laptop closed (`claude --cloud "..."`, after pushing the branch).

| Environment setting | What goes in it |
| --- | --- |
| Network access | None, Limited (default: package registries and GitHub) or Full |
| Setup script | Tools to install before Claude starts. Cached |
| Environment variables | Config and test values. **Claude can read them, so no real secrets** |
| Network secrets | API keys added after the request leaves the machine, so Claude uses them without seeing them |

Use the smallest-scoped keys, protect the default branch first, and for private code turn off package managers and allow only the domains you need. Your personal `~/.claude/settings.json` stays on your laptop.

## 4. Checking: pass or fail, not "looks done"

Without you reading every change, runs drift. "Move auth to the new API" can end with the old API still in place, only new logins moved, or everyone logged out. A check that **passes or fails** (tests, a build, a screenshot) forces Claude to find another way when it fails.

### Write the tests first

Before any code changes, have Claude write **acceptance tests** that define done from the user's side. You review the tests, which are shorter than the diff.

| Test type | What it does |
| --- | --- |
| End-to-end | Walks a real flow |
| Property | Generates many inputs to check rules that must always hold |
| Differential | Runs old and new code on the same inputs and compares. Good for migrations |

Once you approve them, deny edits to them: `"Edit(/tests/acceptance/**)"`. Otherwise Claude can "fix" a failure by changing the test.

**Let Claude run the app:** a `verify` skill at `.claude/skills/verify/SKILL.md` says how to start the app, load test data and check a change like a user would. It is still only instructions, so Claude can skip it.

### Run the checks in a Stop hook

A prompt such as "show me the output" can be forgotten in a long session. A **Stop hook** runs when Claude tries to finish.

| Exit code | Result |
| --- | --- |
| 0 | Passed. Claude stops |
| 2 | Failed. Claude reads stderr and carries on |
| 1 or anything else | Treated as a broken hook. Claude finishes anyway |

**The trap:** a failing test usually exits 1, which Claude Code reads as a broken hook, not a failure. Convert it:

```bash
#!/bin/bash
# .claude/hooks/on-stop.sh
[ "$CLAUDE_CODE_REMOTE" = "true" ] || exit 0   # hooks run outside the sandbox, so only in the cloud
cd "$CLAUDE_PROJECT_DIR" || exit 2
bash scripts/check.sh >&2 && exit 0
echo "Checks failed"
exit 2
```

Cap the retries (the article's version gives up after three), so failing code can still slip past. Rerun the checks before merging. Hooks are cancelled after ten minutes, so move slow checks to CI.

### Same CI on every PR, protected

Every session ends in a PR, so CI runs the same checks on all of them, and **auto-fix** lets Claude answer failed checks and review comments.

Claude could edit the checks to pass, so protect them:

- **CODEOWNERS** on `.github/`, `.claude/`, `scripts/check.sh`, `tests/acceptance/` and build config.
- **Branch rules:** require a PR, the CI job by name, a code owner review, resolved conversations and an up-to-date branch. Apply to admins, dismiss approvals on new commits, take yourself off the bypass list.
- Do not put the CI job behind a condition, because a **skipped job counts as passed**.

### A fresh reviewer on every PR

CI catches only what it was written to catch. Every PR gets a Claude review first, from a **separate session with fresh context**, and a second group of agents checks each bug it reports.

Split the PR work three ways:

1. A fresh agent finds problems (`/code-review`, Code Review, `/security-review`).
2. The PR's own agent fixes them, since it has the context.
3. Branch rules decide whether it merges.

A `REVIEW.md` tells the reviewer what failure means in this repo, asks for a file and line as evidence, and **caps nits at five**. Without the cap Claude fixes every nit. One PR went through more than fifty review rounds overnight.

| Change | Human review |
| --- | --- |
| Docs or copy | None, once automated review and security checks pass |
| Ordinary product change | One person |
| Riskiest change | Two people, enforced through CODEOWNERS |

## 5. Orchestrating: one session starts the others

Instead of starting many sessions by hand, one **coordinator** session splits the work, starts a **thread** per task in the cloud, and reports back. Threads watch their own PRs. This is the [orchestrator and specialist](../06-several-agents/01-multi-agent-systems.md) pattern, run by the harness.

**The catch:** project threads do **not** load the repo's deny rules or hooks. So CI and review have to catch what those would have caught.

| | Your machine | Cloud session | Project thread |
| --- | --- | --- | --- |
| CLAUDE.md | Yes | Yes | Yes |
| Auto mode | Default | Usually | Default |
| Repo deny rules and hooks | Yes | Yes | **No** |
| Repo skills | Yes | Yes | Usually |
| CI on the PR | Yes | Yes | Yes |

Setup order:

1. Merge `scripts/check.sh` and the `verify` skill to the default branch first, since threads start from it.
2. Give the project's cloud environment only the secrets and hosts every thread may use.
3. Project instructions say what done means (check script passes, verify skill followed, output included), which tests and files are off limits and why, and what to ask about first (deploys, messages). These are prompts, not enforcement.
4. Have the coordinator propose threads before starting them: at most three at a time, no two touching the same files. Nothing enforces the three.

Sessions can also start from schedules or events, such as a failed nightly build.

## 6. Applying it as an FDE

At a client, the same layers answer the security questions before they are asked.

| Client worry | Layer that answers it |
| --- | --- |
| "Will it push to production or delete data?" | Deny rules for anything irreversible, `soft_deny` for production deploys, branch protection |
| "Can it read our secrets?" | Read deny rules, sandbox `credentials.envVars`, cloud sessions with network secrets |
| "Will it send our code somewhere?" | `hard_deny` for third-party services, sandbox network allowlist, Limited network in the cloud |
| "How do we know it works?" | Acceptance tests written first, Stop hook, the same CI on every PR |
| "Who approves?" | CODEOWNERS and branch rules, tiered by risk |

My rules of thumb:

- **Reversible goes to the model, irreversible goes to a rule.** Same split as idempotency in [making agents robust](../04-keep-it-alive/01-making-agents-robust.md).
- **Anything that must hold goes in code, not prose.** A hook, a deny rule or CI, never only CLAUDE.md.
- **Review the tests, not the diff.** Approve a small set of acceptance tests, lock them, then let the run go.
- **Re-audit CLAUDE.md on every model change**, the same habit as re-running evals on a model swap.

**Interview line:** "Running coding agents unsupervised moved the work from the prompt to the setup. A short CLAUDE.md steers. Auto mode approves, deny rules block what can't be undone, and a sandbox or cloud machine limits what commands can reach. Tests written first, a Stop hook and protected CI check the result, and a fresh-context reviewer reads every PR."

## Next

**Next: [build an agent loop](./06-build-an-agent-loop.md)** (part 4 of 4). It builds the loop by hand.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What changed in Claude Code best practice? | From the prompt to the setup: rules, sandbox, checks and CI do what you used to do by hand |
| Why remove IMPORTANT from CLAUDE.md? | Newer models apply it too broadly. Write a normal sentence with the reason |
| What belongs in CLAUDE.md? | Only what Claude cannot see in the code, such as the exact test command |
| What does auto mode do? | A classifier model approves safe actions and blocks risky ones unless you asked |
| Deny rule or classifier, which runs first? | The deny rule. A match is blocked before the classifier sees it |
| When does something need a deny rule? | When one mistake cannot be taken back |
| Why a sandbox if you have deny rules? | Deny rules see the command text, not what the command's dependencies do |
| Why a cloud session if you have a sandbox? | The sandbox covers shell commands only. File tools, MCP and hooks still run locally |
| Why exit 2 in a Stop hook? | Exit 2 sends Claude back to fix it. Exit 1 is read as a broken hook |
| How do you stop Claude editing the tests to pass? | Deny edits to the acceptance tests, and CODEOWNERS on them |
| Why a fresh reviewer? | The writing session shares its own blind spots. Fresh context does not |
| Why cap nits in REVIEW.md? | Without it Claude fixes every nit, adding commits and review rounds |
| What do project threads not inherit? | The repo's deny rules and hooks, so CI and review must cover them |

## Notes

- **Updates an earlier note:** the [previous note's](./02-claude-code.md#7-a-fast-moving-target) "use sub-agents, CLAUDE.md and many skills" advice is the early-year stance this article moves away from. Both agree a busy CLAUDE.md hurts newer models.
- **Added by me:** the stage line, both diagrams, the "who takes over" and "who does it now" framing as tables, section 6 (client worries and rules of thumb), the interview line and the Q&A.
- **Not verified:** the study figures (1,053 testers, 14% versus 89%), the auto mode thresholds (three in a row, twenty in total), the ten-minute hook timeout and the three-thread limit. They are the article's. Commands and setting names (`/doctor prompt-audit`, `/auto-mode-setup`, `claude --cloud`, `autoMode`) change between releases, so check the docs before using them at a client.
- **Left out:** the embedded videos, most example prompts, the full setup prompt that audits a repo against all ten areas, plan availability details, the Claude Ship and Claude Tag product details, and the related posts.

---

[Harness Engineering](./README.md) · [Home](../../../README.md)
