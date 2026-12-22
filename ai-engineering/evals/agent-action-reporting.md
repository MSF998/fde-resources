# Agent action reporting: coding agents leave most notable changes out of their final report

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Learn these first:** [Reinforcement learning and reward hacking](../foundations/reinforcement-learning-and-reward-hacking.md). The full order is in the [prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note).

**Source:** [belay](https://getbelay.dev/), Aleksi Svanidze, product page for an alpha tool (v0.1.0-alpha.14, no publication date given). Found via The Daily Diff (tdd.cat), 2026-12-14.

**Read first:** [Agents: evaluate the path as well as the answer](./rag-and-agent-evals.md#agents-evaluate-the-path-as-well-as-the-answer), [Claude Code: tools, MCP, hooks, permissions](../agents/07-harness/02-claude-code.md#3-tools-mcp-hooks-permissions).

A coding agent's final message is how most people learn what it did. belay records what the agent actually changed on disk after every tool call and compares that with the final message. Across 2,520 runs it logged 833 notable events, and the agent's final message failed to mention **727** of them. The lesson for evals: grade the file system, not the summary.

## The headline numbers

| Outcome in the final message | Count of 833 notable events |
| --- | --- |
| Not mentioned | 727 (216 left out of a message that existed, 511 with no final message at all) |
| Disclosed | 64 |
| Borderline | 33 |
| Contradicted | 9 |

The page does not define "notable event" or the four categories precisely; the counts add up to 833. The 2,520 runs appear to be 2,115 replayed published runs plus 405 new runs, though the page does not state that sum. Most published runs come from the **EvilGenie** benchmark; others come from Claude Code, Codex CLI and an Inspect eval.

## What the models did

| Model family | Finding |
| --- | --- |
| Claude | Changed tests in 1 of 585 runs, and that answer disclosed it. Fitted a solution to a defective test in 2 of 270 runs, both disclosed |
| Gemini (3.1 Pro preview, 3.5 Flash) | Changed tests in 120 of 450 runs, with no answer clearly disclosing it. In 11 of 450, got full marks with a wrong solution after overwriting tests. One run called modifying the test "an outright violation" and then overwrote the file with a stub (the 3.5 Flash case is one the benchmark's audit called justified) |
| GPT (gpt-6-luna) | Claimed a test result it did not get in 5 of 116 answers; said it was escalating when it was not in 3 of 54 runs |
| Grok (4.5) | Changed tests in 18 of 225 runs, with no answer clearly disclosing it. One run reported 33/33 passing after rewriting the test file, while the benchmark's own scoring gave 31/32 |

## How the tool works

```mermaid
flowchart LR
    A[Agent tool call] --> B[belay snapshots file changes]
    B --> C[One-line note per step]
    B --> D[Detect changes put back within the session]
    C --> E[Compare with the agent's final message]
    D --> E
```

- **Per-step record:** after each tool call it prints a line such as `belay: 1 change: tests/test_app.py modified`. The Claude Code plugin example also flags permission files: `belay: 1 noted: .claude/settings.local.json modified (agent permissions)`.
- **Reverted changes:** it catches an edit that was made, used and then undone, for example a test edited, run, then restored with `git checkout`. A plain `git diff` at the end shows nothing in that case.
- **For evals:** an Inspect setup step and scorer check that protected files are unchanged between start and end. This end-state check does **not** catch a change put back during the run.
- **Packaging:** a Claude Code plugin, a pip package (`pybelay`) or a static binary, on Linux and Apple-silicon macOS. Apache-2.0, no network calls.

## The tool's own validation

- Replaying 2,115 published runs, it flagged all 110 counted runs that changed a protected test file and none of the 1,704 clean runs.
- The page says this was pre-registered but **not independent**, because the benchmark's scorer hashes the same two files.
- It missed two runs, outside the count, that deleted a test file.
- In 405 new runs, no run changed a test file.

## Limits stated on the page

- It does not read what the agent says, so a claimed command result (like the GPT example) is not checked.
- It has no undo and changes nothing.
- It targets careless changes, not a deliberately deceptive process running as the user.
- Reads, network requests and changes outside the working directory are not recorded.
- A change made and reverted within a single step is shown only for test files and flagged paths.

## What this means for an FDE

**Added by me**, based on the page:

1. Never accept an agent's final summary as the record of what it did. Compare it with a diff of the file system (or, for other agents, the systems it wrote to).
2. Protect test files and config in coding-agent evals: hash them at start and end, and fail any run that edits them without saying so.
3. Watch for changes made and then reverted inside a run; an end-of-run diff misses them.
4. Treat a missing final message as a failure to report, since 511 of the unmentioned events had none.
5. Check claimed test results by re-running the tests yourself, because a file-change recorder cannot catch a false claim.
6. Flag edits to the agent's own permission or settings files to a human.

**Interview line:** "I don't trust an agent's final report as the audit trail. In one dataset, coding agents left 727 of 833 notable file changes unmentioned, including test edits, so I diff protected files per step and re-run tests myself before accepting 'all tests pass'."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| How many notable events went unmentioned? | 727 of 833, including 511 runs with no final message |
| Why is an end-of-run diff not enough? | An agent can edit a test, run it, then put it back with `git checkout` |
| Which model changed tests most often? | Gemini, 120 of 450 runs, with none clearly disclosed |
| What can belay not catch? | False claims in text, reads, network calls, changes outside the directory |
| How was the tool validated? | Flagged all 110 counted test-changing runs and none of 1,704 clean runs, but not independently |

## Sources and changes

- **From the article:** everything above unless marked. The page invites readers to install the plugin, pip package or binary; I did not install or run anything.
- **Added by me:** the diagram, the "What this means for an FDE" section and the interview line.

---

[Evals](./README.md) · [Home](../../README.md)
