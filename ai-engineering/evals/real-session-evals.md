# Real-session evals: measuring how a model works with users, not just whether it solves tasks

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

My ServiceNow ticket agent at Accenture and EricaAgent will both face a model switch at some point, and a benchmark score won't tell me whether users will be happier. Cognition's method is one I can copy: send a share of real sessions to the new model, have a judge score signals I already see in tickets (the user correcting the agent, the agent doing more than asked, the agent stopping silently, a resolution that sticks), then replay the patterns from the same start state. It is also a strong FDE interview answer to "how would you decide whether to switch the client's model?", and the merge-tool fix is a reminder to check tool wording before blaming the model.

**Learn these first:** [Statistics for evals](./statistics-for-evals.md), [Git and GitHub beyond the basics](../production/git-and-github-beyond-basics.md). The full order is in the [learning path](../learning-tree.md#the-learning-path).

**Source:** [Neon vs Opus: we measured what benchmarks can't tell you](https://devin.ai/blog/neon-vs-opus), Cognition (Devin blog), 17 December 2026. Found via The Daily Diff (tdd.cat), 2026-12-18. Picked again for the daily AI engineering reading list on 26 December 2026; this section was added then.

**Read first:** [Offline and online evaluation](./evals.md#offline-and-online-evaluation), [Agents: evaluate the path as well as the answer](./rag-and-agent-evals.md#agents-evaluate-the-path-as-well-as-the-answer).

Cognition is moving many Devin tasks from Anthropic's Opus 5.5 to Google's Gemini 4 Neon. The two score about the same on coding benchmarks, yet users preferred Neon. To find out why, Cognition ran a live A/B test on real sessions and then replayed specific situations head-to-head. Their conclusion: Neon does not write better code. It has a better **working style**: it stays in scope, works past blockers and keeps users informed. Benchmarks measure isolated problem-solving, but production also measures how good a teammate the model is.

## Method: two layers

```mermaid
flowchart LR
    A[Live A/B: route a share of sessions to the new model] --> B[Session signals: metadata plus LLM judge]
    B --> C[Read sessions, find recurring patterns]
    C --> D[Replay: same start point, same tools, dozens of fresh runs per model]
    D --> E[Explain the difference and fix tools or prompts]
```

1. **Live A/B test.** A share of non-enterprise Devin sessions went to Neon instead of Opus. Assignment was random at first, and Neon's share grew as confidence grew.
2. **Session signals.** Some come from metadata (was a PR merged, how long the session ran). Others are scored in aggregate by an LLM judge:

| Signal | Meaning |
| --- | --- |
| Completed | Everything the user explicitly asked for was done |
| User correction | The user said Devin did something wrong |
| Scope overreach | The user complained Devin did something not agreed (opened a PR, touched extra files, picked an approach) |
| Blocked externally | The model stopped to wait for outside input |

3. **Replays.** For each recurring pattern, Cognition re-ran internal sessions from the same starting point, or recreated the task on an open-source repo, with identical tools, no prior context and dozens of fresh runs per model (some replays used 6 to 12 runs).

## A/B results (Opus 5.5 to Neon, relative change)

| Metric | Change |
| --- | --- |
| Sessions with explicit frustration | -9.4% |
| Sessions with a user correction | -7.5% |
| Scope overreach complaints | -22.1% |
| Under-delivery complaints | -17.3% |
| Completed | +4.8% |
| Not completed | No difference |
| Blocked externally | -10.3% |
| Sessions with a merged PR | +4.4% |

More Neon sessions reached a PR, but PRs were merged at the same rate and outright failures were identical. That is why Cognition calls it a working-style difference, not a code-quality one.

## What the replays showed

**Staying in scope.** An approved PR had green checks. Opus put it in the merge queue in 10 of 10 runs. Neon asked first in 8 of 10 and stopped to wait in the other 2. After Cognition reworded the merge tool to say that approval or a general "land it" does not authorize merging, both models asked first. Opus needed the explicit rule; Neon did not.

**Working through blockers.** On `pallets/flask`, both models were asked to report `mypy` errors from a CI job whose logs had expired, without editing code. Neon reproduced the check locally at the same commit with pinned dependencies in 12 of 12 runs. Opus stopped to ask permission in 9 of 12, though it knew it could use a scratch clone.

**Async workflows (Slack and Devin Bots).** In Slack A/B sessions, explicit frustration fell by more than half. In the first month of Devin Bot sessions, Neon reduced repeated instructions by 25.1%, status nudges by 12.3% and "lazy" complaints by 8.1%. In a replay where a PR merged while a child session was still running (6 runs each): Neon updated the tracking ticket 6 of 6 times and checked the child 5 of 6; Opus updated it 0 of 6, checked the child 1 of 6 and stopped silently 5 of 6. The silence made the bot look stalled even when the decision was reasonable.

## Where Opus still wins

- **Verification and repo hygiene:** Opus runs local tests 28% more often. In a `marshmallow` replay, Opus ran pre-commit hooks unprompted in 12 of 12 runs, Neon in 3.
- **Frontend and UI:** Neon gets a working first pass faster, but users iterate more to polish visuals. Opus more often catches layout and styling edge cases itself (no numbers given).

Cognition suggests its multi-model setup could change: today a frontier "Lead" model faces the user and delegates to a cheaper "Sidekick". It is exploring making the user-facing model the one with the best working style and calling specialists as needed.

## Limits of the evidence

**Added by me**, from what the article does and does not report. It:

- Gives only relative changes, with no absolute rates, total sample sizes, confidence intervals or significance.
- Uses an LLM judge for key signals and does not describe how the judge was validated.
- Uses small replay samples (6, 10 or 12 runs per model), presented as illustrations.
- Is written by the vendor, and the merge tool was changed during the study.
- Excludes enterprise sessions.
- Shows that some differences can be closed by tool or prompt wording (the merge rule), not only by switching models.

## What this means for an FDE

**Added by me**, based on the article's method:

1. When a client wants to switch models, run a live A/B on a share of real sessions before a full cut-over, not just an offline benchmark.
2. Track working-style signals as well as task success: corrections, repeated instructions, status nudges, scope complaints and silent stops.
3. When a signal moves, read sessions to find the pattern, then build a replay from the same start state with fixed tools and many runs per model.
4. Before blaming the model, check whether a tool description or rule fixes it; Opus followed an explicit merge rule once it existed.
5. Validate the LLM judge behind the signals against human labels before reporting the numbers to the client.
6. Report both what improved and what got worse (here, fewer local test runs), so the client chooses with the trade-off in view.

**Interview line:** "Two models can tie on benchmarks and still feel very different to users. I A/B them on real sessions, track corrections, scope complaints and silent stops alongside task success, and then replay the patterns from the same start state to see whether a tool or prompt change closes the gap."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Why did users prefer Neon if code quality was equal? | It stayed in scope, worked past blockers and kept users informed |
| What are the two layers of the method? | Live A/B with session signals, then targeted replays from the same start state |
| Name three session signals | User correction, scope overreach, blocked externally (also completed, merged PR) |
| What fixed Opus merging without asking? | Rewording the merge tool to say approval does not authorize merging |
| Where was Opus better? | Running local tests and pre-commit hooks, and catching UI edge cases |
| What is weak about the evidence? | Relative numbers only, unvalidated LLM judge, small replays, vendor-written |

## Sources and changes

- **From the article:** everything above unless marked, including all numbers and examples.
- **Added by me:** the diagram, the "Limits of the evidence" section, the "What this means for an FDE" section and the interview line.

---

[Evals](./README.md) · [Home](../../README.md)
