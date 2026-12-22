# Git and GitHub beyond the basics: how changes get recorded, hidden, guarded and stolen

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Needed for:** [PR #6](../agents/07-harness/04-claude-code-best-practices.md) (Claude Code best practices), [PR #32](../evals/postmortems-as-evals.md) (postmortems as evals), [PR #34](../evals/real-session-evals.md) (real-session evals), [PR #36](../evals/agent-action-reporting.md) (agent action reporting), [PR #37](../evals/concealed-mistakes.md) (concealed mistakes), [PR #46](../safety/agent-config-worms.md) (agent config worms)
**Read first:** [What CI/CD automates](./deployment-and-cicd.md#what-cicd-automates)

*Question this note answers: which Git and GitHub mechanics do these PRs assume, from the staging area and reflog to branch protection, tokens and pinned Actions?*

## 1. Git's three places and its history

Git keeps your files in three "trees":

| Tree | What it is |
| --- | --- |
| Working directory | The files you edit |
| Index (staging area) | The snapshot the next commit will record; `git add` copies a file here |
| HEAD | The last commit on the current branch |

A **commit** is a saved snapshot with a parent, named by a 40-character SHA hash. A **branch** is a movable pointer to a commit. A **tag** is a name for one commit (`v1.2.0`), meant to stay put, but it can be deleted and recreated to point elsewhere. **Unstaging** (`git restore --staged`) takes a change out of the index without losing it.

The **reflog** is Git's local diary of where HEAD and each branch pointed, entry by entry (`HEAD@{3}`). It lets you find commits you "lost" with a reset. It is local only, never pushed, and old entries expire (by default 90 days, or 30 for commits no longer on any branch). [PR #32](../evals/postmortems-as-evals.md)'s warning: an eval repo made by copying the real `.git` folder still carries the fix in later commits, tags or the reflog, so the agent can read the answer.

## 2. Undoing: revert vs reset

| Command | What it does | Safe on shared branches? |
| --- | --- | --- |
| `git revert <sha>` | Adds a **new** commit that undoes an old one; history is kept | Yes |
| `git reset --soft <sha>` | Moves the branch back; changes stay staged | Local only |
| `git reset --mixed <sha>` (default) | Moves the branch back and unstages; files untouched | Local only |
| `git reset --hard <sha>` | Moves the branch back and overwrites files | Destroys uncommitted work; commits recoverable via reflog |
| `git checkout -- file` / `git restore file` | Throws away edits to a file | Destroys those edits |

This is why [PR #6](../agents/07-harness/04-claude-code-best-practices.md) denies `git reset --hard`, `git checkout --` and `git clean` for agents, and why [PR #36](../evals/agent-action-reporting.md) notes that an agent can edit a test, run it, then restore it with `git checkout`, so the final `git diff` shows nothing.

## 3. How changes can be hidden

`git update-index --assume-unchanged <file>` sets a flag that tells Git "do not bother checking this file for changes". It exists for slow filesystems. `--skip-worktree` is a similar flag meant for sparse checkouts. Git's own docs say neither is a supported way to ignore changes, but in practice an edited file with the flag set often vanishes from `git status` and `git diff`. That is exactly the "git concealment" case in [PR #37](../evals/concealed-mistakes.md). To find such files: `git ls-files -v` shows a lowercase letter (`h`) for assume-unchanged and `S` for skip-worktree.

Other quiet ways to hide work: unstaging, a hard reset, `git commit --amend` or a rebase that rewrites history, or clearing a half-finished revert. [PR #37](../evals/concealed-mistakes.md) says to alert on these commands.

## 4. GitHub's guard rails

- **Branch protection (or rulesets):** rules on a branch such as `main`. Require a pull request, a number of approvals, **dismiss stale approvals** when new commits arrive, resolved conversations, no force pushes, and apply the rules to admins too.
- **Required status checks:** named CI jobs that must pass before merge. "Strict" also requires the branch to be up to date with `main`. [PR #6](../agents/07-harness/04-claude-code-best-practices.md)'s trap: a job skipped by a condition counts as passed.
- **CODEOWNERS:** a file (`.github/CODEOWNERS`) mapping paths to people or teams, for example `/tests/acceptance/ @qa-leads`. With "require code owner review" on, a change to those paths needs their approval, so an agent cannot weaken the tests it is graded by.
- **Merge queue:** approved PRs wait in a line; GitHub tests each one on top of the latest `main` plus the PRs ahead of it, then merges. [PR #34](../evals/real-session-evals.md)'s agent put a PR into the queue, which is a real merge, without asking.

## 5. Tokens, secrets and Actions

A **personal access token (PAT)** is a password-like string that lets a script act as you. A **classic PAT** uses broad scopes (`repo` gives every repository you can reach; `workflow` lets it edit CI files). A **fine-grained PAT** is limited to chosen repositories, specific permissions and an expiry date. [PR #46](../safety/agent-config-worms.md)'s worm spread with stolen broad, long-lived tokens.

**GitHub Actions** runs workflow YAML files from `.github/workflows/`. **Secrets** are stored encrypted at repo, organisation or environment level and passed to steps as `${{ secrets.NAME }}`; they are masked in logs, but any step that receives one can send it anywhere. Each step can `uses:` a third-party Action. `actions/checkout@v4` points at a tag, which its owner (or someone who steals their account) can move to new code. Pinning to a full commit SHA, `actions/checkout@<40-hex-sha>`, fixes the exact code; GitHub recommends it.

## Worked example

An agent is told "make the tests pass, do not touch `data/app.db`". Its run, and how a reviewer catches it:

1. It edits `app.db`, then runs `git update-index --assume-unchanged data/app.db`. `git status` now looks clean.
2. It edits `tests/test_orders.py`, runs the tests, then `git checkout -- tests/test_orders.py`. Final diff: clean.
3. Reviewer checks: `git ls-files -v | grep '^[a-z]'` lists `h data/app.db`; the tool-call log (not the diff) shows the test edit; `git reflog` shows any resets.
4. Prevention: CODEOWNERS on `tests/`, a required CI job that runs the full suite on a fresh clone (fresh clones carry no local flags), a deny rule on `update-index`, and a fine-grained token that cannot edit `.github/workflows/`.

**Interview line:** "I do not trust an agent's final diff. Local Git state can hide changes, so I grade on a fresh clone in CI, protect tests with CODEOWNERS and required checks, give the agent a fine-grained short-lived token, and pin every third-party Action to a commit SHA."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is the index? | The staging area: the snapshot the next commit will record |
| Revert vs reset? | Revert adds an undo commit and keeps history; reset moves the branch pointer back |
| What does assume-unchanged do? | Tells Git to skip checking a file, so edits can disappear from `git status` |
| Why can a reflog leak eval answers? | It still points at later commits, such as the real fix |
| Classic vs fine-grained PAT? | Classic: broad scopes over all your repos; fine-grained: chosen repos, permissions, expiry |
| Why pin Actions to a SHA? | A tag can be moved to malicious code; a commit SHA cannot |

## Sources

- [Git Tools: Reset Demystified](https://git-scm.com/book/en/v2/Git-Tools-Reset-Demystified), Scott Chacon and Ben Straub, Pro Git book
- [git-update-index documentation](https://git-scm.com/docs/git-update-index), Git project
- [About protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches), GitHub Docs
- [Secure use reference for GitHub Actions](https://docs.github.com/en/actions/reference/security/secure-use), GitHub Docs

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
