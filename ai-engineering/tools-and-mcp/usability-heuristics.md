# Usability heuristics: what they are and how they carry over to tools an LLM uses

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Needed for:** [PR #29](../agents/07-harness/09-llm-first-interfaces.md) (LLM-first interfaces, the AX field guide)
**Read first:** [What is UI/UX design](../../system-design/design-docs/what-is-ui-ux-design.md), [MCP: tools, resources, prompts](./model-context-protocol/notes.md#3-tools-resources-prompts)

*Question this note answers: what are Nielsen's 10 usability heuristics, how do you run a heuristic evaluation, and why does [PR #29](../agents/07-harness/09-llm-first-interfaces.md) rebuild them for an agent?*

## 1. What a heuristic is

A **heuristic** is a rule of thumb: a short principle that is usually right but is not a precise law. In usability, the classic set is Jakob Nielsen's **10 usability heuristics**, written with Rolf Molich in 1990 and published as a list of 10 in 1994 (wording refreshed in 2020). **Usability** means how easily a user can reach their goal with a product, with few errors and little effort.

The UI/UX note covers how a screen looks. Heuristics sit one level up: they judge whether any interface, visual or not, helps its user succeed. That is why they transfer to an API whose user is a model.

## 2. The 10 heuristics, and what each becomes for an LLM user

| # | Nielsen heuristic | For a human | For an LLM calling a tool ([PR #29](../agents/07-harness/09-llm-first-interfaces.md) number) |
| --- | --- | --- | --- |
| 1 | Visibility of system status | Spinner, progress bar, "saved" toast | Return the post-state after every call (H-01) |
| 2 | Match between system and real world | Familiar words and order | Follow conventions the model saw in training, like REST verbs and ISO dates (H-05) |
| 3 | User control and freedom | Undo, cancel, back | Dry runs, rollback, declared reversibility (H-12) |
| 4 | Consistency and standards | Same button does the same thing everywhere | Same envelope, pagination and naming across tools (H-06) |
| 5 | Error prevention | Disable an invalid button, confirm deletes | Validate arguments inside the call before acting (H-10) |
| 6 | Recognition rather than recall | Show options instead of making users remember | Short copy-safe IDs, load tools on demand (H-07) |
| 7 | Flexibility and efficiency of use | Keyboard shortcuts for experts | Server-side filter and batch instead of many small calls (H-08) |
| 8 | Aesthetic and minimalist design | Only what matters on screen | Token hygiene: summaries, not raw dumps (H-03) |
| 9 | Help users recognise, diagnose and recover from errors | Plain-language error plus a fix | Error names field, received value, expected value, next valid call (H-11) |
| 10 | Help and documentation | Searchable, task-focused help | Short inline examples in descriptions and errors (H-09) |

Three more of [PR #29](../agents/07-harness/09-llm-first-interfaces.md)'s heuristics adapt wider UX ideas outside Nielsen's list: empty states (H-02), avoiding dark patterns (H-13) and information scent, meaning cues that tell you whether a path leads to what you want (H-16). It also adds three "AX-native" heuristics with no human ancestor: freshness of observations (H-04), forgetting working debris (H-14) and telling the agent elapsed turns and budget (H-15). They exist because an LLM user has a context window instead of a memory, and no sense of time passing.

## 3. Why an LLM is a strange user

- **It reads every word** of a response, so padding costs money (tokens) and attention.
- **It remembers nothing between sessions**, so it cannot learn your quirks the way a human regular does.
- **It rarely complains.** A human files a support ticket; an agent retries, guesses or quietly acts on a wrong reading. Bad design shows up only in traces.
- **It takes text literally.** An empty list `[]` reads as "none exist", even if the tool only searched 30 days.

## 4. Heuristic evaluation: the method

A **heuristic evaluation** is an expert review: a few people walk through an interface and note every place it breaks a heuristic. It is cheap compared with testing on real users, and it finds many problems before launch.

1. **Prepare:** agree the heuristics and the scope (one task or one set of tools).
2. **Evaluate alone:** each evaluator explores, then repeats the task and logs violations, in 1 to 2 hours, without seeing others' notes.
3. **Consolidate:** merge similar issues and rate each one.

Nielsen Norman Group recommends 3 to 5 evaluators, because any single evaluator misses many problems. Each issue gets a **severity rating** from 0 (not a problem) to 4 (catastrophe, fix before release), judged on **frequency** (how often it happens), **impact** (how hard to recover) and **persistence** (once, or every time).

## Worked example

You audit a client's MCP server with 12 tools, scoped to "issue a refund". Three evaluators run the task as if they were the agent: call each tool with a valid input, an ID that does not exist, and a query that cannot match.

| Finding | Heuristic broken | Severity | Fix |
| --- | --- | --- | --- |
| `search_refunds` returns `[]` with no scope; it silently searches 30 days | 1 (status) | 4: can cause a double refund | Return `matches: 0`, the date window, and how to widen it |
| `update_order` returns `400 invalid input` | 9 (errors) | 3: agent retried 7 times | Name the field, value, expected form, next call |
| Dates are `DD/MM/YY` in one tool, ISO in another | 4 (consistency) | 2 | Use ISO 8601 everywhere |
| `list_orders` dumps 400 rows, about 30,000 tokens | 8 (minimalism) | 2 | Paginate, default 20 rows, add a filter |

Ranking by severity tells the client what to fix this week: the silent empty search first, because it leads to a wrong write that costs real money.

**Interview line:** "I review agent tools the way a usability expert reviews a screen: walk the task, mark every heuristic violation, rate severity by frequency, impact and persistence. The difference is that the agent never complains, so I look for the damage in traces, like an empty read followed by a write."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Who wrote the 10 heuristics? | Jakob Nielsen, with Rolf Molich (1990); the list of 10 dates from 1994 |
| What is a heuristic evaluation? | A few experts review an interface against the heuristics and log violations |
| How many evaluators? | 3 to 5, working alone first, because each misses problems |
| What sets severity? | Frequency, impact and persistence, on a 0 to 4 scale |
| Which heuristic matters most for tool errors? | 9: recognise, diagnose, recover; the error must say what to do next |
| Why do agents need extra heuristics? | They have a context window instead of memory and no sense of time, so freshness and budget must be stated |

## Sources

- [10 Usability Heuristics for User Interface Design](https://www.nngroup.com/articles/ten-usability-heuristics/), Jakob Nielsen, Nielsen Norman Group (1994, updated 2020)
- [How to Conduct a Heuristic Evaluation](https://www.nngroup.com/articles/how-to-conduct-a-heuristic-evaluation/), Kate Moran and Kelley Gordon, Nielsen Norman Group
- [Severity Ratings for Usability Problems](https://www.nngroup.com/papers/heuristic/severityrating.html), Jakob Nielsen, Nielsen Norman Group (1994)
- [Writing effective tools for agents, with agents](https://www.anthropic.com/engineering/writing-tools-for-agents), Anthropic Engineering (2025)

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
