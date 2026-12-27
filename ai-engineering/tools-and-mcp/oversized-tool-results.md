# Oversized tool results: how an MCP tool should answer when the data is too big

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

Every MCP tool I build hits this sooner or later. A ServiceNow incident with years of work notes, a CMDB lookup that returns hundreds of related items, or a RAG retrieval that brings back a dozen long chunks can overflow the client's limit, and then the agent sees either an error, a silently cut answer or broken JSON. My agents hackathon project is about software built for agents, so how a tool behaves at its size limit is part of the design, not an edge case. EricaAgent's tools on Bedrock need the same discipline. And "what does your tool do when the result is too big?" is a good FDE interview question with a clear five-option answer.

**Source:** [How MCP tools should handle oversized answers](https://serhiisoldatov.dev/blog/mcp-tool-response-too-large/), Serhii Soldatov. The page shows no date in the text I read; the author says the examples reflect code and docs as of December 2026, so client limits may change. Text read in full. Picked for the daily AI engineering reading list, 27 December 2026.

**Read first:** [MCP](./model-context-protocol/notes.md), [designing tools for agents (AX)](../agents/07-harness/09-llm-first-interfaces.md) (errors as steering prompts, affirmative null observations), [usability heuristics](./usability-heuristics.md), [counting tokens](../cost/01-counting-tokens.md)

*Question this note answers: when a tool's answer is bigger than the client allows, what should it return so the agent still gets what matters and knows what it missed?*

## The idea in one paragraph

A tool result goes into the model's context, and clients cap it. The author's workflow tool reads runs whose values have a median of 25,000 characters and a maximum of 277,000. Cutting at the limit breaks JSON and hides the rest; paging splits related things apart. The author's choice: give the tool **one total size budget**, pack items in **priority order** until it's full, cut only in ways that keep the data valid, **list what was left out**, and offer a way to read one item that has a clear **end**. Like packing a suitcase: what matters most goes in first, and you note what stayed home.

## Client limits (as the article gives them, December 2026)

| Client | Limit | What happens above it |
| --- | --- | --- |
| Claude Code | 25,000 tokens (about 50,000 characters) | Result saved to a file. A server can raise its limit to 500,000 characters with `_meta["anthropic/maxResultSizeChars"]`, documented only for Claude Code |
| Claude.ai and Claude Desktop | About 150,000 characters | Undocumented |
| Copilot Studio | The model's context window | May shorten the result or fail |

## Five options

| Option | Example | Good at | Breaks when |
| --- | --- | --- | --- |
| **A. Truncate** | FastMCP middleware cuts text above 1 MB and adds a notice | A safety net | Cut JSON doesn't parse; what survives depends on field order; the rest is unreachable |
| **B. Paginate** | GitHub's `pull_request_read`, pages of up to 100 items | Lists of similar items | The useful answer spans items on different pages; one long item still overflows |
| **C. Summary, data on request** | n8n returns metadata unless the model sets `includeData`, `nodeNames`, `truncateData` | Long, private or rarely needed fields | The model picks parameters before seeing data; counts don't control size; over n8n's display limit, nothing comes back |
| **D. Store and preview** | AWS billing server saves results over 25 KB to SQLite for querying; Claude Code saves big results to files | Large numeric tables to compute over | The server must hold state, check access, clean up and share storage |
| **E. Fill a size budget** | The author's choice | One object whose parts differ a lot in importance | Each tool needs its own priority order |

## The design the author built (option E)

1. **One total budget:** 40,000 characters of JSON. A per-field cap wasn't enough: in one run with 364 completed steps, the step rows alone came to 83,900 characters, and about half of recent runs pass 100 steps.
2. **Priority order:** active and blocked steps, then declined or waiting, then completed (newest first), then upcoming, then skipped. Add each item only if the whole answer still fits; if one doesn't, skip it and try the next, since a smaller one may fit. About 14 ms for 300 steps.
3. **Cuts that keep data valid:** text by characters, lists by whole items, objects by whole keys. Numbers are kept whole or left out, because a cut 125,000 reads as 125.
4. **Say what's missing:** a cut value says how much went ("first 5 of 2000 items"); left-out steps are listed in `left_out_steps` with id, status and name; a step whose values didn't fit is marked `values_left_out`.
5. **One item at a time, with an end:** a `step_id` parameter returns one step, up to 500 characters per value. If even that is over 40,000 characters, the answer says to open the step in the app.

The blocked step goes in first, its values cut to 500 characters each, so its name, status and owner almost always fit.

**Why not sort and slice?** Count ignores size. 50 steps without values are about 11,500 characters; 50 steps with two long values each are about 61,500. Sort, then add while measuring. If items are all about the same size, plain slicing is fine.

## Three ways tools fail (from Sentry's public issues)

| Failure | What happened | Rule |
| --- | --- | --- |
| No note | A tool returned exactly 100 events out of about 850 and didn't say more existed | Always say what was left out |
| No way to the rest | Each message cut at 120 characters removed the file name needed to find the bug | Give a way to fetch one item in full |
| No end | An error said to search again; the search returned the same dead page; the agent looped | Every "call again" needs a stopping rule |

The author's own draft had the third problem: its "call again with `step_id`" hint could itself be cut off.

## Data that should wait to be asked for

API responses inside a run can be long and hold private fields the workflow doesn't use (a credit report's directors and court cases). So:

- **Normal call:** saved values, plus for failed calls the error and up to 500 characters of the response. In 5,000 runs, 138 API steps failed, 121 had a reason field, and the longest response was 237 characters.
- **`step_id`:** saved values plus the response's length.
- **`step_id` with `full_response=true`:** the full response, only if it fits the budget, the user can see the run, and secret-looking values are hidden. Permission is checked on every call; earlier answers never grant access.

The agent, not the user, chooses to ask for the full response. Tool descriptions tell the agent to treat returned text as data, not instructions, which lowers but doesn't remove injection risk. The secret filter can miss some values.

## Costs and limits (the author's)

- No library gives you a priority order; each tool needs its own.
- Questions about many old steps may need one call per step.
- One step over 40,000 characters can't be read in full through MCP.
- Characters aren't tokens: text full of IDs or non-Latin script can hit token limits first.

The author logs how many steps and values were left out, and will add a parameter if agents keep opening steps one by one.

## Which option when (the article's recommendations)

- Similar items: paginate (B).
- Large tables to compute over: store and query (D).
- One object with parts of very different importance: a size budget (E).
- Long, private or rarely needed data: on request (C), inside any option.
- Many tools with no limits yet: truncation (A) as a safety net, then fix the tools that hit it.

## My mapping to a ServiceNow incident tool

My own sketch: budget the answer; put state, priority, assignment group, short description and the latest work note first; then the most recent work notes newest first; then related CIs; list left-out work notes by id and date; offer `note_id` to read one in full; give caller contact details only on request and only if the user can see them; say "open the incident in ServiceNow" when one note is over budget. For RAG retrieval, the same idea: chunks by score until the budget is full, with the left-out chunk ids listed.

## Interview line and question

**Line:** "My tools never cut blindly. They fill a size budget in priority order, cut only at item or key boundaries so the JSON stays valid, list what they left out, and give a one-item fetch with a clear end so the agent can't loop."

*An agent using your MCP search tool keeps calling it with the same arguments and burning tokens. What do you check?*

Answer outline: whether the tool's answer says what was left out and how to get it; whether its "try again" hint has a stopping rule; whether the hint itself gets truncated; whether the result is silently cut by the client's limit (check that client's size cap); then add a total budget with priority order, a left-out list, a one-item fetch, and log omitted counts to see if agents still loop.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Claude Code's result limit? | 25,000 tokens (about 50,000 characters); bigger results go to a file |
| Why is plain truncation bad? | Broken JSON, order-dependent survivors, no way to the rest |
| When is paging right? | Lists of similar items |
| When is store-and-query right? | Large tables to compute over |
| The author's budget? | 40,000 characters of JSON, filled in priority order |
| Why not cut numbers? | A cut 125,000 reads as 125 |
| The three Sentry failures? | No note of what's missing, no way to the rest, no end condition |
| Characters vs tokens? | Not the same; IDs and non-Latin text hit token limits first |

## Sources

- [How MCP tools should handle oversized answers](https://serhiisoldatov.dev/blog/mcp-tool-response-too-large/), Serhii Soldatov. All limits, numbers, examples and recommendations are from the article. The ServiceNow and RAG sketch, the interview line and question are my own.

---

[Tools and MCP](./README.md) · [Home](../../README.md)
