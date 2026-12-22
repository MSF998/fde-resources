# Unhobbling harnesses: remove structure the model no longer needs

**Source:** [Unhobbling agent harnesses](https://claude.dev/blog/unhobbling-agent-harnesses/), Lance Martin, claude.dev blog, 8 December 2026. Found via The Daily Diff (tdd.cat), 2026-12-14.

**Read first:** [Harness engineering: why a bare model is not enough](./01-what-a-harness-is.md#2-why-a-bare-model-is-not-enough), [Claude Code as a harness: context](./02-claude-code.md#2-context-prompt-claudemd-skills), [Build an agent loop: general tools](./06-build-an-agent-loop.md#4-general-tools)

A harness has to balance **adding structure** (rules, fixed workflows, narrow tools, budgets) against **getting out of the model's way**. Structure is usually added to patch a weakness. As models improve, the same structure over-constrains them and adds cost with no gain. The article calls the right amount the "goldilocks" zone and says it moves with each model generation: "yesterday's best practices" become "today's anti-patterns". For the Claude Code side of the same idea, see the Claude Code best practices note (PR #6).

All cost figures below come from the authors' own toy support-desk benchmark (cost per ticket and accuracy), where some anti-patterns were planted on purpose.

## Anti-pattern 1: patching gaps the model no longer has

| Pattern | Then | Now | Measured cost |
| --- | --- | --- | --- |
| **Verification rituals** ("double-check your work") | Older models declared work done without checking | Opus 5 and later check their own work unprompted | Re-looking up an order after every refund: +23% (1.59¢ to 1.95¢), no accuracy gain |
| **Redundant review steps** | An evaluator after each build stage | One final completion check | A reviewer on every tool call: +89% (1.81¢ to 3.42¢), no accuracy gain |
| **Reasoning scaffolds** (`<brainstorm>` tags, "think" tools) | Forced visible reasoning | Interleaved thinking since Claude 4 | With Opus 5.5, asking it to write out its reasoning "may even cause a request to be declined" |

## Anti-pattern 2: telling the model how to solve the problem

- **Fixed process guidance.** Claude Code removed over 80% of its system prompt for Opus 5 and Fable 5 with no measurable loss on coding evals. A rule to avoid code comments became an instruction to match the surrounding code's "comment density, naming, and idiom". In the author's words, "the change moved judgment from the prompt to Claude".
- **Narrow tools.** A single-purpose tool helps a weak model but "can become a ceiling because its author decides in advance what it can do".
- **Mis-calibrated sub-agents.** Requiring Claude to send fact-finding to a specialist, instead of offering one, raised cost 55% (1.63¢ to 2.52¢), because the specialist ran its own lookups and Claude repeated them.

**Case study: formalising Fermat's Last Theorem.** The first run used a platform that fixed how agents split and tracked work. A later run gave a team of 1,000 agents only general tools (git and a shared SQL database). Claude created its own tables for announcements, assignments, notes, subtasks and finished work. It finished faster and used one third of the output tokens. In a 30-hour run the database saw 36,612 writes and 311,734 reads, and the notes table alone had 20,625 writes and 177,177 reads.

## Anti-pattern 3: hiding or distorting resource signals

"Claude can't plan around a limit it can't see, and a limit that's too small stops the work early."

- **Undersized budgets.** A 6,000-token budget for a 12-ticket shift, with a visible countdown that nothing enforced. As it ran low, Claude wrote hand-off notes that nothing picked up, and resolved 41% of late-shift tickets (37 of 90). With 40,000 tokens it resolved 100% (90 of 90).
- **No sense of time.** Without an elapsed-time clock the model may start work it cannot finish, or stop with time left to verify. Opus 5.5 is "highly responsive to elapsed time" when shown it.
- **Boosters.** IMPORTANT, MUST and CRITICAL are now "a secondary, uncalibrated effort signal". "Be extra careful on every ticket" added refund-history checks and +11% cost (1.59¢ to 1.77¢). Use the API's `effort` parameter instead. (The robustness note records that uppercase changes behaviour. This article says the change is now mostly unwanted cost.)

```mermaid
flowchart LR
    A[Weak model] -->|add structure| B[Goldilocks zone]
    B -->|model improves| C[Over-constrained:<br/>extra cost, no gain]
    C -->|audit and remove| D[New goldilocks zone]
```

## The checklist

| Area | Do | Avoid |
| --- | --- | --- |
| Verification | Check finished work against clear completion criteria, send specific failures back, cap retries | Intermediate and redundant review |
| Effort | Use the effort parameter. Raise effort before adding instructions | Boosters, scripted reasoning |
| Process | Give the goal, the reasons and completion criteria. For rules you keep, say when and why they apply | Prescribed steps unless order or completeness matters, stale rules |
| Tools | General tools with simple interfaces (shell, SQL). Keep narrow tools that enforce a boundary or test well | Overlapping single-purpose tools |
| Multi-agent | Explain when delegation is worth it. Let the model split work by the context each part needs | Mandatory delegation, fixed roles that mirror an org chart |
| Resources | Show real time and token limits. Say whether to finish fast or use what's available. Keep hard limits as backstops and keep required approvals | Limits that are too small |

The article also recommends a tool the agent can use to **report problems** in unattended runs (a missing file, a failing credential, a tool failing silently).

**Audits.** The guidance ships as audit commands in the `claude-api` skill (a prompt audit and a harness audit). On the benchmark, with eight planted anti-patterns, the audits cut cost per ticket 23% (2.23¢ to 1.72¢) and lifted accuracy from 99.1% to 99.9%. The authors call these numbers illustrative.

## Limits

The benchmark is a toy, and some anti-patterns were planted. The guidance "may not apply to every harness", so run evals before and after and compare score and cost. Some structure stays justified: boundary-enforcing tools, hard limits as backstops, and required approvals.

## What this means for an FDE

1. **Re-audit the harness on every model upgrade.** Client prompts accumulate patches. Remove each one only when evals show no loss.
2. **Write goals and completion criteria, not step lists,** unless order matters for compliance.
3. **Prefer a few general tools** over many narrow ones, but keep narrow tools where they enforce a permission boundary (for example a read-only ServiceNow query tool).
4. **Show the agent its real budget and the time,** and keep a hard cap behind it.
5. **Replace capital-letter warnings with the effort setting** and measure the cost difference.
6. **Add a "report a problem" tool** to unattended agents so silent failures surface.

**Interview line:** "Harness structure has a shelf life. On each model upgrade I remove verification rituals, step-by-step scripts and boosters one at a time, keep boundaries and hard limits, and let evals on score and cost decide."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is the goldilocks zone? | The right amount of harness structure for the current model. It shifts as models improve |
| Cost of a reviewer on every tool call? | +89% per ticket with no accuracy gain in the toy benchmark |
| Why show the model its token budget? | It plans around limits it can see. A too-small budget cut late-shift resolution to 41% |
| What replaces MUST and CRITICAL? | The effort parameter |
| Which narrow tools should stay? | Ones that enforce a boundary or that testing shows are useful |
| How much of Claude Code's prompt was cut for Opus 5? | Over 80%, with no measurable loss on coding evals |

## Sources and changes

- **From the article:** everything above unless marked.
- **Added by me:** the table layouts, the diagram, the link back to the robustness note, the "What this means for an FDE" section (including the ServiceNow example) and the interview line. The article tells readers to update Claude Code and run the audit commands. I described the audits but did not run them.

---

[Harness engineering](./README.md) · [Home](../../../README.md)
