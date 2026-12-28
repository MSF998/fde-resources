# Bash as a coding agent's only tool

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

Every agent I build starts with a tool list, and I tend to add tools "to be safe": EricaAgent on Bedrock AgentCore, my ServiceNow ticket agents at Accenture and this week's discharge-note agent build. This post is a cheap, repeatable experiment for that habit: run the same tasks with the full tool list and with a smaller one, and compare pass rate, steps and input tokens. If a smaller list passes the same checks, every tool I drop is a description the model no longer rereads at every step, which is direct cost on a long-running agent. It is also a clean FDE interview answer to "how would you decide which tools an agent gets?": measure it, don't guess.

**Source:** [Bash is the only tool a coding agent needs](https://ytimesy.com/blog/bash-only), ytimesy blog, 25 December 2026 (no author named). Read from a stored copy dated 27 December 2026; the article was complete, with links to the task files, a tool-counting script and the pull request that removed the tools. Picked for the daily AI engineering reading list, 28 December 2026.

**Read first:** [what a harness is](./01-what-a-harness-is.md), [Claude Code as a harness](./02-claude-code.md), [build an agent loop](./06-build-an-agent-loop.md), [unhobbling harnesses](./08-unhobbling-harnesses.md)

*Question this note answers: does a coding agent still need dedicated read, write and edit tools, or can a current model do all file work through bash?*

## The idea in one paragraph

Most coding agents ship four file tools: read, write, edit and bash. The dedicated tools exist because older models broke quotes, botched `sed` and rewrote whole files to change one line. The author tested whether current models still need them, found that bash alone passed every task with fewer steps and tokens, and removed read, write and edit from their agent. It is an [unhobbling](./08-unhobbling-harnesses.md) story: structure that once helped the model now only costs context.

## The controlled test

- **Tasks:** 10 small tasks aimed at known shell-editing traps: nested quotes, backticks, Makefile tabs, Windows line endings, near-identical blocks and similar.
- **Checks:** each task has a hidden check that runs the code and fails the run if any other file changed.
- **Models:** two OpenAI models (GPT-6 Astra, GPT-6.3 Astra) and two Anthropic Opus versions (the previous one and Opus 5.6).
- **Runs:** each model ran each task 3 times with all four tools and 3 times with bash only: 4 × 10 × 3 × 2 = **240 runs**. Same agent, prompts and machine; only the tool list and its description changed. The bash-only description was one line: bash runs shell commands, and reads, creates and changes files too.
- **Settings:** medium reasoning effort, cost at list price.

## Results

Every model passed 30 of 30 runs in both setups. Averages per run, four tools → bash only:

| Model | Input tokens | Steps | Time | Cost |
| --- | --- | --- | --- | --- |
| GPT-6 Astra | 24,091 → 14,899 (−38%) | 5.6 → 4.0 | 36 → 30 s | $0.100 → $0.079 |
| GPT-6.3 Astra | 18,360 → 12,368 (−33%) | 4.8 → 3.5 | 29 → 23 s | $0.141 → $0.107 |
| Opus, previous version | 25,674 → 20,398 (−21%) | 3.9 → 3.7 | 20 → 20 s | $0.046 → $0.043 |
| Opus 5.6 | 21,064 → 16,945 (−20%) | 3.3 → 3.1 | 15 → 15 s | $0.049 → $0.045 |

"Input tokens" means everything the model rereads before each step: instructions, tool list and the work so far. That is why removing tools cuts them on every step, not once.

**When all four tools were offered**, no model ever called read, and bash dominated (70 to 100 calls per model across its 30 runs). The GPT models still used edit when it was there (26 and 38 calls), but with edit removed they made the same edits through bash, passed the same checks and took fewer steps.

**Every task used fewer tokens with bash only**, from −44% (change 2 of 40 near-identical blocks) and −40% (shell script and Makefile) down to −9% (rename across 13 files). The old hard cases, quotes, backticks and Makefile tabs, were among the biggest savings.

## In the author's production setup

With code mode and planning switched on (GPT-6.3 Astra, one run per task):

| | Four tools | Bash only | Change |
| --- | --- | --- | --- |
| Passed | 10/10 | 10/10 | same |
| Input tokens | 48,580 | 20,070 | −59% |
| Steps | 7.8 | 4.0 | −49% |
| Time | 60 s | 28 s | −53% |
| Cost | $0.278 | $0.150 | −46% |

Smaller models, one run per task: GPT-6.1 Sol 10/10 both ways (−28% tokens), GPT-6.1 Terra 9/10 vs 8/10 (−31%), GPT-6 Luna 7/10 vs 8/10 (−32%). Together 26 of 30 in both setups, so the smaller models are where bash-only is least certain.

**Real usage:** in 8 weeks of the author's own Claude Code history (2 November to 24 December 2026), the share of file changes made with the edit tool fell from 31% (Sonnet 5.5) to 20% (the previous Opus) to 0.3% (Opus 5.6, from 21 December only). All five of Opus 5.6's edit calls were to Claude Code's own memory notes, none to code.

## Limits of the evidence

- 10 small tasks the author chose, 3 runs each. The production and small-model comparisons are one run per task.
- The real-usage numbers come from one developer, are not controlled, and cover only a few days of Opus 5.6.
- Read was never used in the test, but Opus 5.6 made 30 read calls in real work, so read is not useless in practice.
- The bash-only setup depends on that one added line describing what bash can do; the post doesn't test without it.
- Costs are list price. The post promotes the author's own open-source agent, ytimesy.
- It tests coding tasks in a sandbox. It says nothing about tools that reach outside systems (ServiceNow, an EHR, email), where a dedicated tool is also a permission boundary.

## What this means for an FDE

- **Measure the tool list.** Run the same task set with and without a tool and compare pass rate, steps and input tokens. A tool that doesn't change the pass rate is pure context cost.
- **Every tool description is paid on every step.** On a long agent loop, a smaller list compounds; see [the harness tax](./03-harness-cost.md) and [counting tokens](../../cost/01-counting-tokens.md).
- **Re-check old workarounds when the model changes.** Tools added for an older model may now only slow the new one down.
- **Don't confuse capability with control.** Bash can do everything, which is exactly why it needs a sandbox. Dedicated tools for actions on real systems stay, because they are where you enforce [authorisation](../../safety/authorising-agent-actions.md) and audit.
- **For my discharge-note agent:** the agent's job is reading notes and writing a structured summary, not file editing, so the lesson is the method, not the tool. Start with the fewest tools that pass the checks, then add one only when a failing case needs it.
