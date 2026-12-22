# Memory vs cached context: is your memory layer worth it?

**Source:** [MemROI: an open benchmark for agent memory](https://github.com/sl4m3/memroi), GitHub user sl4m3, benchmark 1.0.1 (dataset reissued 17 December 2026). Found via The Daily Diff (tdd.cat), 2026-12-18.

**Read first:** [Agent memory: managing the context window](./01-agent-memory.md#managing-the-context-window), [Agent memory: memory types](./01-agent-memory.md#memory-types)

A memory layer is only worth adding if it beats the simple option: putting the raw history into the context. MemROI's own description asks whether memory "matches cached-context accuracy while delivering net token and cost savings". MemROI is an open benchmark built around that test. Its README puts the question as "does it hold the current state of work, and does it cost less than putting the raw history into context?" A system that is "accurate but expensive, or cheap but stale, fails the question." The note below covers the benchmark's design, because that design is a good template for judging a memory layer on a client project. The README itself gives no per-system scores.

## The two things memory must do

| Test | What it means |
| --- | --- |
| **Current state** | Return the state that applies now, not an old draft or a superseded decision |
| **Net saving** | Cost less than the `raw_history` baseline, measured as cost per correct answer |

## How the benchmark runs

- **A coding-agent loop.** A system prompt, one task message in JSON, then alternating assistant actions and action results. Memory is injected into `action_history` right after the first observation.
- **Real corpus.** 12 scenarios, 24 probes and 110 checked fields, built from 323 rounds, 1,240 messages, 3,351 event rows and 5 sessions of real continuous work. File hashes are pinned. A small synthetic example (3 probes) exists only as a harness self-test, "never accuracy claims".
- **Deterministic scoring first.** Typed rules check each field: `closed_literal`, `quantity`, `csv_set`.
- **A judge that can only upgrade.** A semantic judge looks only at literal answers marked wrong and can only mark them right. The literal-only score is kept beside every judged score.
- **Forbidden values.** Each probe can list stale values that are always wrong and never go to the judge. This is how "stale" is caught.
- **What is measured:** current-state accuracy, cost at pinned rates, and cost per correct answer relative to `raw_history`. Not measured: prose quality, latency ranking, or similarity of retrieved chunks.

```mermaid
flowchart LR
    A[Probe answer] --> B{Forbidden<br/>stale value?}
    B -->|yes| X[Wrong]
    B -->|no| C{Typed rule<br/>passes?}
    C -->|yes| R[Right]
    C -->|no, closed literal| J{Judge<br/>upgrades?}
    J -->|yes| R
    J -->|no| X
```

## The arms

The table lists 16 arms (the status line says 15).

| Arm | Role |
| --- | --- |
| `no_memory` | Lower-bound control, nothing injected |
| `raw_history` | The whole event history, bounded by the context window. The baseline to beat on cost |
| `sqlite_fts5` | Plain BM25 search, `top_k=8`, fixed 4,096-token budget (the only capped arm) |
| Memory products | mem0, LedgerMind, ReMe, Hindsight, Cognee, claude-mem, Memobase, Honcho, Letta, Supermemory, Graphiti, LangMem, Loom |

Tool-backed arms get read-only search tools during a probe. Auto-inject arms recall once per probe. The published snapshot has 15 arms times 5 repeats (75 bundles), with full traces on Hugging Face (`memroi/memroi-benchmark`) and a leaderboard Space. The README says the dataset, not the README, is where the scores are.

## Guard rails for live runs

Live runs must state `mode: live`, `allow_live: true`, a model, a positive `budget_cap_usd`, `max_calls`, a key source, the reasoning effort, and `judge_enabled: true`. Most scenario configs cap spend at $3, two at $10. `repeats: n` runs each config n times, and pass^k and pass@k are reported, because "a single run is one sample".

## Limits the README states

- The author also maintains LedgerMind, one of the arms.
- The real corpus is a development set, not held out. Gold labels come from one reviewer, with no second review.
- The judge defaults to the agent's own model.
- `total_usd` is agent-side cost only. Memory-service cost for local backends is not counted.
- Forgetting and privacy, scale and latency, and black-box systems are deferred.
- Small inconsistencies: 15 vs 16 arms in different sections.

## What this means for an FDE

1. **Make "raw history plus caching" your baseline.** Before you add a memory product for a client, show it beats that baseline on accuracy and cost per correct answer.
2. **Test current state, not recall.** Write probes where the right answer changed during the conversation, and list the old value as forbidden.
3. **Score deterministically first.** Use typed checks and let an LLM judge only upgrade borderline cases, keeping the strict score next to it.
4. **Include a dumb search arm.** BM25 over the history is cheap and sometimes enough.
5. **Count every cost,** including the memory service and its own LLM calls, and run several repeats before claiming reliability.
6. **Check who built the benchmark.** A maintainer of one arm is disclosed here, which is good practice to copy and to look for.

**Interview line:** "Before I add a memory layer I benchmark it against just putting the history in context with caching. It has to return the current state, not a stale one, and cost less per correct answer, or I don't ship it."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What does MemROI test? | Whether memory keeps the current state and costs less than raw history in context |
| What is the baseline? | `raw_history`, the full event history in the context window |
| How are stale answers caught? | Forbidden values per probe, always wrong and never judged |
| What can the LLM judge do? | Only upgrade a literal miss to correct, with the strict score kept |
| Where are the results? | In the Hugging Face dataset and leaderboard, not the README |
| Main caveats? | Development set, one labeller, judge is the agent's model, maintainer also builds one arm |

## Sources and changes

- **From the README:** everything above unless marked.
- **Added by me:** the two tables of tests and arms (summaries), the scoring diagram, the "What this means for an FDE" section and the interview line. The README includes install and run commands. I left them out.

---

[Agents](../README.md) · [Home](../../../README.md)
