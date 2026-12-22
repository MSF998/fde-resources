# Eggshell: agent memory as a cache that expires when files change

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

EricaAgent and any ServiceNow coding or triage agent I build will start a fresh chat many times a day and re-read the same runbooks, configs and code. Eggshell treats that as a **cache invalidation** problem instead of a summarisation problem: keep the exact evidence, pin it to the file's hash, and refuse to reuse it once the file changes. That is the design rule I want for EricaAgent's memory too, because a stale summary of a runbook is worse than no memory. It also gives me a clear FDE interview answer to "how do you stop agent memory going stale" and a measured number (about 70% fewer tokens) to discuss, with its limits.

**Source:** [momonpya/eggshell](https://github.com/momonpya/eggshell) on GitHub (README and repository page), release v0.1.0, Apache-2.0. Read from a stored copy dated 18 December 2026. Picked for the daily AI engineering reading list, 22 December 2026.

**Read first:** [Agent memory](./01-agent-memory.md), [Memory vs cached context](./03-memory-vs-cached-context.md), [Persistent agent patterns](./07-persistent-agent-patterns.md)

*Question this note answers: how can a coding agent reuse work from earlier chats without trusting stale or merely similar memory?*

## The idea in one paragraph

Each new chat makes a coding agent re-read the same files and re-run the same searches. Most memory layers fix this by asking an LLM to summarise past work, which loses detail and goes stale silently. Eggshell keeps the **originals** instead (file excerpts, tool outputs, exact locations) in a local database, records the **hash** of every file they came from, and on reuse checks those hashes first. If a file changed, the old work is downgraded to "historical advice only" and cannot be reused as fact. Its tagline: "Start a new chat. Keep the evidence."

## How it works

| Part | What it does |
| --- | --- |
| **Immutable originals** | Source excerpts, tool outputs, file locations and dependency hashes stored in a local `.egg` database (`.eggs/work.egg` per project) |
| **Work DAG** | Each task is broken into file reads, searches and commands, each pinned to source locations and file hashes. A DAG (directed acyclic graph) records which step depends on which |
| **E-graph** | A data structure that holds many equivalent ways of doing the remaining work at once. Eggshell picks the cheapest valid plan, the one with the least open work left |
| **Synapses** | Links built from citations and tool use, found by MiniLM embeddings plus plain keyword (lexical) matching |
| **Reference tags** | Every reference is `semantic` (looks similar) or `exact` (same file, same hash). The README states: "similarity alone never authorizes reuse" |
| **No generative LLM** | Organising and matching run locally (Lean 4 core, CPU MiniLM via FastEmbed), so memory upkeep costs no model tokens |

Hooks install into Codex (benchmarked), and Claude Code, OpenCode, Pi, Antigravity, Gemini CLI and Cursor (contract tests only).

## Cache invalidation, the core lesson

A web cache entry is reused only while its source has not changed; an ETag or hash says when. Eggshell applies the same rule to agent memory:

| Question on reuse | Eggshell's answer |
| --- | --- |
| Is this the same file I read before? | Compare the stored hash with the file's hash now |
| Hash matches | Deliver the stored original; skip the re-read |
| Hash differs | Keep the old work only as "historical-only advice"; re-read the file |
| Only semantically similar | Can point the agent to a place to look, never counts as finished work |

This is the difference from a summary layer: a summary has no hash, so it cannot know it is out of date.

## The numbers (the author's own benchmark)

| Measure | Result |
| --- | --- |
| Total tokens, 36 matched Codex chat pairs | 8,287,648 fresh vs 2,476,207 with Eggshell: **70.1% fewer** |
| Median per pair | 85.9% fewer; 34 of 36 pairs reduced |
| Range by workload | 51.6% (Xen vCPU affinity) to 91.7% (KVM dirty log) |
| Answer quality, six investigation projects | 84/90 with Eggshell vs 81/90 fresh, blinded review |
| Where it was worse | ELF core-dump diagnostic: 9/18 vs 11/18 |
| Slowest prompt hook | 1.608 s |

Setup: 12 questions across 7 workloads, 3 independent chats per arm, one model at high effort on Codex. Token totals count cached input, uncached input, output and reasoning tokens.

## Limits worth saying out loud

- **One author, one host benchmarked.** 31 stars, no forks; only Codex has token studies. The other six agents were tested with synthetic payloads.
- **Token savings are not dollar savings.** Cached input is already cheap with most providers, so the money saved depends on cache pricing ([API pricing](../../cost/02-api-pricing-and-discounts.md)).
- **Proofs cover structure, not answers.** The Lean proofs cover the data structures, not file I/O or answer quality.
- **No credential filtering yet.** Whatever it stores becomes model input later. Turn it off for sensitive turns. For a client repo this alone may rule it out.
- **Install is `curl … | sh`.** Read the script first; see [supply-chain attacks on agents](../../safety/supply-chain-attacks-on-agents.md).
- One quality task got worse, so the reuse can mislead as well as help.

## What this means for an FDE

- When a client asks for "agent memory", ask what changes underneath it. Runbooks, KB articles and code change; key every remembered fact to a version or hash of its source.
- Separate "this looks related" from "this is still true". Similar memory can guide a search; only exact, unchanged evidence can skip work.
- Measure memory the MemROI way ([memory vs cached context](./03-memory-vs-cached-context.md)): tokens and accuracy against the simple baseline of re-reading.
- For EricaAgent: store the ServiceNow KB article's `sys_updated_on` or a content hash with each remembered fact, and drop the fact when it changes.

**Interview line:** "I treat agent memory as a cache, not a summary. Each remembered fact keeps the exact source and its hash. On reuse I check the hash; if the source changed, the fact becomes a hint, not an answer. Similarity can suggest where to look but never authorises skipping work."

## Interview question

*Your ServiceNow triage agent remembers how it fixed a ticket last week. Since then the runbook was edited. How do you stop it reusing the old fix?*

Answer outline: store the runbook excerpt with a hash or last-updated stamp; on reuse compare it with the current source; if it differs, re-read and treat the old fix as background only; log reuse decisions so you can audit stale-memory errors; measure token savings against a re-read baseline.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What does Eggshell store? | Original excerpts, tool outputs, locations and file hashes, not summaries |
| When is old work reused? | Only when every file it depends on has the same hash as before |
| What happens if a file changed? | The work becomes historical advice; the agent re-reads |
| Can a similar memory be reused? | No. Similarity only points to where to look |
| How much did it save? | 70.1% of total tokens over 36 Codex pairs, by the author's benchmark |
| Biggest caution for client work? | No automatic credential filtering yet |

## Sources

- [momonpya/eggshell README](https://github.com/momonpya/eggshell), stored copy retrieved 18 December 2026. All numbers above are the author's own.
