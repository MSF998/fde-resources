# Designing tools for agents (AX): 16 heuristics for software whose user is an LLM

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Learn these first:** [Usability heuristics](../../tools-and-mcp/usability-heuristics.md). The full order is in the [prerequisites tree](../../learning-tree.md#the-prerequisites-tree-note-by-note).

**Source:** [Designing for Agents: The AX Field Guide](https://spektiv.io/field-guide), Spektiv (Perspektives Digital Oy), 2026 (no exact date on the page), licensed CC BY 4.0. Found via The Daily Diff (tdd.cat), 2026-12-18.

**Read first:** [MCP: what a tool definition contains](../../tools-and-mcp/model-context-protocol/notes.md#what-a-tool-definition-contains), [Build an agent loop: general tools](./06-build-an-agent-loop.md#4-general-tools)

When an agent calls your API or MCP server, the agent is the user. Spektiv describes that user as one who "reads every word, remembers nothing between sessions, and never complains", and whose failed tool use often goes unreported. The field guide calls designing for this user **Agent Experience (AX)** and builds it on classic usability heuristics: 16 "design laws for non-human users" plus a lexicon of 63 terms. The overview page is an index; this note uses it, the heuristics index, and two heuristic pages read in full.

This is about the interface an agent consumes (tool responses, errors, schemas). The repo's [generative UI note](../../generative-ui/notes.md) covers the opposite direction: UI an agent produces for a human.

## The 16 heuristics

Most adapt a classic usability heuristic (shown in brackets). Three are new to agents ("AX-native").

**Perception and state: what the agent can see**

| # | Heuristic | Rule |
| --- | --- | --- |
| 01 | Continuous state anchoring (visibility of system status) | Show live post-conditions and current state, so the agent never rebuilds reality from stale history |
| 02 | Affirmative null observations (empty states) | Make empty results and quiet successes explicit: scope searched and exact post-state |
| 03 | Token hygiene and high observation yield (minimalist design) | Maximise useful signal per token. Summaries and drill-down pointers instead of raw dumps |
| 04 | Freshness and context half-life (AX-native) | Tag volatile observations with a version or turn, and invalidate superseded state |

**Action and ergonomics: how the agent acts**

| # | Heuristic | Rule |
| --- | --- | --- |
| 05 | Align with interface priors (match the real world) | Follow conventions models learned in pretraining. Justify any custom abstraction against its teaching cost |
| 06 | Deterministic envelopes and schema uniformity (consistency) | Same naming, pagination cursors, truncation markers and response envelope across every tool |
| 07 | Local handles and progressive disclosure (recognition over recall) | Short copy-safe references. Load specialised tools and context on demand, not "dumping catalogs upfront" |
| 08 | Compositional accelerators (flexibility and efficiency) | Let agents filter, batch and compute on the server side instead of "chatty turn loops" |
| 09 | Executable just-in-time micro-docs (help and documentation) | Short inline canonical examples on the critical path, deeper playbooks on request |
| 16 | Calibrated discovery (information scent) | Search per operation and report how well each result fits, including when nothing does |

**Safety, boundaries and recovery**

| # | Heuristic | Rule |
| --- | --- | --- |
| 10 | Poka-yoke boundaries (error prevention) | Validate arguments, syntax and preconditions synchronously inside the tool call |
| 11 | Errors as steering prompts (error recovery) | Every error says what failed, the observed state and the next valid action |
| 12 | Cheap speculation and declared blast radius (user control) | Declare each tool's reversibility and risk. Offer dry runs and rollback |
| 13 | Explicit trust boundaries (anti-dark patterns, security) | Keep untrusted environment data structurally apart from instructions, against prompt injection |

**Session metabolism and control (AX-native)**

| # | Heuristic | Rule |
| --- | --- | --- |
| 14 | Memory metabolism | Give explicit ways to forget working debris: sub-agent isolation, closing views, structured compaction contracts |
| 15 | Temporal proprioception and verification gates | Tell the agent elapsed turns, budget and repeated loops, and enforce explicit verification gates |

## Deep dive: errors as steering prompts (H-11)

An agent has no screen. The error payload is all it sees, and it starts each session with no memory of past errors. The guide's worked example:

- An agent calls `update_product` with price `18.00` and stock `140`. The tool returns `400 {"error": "invalid input"}`.
- The agent makes **seven** near-identical calls, gets the same error, and escalates to a human.
- Two causes were hidden: the price must be integer cents, and the product was archived, which blocks stock changes. The tool had checked both and reported neither.

A steering error instead returns a 422 naming the `price` field, the received value (18.0), the expected form with an example (1800), the archived status and the rule it breaks, the restore call then the corrected update call, and `retry_same_call: false`. The agent finishes in **three** calls. The illustrative cost: about 15 tokens per vague error against about 120 per steering error, with a target under about 150.

| Vague | Steering |
| --- | --- |
| "invalid status" | Lists the valid values |
| 404 | Names the closest matching IDs |
| 409 | States the current state and the call that works from it |
| 403 | Names the missing role and how to request it |
| 429 | Gives the wait, remaining quota and a bulk alternative |

**For MCP servers:** set `isError: true` on tool failures, validation included, because it defaults to false and a missing flag reports failure as success. Keep JSON-RPC protocol errors for calls the server cannot handle at all. Put the plain-language fix in a text block and the details in `structuredContent`. MCP defines no fields for cause, fix or retry, so design them. Keep stack traces in server logs.

## Deep dive: affirmative null observations (H-02)

The guide's hook: a support agent checks for an existing refund on a $1,240 order. The search returns `[]`, so the agent issues a refund. A refund from six weeks earlier existed, but the tool silently searched only the last 30 days. Every call "succeeded", and finance found the double payout at month end.

A good empty response gives `status: "ok"`, `matches: 0`, the effective `scope` (order ID, whether the order was found, the default date window), `excluded_by_scope: 1`, and a `widen` field with the exact call that removes the date limit. About 55 tokens against 2 for the bare `[]`. Writes should report their post-state too (`updated: 0`, `not_found: ["cus_88"]`), not a bare `200 OK`.

**Trace signal to look for:** an empty read followed within two calls by a create, send, pay or delete. The guide calls it the costliest pattern. Another: three or more near-identical calls that all return empty (a "thrash trap").

```mermaid
flowchart LR
    A[Agent calls tool] --> B{Result}
    B -- bare empty or vague error --> C[Agent guesses, retries, or acts on absence]
    C --> D[Thrash loop or wrong write]
    B -- scope, state, next valid call --> E[Agent corrects in one step]
```

## Limits

- The overview page itself is an index. Its substance is on per-heuristic pages, and this note read two of them in full. The lexicon was not read.
- The token figures are illustrative, not measured, apart from one research-diary test where searches per task fell from 1.44 to 0.95.
- The site is a consultancy's, with "Book a call" links. The guide is openly licensed.
- Heuristics collide: echoing scope costs tokens (H-03), and suggestions must not leak records the caller cannot see (H-13).

## What this means for an FDE

1. **Audit a client's tools as if the agent were a new user.** Run a query that cannot match and update an ID that does not exist. Bare `[]` or `200 OK` responses are bugs.
2. **Rewrite errors to steer:** field, received value, expected value with example, current state, the next valid call, and whether a retry can work. Report all validation failures at once.
3. **Set `isError` correctly on MCP tools,** and use an output schema that makes `matches` and `scope` required.
4. **Declare risk per tool** (reversible or not) and offer dry runs, so the harness can gate dangerous calls.
5. **Load tools on demand** instead of shipping every definition every time (see the harness tax note in this batch for the cost of not doing so).
6. **Mine traces** for empty reads followed by writes and for runs of near-identical failing calls.

**Interview line:** "When an agent is the user, the tool response is its whole screen. I make empty results state their scope, make every error name the field, the state and the next valid call, and set isError on MCP failures, because a vague error turns into seven retries and an empty list turns into a duplicate refund."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is AX? | Agent Experience: designing software with an AI agent as the primary user |
| How many heuristics? | 16, in four groups, mostly adapted from classic usability heuristics |
| What should an error contain? | What failed (field, received, expected with example), observed state, next valid call, whether retry helps |
| What is wrong with returning `[]`? | It could mean none, out of scope, failed or wrong ID. State count, scope and how to widen |
| What MCP flag matters most here? | `isError`. It defaults to false, so failures read as successes unless set |
| What trace pattern is most costly? | An empty read followed within two calls by a write such as create, pay or delete |

## Sources and changes

- **From the article:** everything above unless marked. Read on 2026-12-19 from the overview page, the heuristics index and the pages for heuristics 02 and 11. Heuristic names are shortened in places.
- **Added by me:** the file name and the "LLM-first interfaces" framing (the guide itself says AX), the diagram, the "What this means for an FDE" section, the interview line, the Q&A and the link to the harness tax note.

---

[Agents](../README.md) · [Home](../../../README.md)
