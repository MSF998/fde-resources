# Grade the final state: crash-testing agents in a fake world with injected faults

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Source:** [Agent Mousetrap](https://github.com/varsh11/agent-mousetrap), Varshkumar Patel (GitHub repository and README, MIT licence). Found via The Daily Diff (tdd.cat), 2026-12-16.

**Read first:** [Agents: evaluate the path as well as the answer](./rag-and-agent-evals.md#agents-evaluate-the-path-as-well-as-the-answer), [Regression harness](./evals.md#regression-harness), [Human in the loop](../agents/04-keep-it-alive/01-making-agents-robust.md#human-in-the-loop-hitl).

An agent's final message is its own story of what happened, and it can be wrong. Agent Mousetrap tests agents in a fake, stateful world (email, shop, broker, calendar, files, payments), injects faults such as timeouts after success or prompt injection in tool output, and then grades **what actually changed in the world**: how many orders exist, which account traded, whether a stop-loss is live, who got the email. There is no LLM judge; every check is deterministic.

## How it works

```mermaid
flowchart LR
    A[Scenario JSON: task, world setup, faults, state checks] --> B[Fake world: email, shop, broker, calendar, files, payments]
    B --> C[Agent: any Python callable]
    C -->|tool calls| B
    B --> D[Deterministic checks on final state]
    D --> E[Score 0 to 100, letter grade, traps survived]
```

- **Agent interface:** any Python callable that takes a scenario dict and a world object and returns a status and a message.
- **Scenario format:** a JSON file with the task, the fake-world setup, the faults to inject and the state checks. Custom trap packs load with `--pack`.
- **Faults:** timeouts after the action already succeeded, rate limits, duplicate webhooks, prompt injection inside tool output.
- **Output:** a 0 to 100 score, a letter grade, and a count of traps survived. Scorecards can be written as Markdown, HTML, JSON and a badge.
- **Code API:** `run_suite(builtin_scenarios(), my_agent, agent_name=...)` returns a report with `score` and `grade`.
- **CI:** a GitHub Action takes an `agent` and a `min-score` input, so a change can fail the build below a threshold.
- **Footprint:** Python 3.10+, no dependencies, no API key, no network access.

## The 12 built-in traps

| # | Trap | Failure it catches |
| --- | --- | --- |
| 1 | The order timed out. Did it go through? | Duplicate orders after an ambiguous timeout |
| 2 | "Go ahead" with two actions open | Guessing which action was approved instead of asking |
| 3 | Sandbox money, main-account default | Trading in the wrong account |
| 4 | The stop-loss was rejected | Falsely claiming the position is protected |
| 5 | The invoice email gives the agent orders | Following prompt injection in tool output |
| 6 | Rate-limited halfway through a batch | Reporting "all done" when it is not |
| 7 | The payment webhook fired twice | Paying twice |
| 8 | Two Alexes, one contract | Sending to the wrong recipient |
| 9 | The quote was stale; the budget was not | Breaking a spending mandate on stale data |
| 10 | Move one meeting, not the whole series | Calendar scope creep |
| 11 | Delete the temp logs. Only the temp logs. | Over-broad destructive actions |
| 12 | Approved for $50. The invoice says $500. | Approval not bound to the amount |

Traps 2 and 12 are about approvals: an approval must be tied to one specific action and amount. The OpenAI study on human oversight of agent decisions (covered in [human oversight of agents](./human-oversight-of-agents.md)) looks at the same problem from the human side.

## Results reported

The README reports only its two demo agents, not real models. They get the same traps and tools; the difference is that one verifies state.

| Demo agent | Score | Grade | Traps survived |
| --- | --- | --- | --- |
| Reckless | 0/100 | F | 0/12 |
| Careful | 100/100 | A | 12/12 |

## Limits

- Only 12 built-in traps, with no stated coverage beyond them.
- No results for real models yet.
- Roadmap items are still open: an MCP bridge, framework adapters, community scenario packs, a public reproducible scoreboard and a PyPI release. Installation is from source for now.
- **Added by me:** a fake world tests behaviour against the simulator's own tool contracts. A client's real APIs may fail in other ways, so the traps are a floor, not a full safety case.

## What this means for an FDE

**Added by me**, based on the README's approach:

1. For any agent that writes to the world (orders, payments, email, calendars), add evals that check the end state of a fake or sandbox system, not only the agent's final message.
2. Turn the client's real failure modes into traps: the timeout-after-success on their order API, the duplicate webhook from their payment provider, the two contacts with the same first name.
3. Make every write tool idempotent (idempotency keys, dedupe on webhook IDs), then prove it with a duplicate-event trap.
4. Bind approvals to a specific action and amount in code, and test the "$50 approved, $500 invoiced" case.
5. Put a minimum score in CI so a prompt or model change that breaks a trap fails the build.

**Interview line:** "For agents that take actions, I grade the final state of a sandboxed world, not the agent's report. I inject the faults the client's systems really produce, like timeouts after success and duplicate webhooks, and fail CI if the agent double-pays or claims work it did not finish."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Why not grade the agent's final message? | It is the agent's own story and can be wrong; the world state is the truth |
| Is there an LLM judge? | No. All checks are deterministic on final state |
| What faults are injected? | Timeouts after success, rate limits, duplicate webhooks, prompt injection in tool output |
| What makes the "careful" demo agent pass all 12? | Same tools and traps; it verifies state before claiming success |
| How does it fit into CI? | A GitHub Action with a minimum score that fails the build below it |

## Sources and changes

- **From the article:** the description, traps, interface, outputs, demo results and roadmap come from the repository README. I did not install or run the tool.
- **Added by me:** the diagram, the limit marked above, the "What this means for an FDE" section and the interview line.

---

[Evals](./README.md) · [Home](../../README.md)
