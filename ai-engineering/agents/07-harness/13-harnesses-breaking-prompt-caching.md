# Agent harnesses that silently break prompt caching (HOpt)

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

Every agent I build resends the system prompt, tool definitions and history on each turn, so prompt caching is the biggest cost lever I have on Bedrock, for the ServiceNow ticket agents at Accenture and for EricaAgent. This post shows that a harness can quietly stop the cache from hitting while the agent still works perfectly, so nobody notices until the bill grows. It gives me a checklist of the exact places a cache marker gets lost, and a clean way to prove a cost fix did not change behaviour. In an FDE interview, "the agent is correct but too expensive" is a common case, and "check that the cached prefix survives every turn" is a concrete first answer.

**Source:** [Same Work, 5x the Cost: How Agent Harnesses Silently Break Prompt Caching](https://ut-infraai.github.io/2026/12/22/hopt/), Eric Park, InfraAI at The University of Texas at Austin, 22 December 2026. Read from a stored copy dated 23 December 2026. Picked for the daily AI engineering reading list, 24 December 2026.

**Read first:** [The harness tax](./03-harness-cost.md), [prompt caching](../../production/applied-ai-06-productionization-and-gotchas.md#prompt-caching), [API pricing: input, output, cache and batch](../../cost/02-api-pricing-and-discounts.md), [dates in chat templates break the prompt cache](../../inference/prompt-cache-dates-in-chat-templates.md) (the same failure one layer down)

*Question this note answers: how does a harness break prompt caching without any error, how do you find it, and how do you prove a fix is safe?*

## The idea in one paragraph

A provider reuses cached work for the **longest identical prefix** of a request. Anthropic-style APIs also need **cache markers** that say where the cached prefix ends. A **cache-breaking issue** is any bug or design choice that stops that reuse when it did not need to: a marker gets stripped, placed in the wrong spot, or the prefix changes a little each turn. The agent's answers stay correct, so tests pass, but every turn pays the fresh-input price. The post cites Claude Opus 5.5 at $0.20 per million cached input tokens against $4.00 fresh, a 20x gap, so a long session with a broken cache costs several times more for the same work.

## The four ways it broke

| Harness | What went wrong |
| --- | --- |
| **Nanobot** | A cleanup pass removed the history cache marker on turns where the assistant made a tool call with no text |
| **Qwen Code** | The marker was skipped when a user message ended with an image or PDF |
| **OpenCode** | Switching between projects that shared a tool set did not reuse the cached tool definitions |
| **pi** | Adding more than 20 blocks in one turn pushed the previous cache entry outside Anthropic's 20-block lookback window |

All four are silent: the agent still works, and the cost grows as the history gets longer.

## What HOpt is

HOpt is an open-source (Apache 2.0) multi-agent system that finds cache-reuse problems in harnesses, proposes fixes and verifies them. LLM agents explore and propose; deterministic host code reproduces, measures and gates. The agents never grade their own work.

1. **Explore.** Three researchers work in parallel: *Rulebook* checks known caching patterns against the code, *Source Trace* reads the prompt-building code for prefix changes, *Live Diff* runs the harness, captures consecutive requests and finds where the prefix diverges. They also try every way to run the harness (GUI, CLI, SDK, ACP).
2. **Prioritise.** A selector ranks open questions by evidence, user impact and test cost, and skips bugs already reported on GitHub.
3. **Execute.** Up to three executors, each in a Docker container, must **reproduce the cache miss before writing a fix**. They run against a mock model that returns identical scripted replies, so any difference in captured requests comes from the patch alone.
4. **Verify through three gates.**
   - *Host check:* re-run original and patched code, swap the labels to catch hard-coded outputs, then replay captured requests against the live API and measure cache reads, writes and cost.
   - *Reviewer:* a read-only agent that did not write the patch checks that only the intended parts of the request changed and the harness behaves normally.
   - *Blind re-test:* an independent agent sees only the diff and builds a new workload with at least one adverse condition (cold cache, changing inputs, fallback paths, another entry point).

## Why a plain coding agent was not enough

- It tends to follow only the default path and drop hypotheses early. Some bugs only show through ACP or SDK modes.
- Passing tests does not prove behaviour is unchanged. In a Mastra experiment, Claude Code proposed dropping older messages in chunks, reported a 55.8% cost cut and passed 303 tests. HOpt rejected it: in a 20-request test the patched agent could no longer recall an order number the original could.

## The numbers

11 issues across four harnesses: **5 bugs** and **6 missed optimisations**, with estimated API cost cuts from **5.8% to 80.3%**. Qwen Code had 7 of them, OpenCode 2, Nanobot and pi 1 each.

| Harness | Issue | Type | Cost cut |
| --- | --- | --- | --- |
| Nanobot | History marker stripped on tool-only turns | Bug | 80.3% |
| OpenCode | Warm tool catalogue not shared across project switches | Missed optimisation | 59.8% |
| Qwen Code | Follow-up suggestion fork turned thinking off | Missed optimisation | 29.8% |
| Qwen Code | Marker skipped on trailing image or PDF | Bug | 25.9% |
| OpenCode | Tail marker placed before trailing image | Bug | 22.6% |
| pi | One tail marker missed the 20-block lookback (26 new blocks) | Missed optimisation | 20.0% |
| Qwen Code | Unsaved date reminder shifted the prefix on resume | Bug | 19.8% |
| Qwen Code | Large @-file batch (9+ files) past the 20-block lookback | Missed optimisation | 18.7% |
| Qwen Code | Memory extractor left out the inherited-history marker | Missed optimisation | 14.5% |
| Qwen Code | 40-entry sliding window on forked history | Missed optimisation | 9.8% |
| Qwen Code | Compaction capped the thinking budget at 19,999 tokens | Bug | 5.8% |

- Each issue's workload was replayed twice against the live API (original and patched), with output tokens held at the original count so only caching differs.
- Nine of the 11 fixes cut cache writes. The Nanobot fix did the opposite on writes (2,168 to 17,647 tokens) but cut uncached input from 163,578 to 40 tokens over 20 requests. **One request can cost more while the session costs less**, so measure the whole session.
- Nanobot and Qwen Code fixes were reported upstream.

## Limits of the evidence

- Savings are for each issue's own triggering workload, not an average across real sessions.
- Costs are estimates from replayed captures on a mock server, not production bills, and no run-to-run variance is given.
- The Claude Code comparison is a few runs, and the Mastra case is one example.
- No cache hit rates are reported directly.

## What this means for an FDE

- When an agent's bill is high, check caching before switching models. Log `cache_read_input_tokens`, `cache_creation_input_tokens` and `input_tokens` per turn, and alert when uncached input stays high on long sessions.
- Check the places markers get lost: cleanup or compaction passes, turns with only a tool call, messages ending in images or files, many blocks added in one turn, and anything injected per turn (dates, reminders, settings changes such as thinking mode).
- Test every entry point a client uses (API, SDK, CLI), not only the default.
- Prove a cost fix with a fixed replay and a behaviour check, not only the existing tests.

**Interview line:** "Prompt caching only works if the prefix is identical and the cache marker survives every turn. Harnesses break it silently: a cleanup pass strips the marker, an image at the end skips it, or too many blocks push it past the lookback. UT Austin's HOpt found 11 such issues in four harnesses, worth 5.8% to 80.3% of cost. I'd log cache reads and uncached input per turn and treat a long session with low cache reads as a bug."

## Interview question

*A client's ticket-triage agent on Bedrock costs three times what you estimated, but its answers are fine. What do you check?*

Answer outline: split each turn's input into cache reads, cache writes and uncached input from the usage fields; if uncached input stays high on later turns, the prefix is changing or the marker is lost; diff two consecutive requests to find where they diverge; check compaction, tool-only turns, attachments, per-turn injected text and block counts; fix, then replay the same session and compare whole-session cost and answers.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is a cache-breaking issue? | Anything that stops cache reuse when it did not need to, while the agent still works |
| Why is it silent? | Answers stay correct; only cost grows with history length |
| What does HOpt require before a fix? | The executor must reproduce the cache miss first |
| Why not trust passing tests? | A Mastra patch passed 303 tests but lost recall of an order number |
| Biggest saving found? | 80.3%, Nanobot's history marker stripped on tool-only turns |
| Measure per request or per session? | Per session: one request can cost more while the session costs less |

## Sources

- [Same Work, 5x the Cost: How Agent Harnesses Silently Break Prompt Caching](https://ut-infraai.github.io/2026/12/22/hopt/), Eric Park, InfraAI at UT Austin, 22 December 2026, stored copy retrieved 23 December 2026. All numbers above are the author's.
