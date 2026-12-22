# Testing beyond unit tests: the kinds of test and gate that catch an agent's "looks done" code

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Needed for:** [PR #6](../agents/07-harness/04-claude-code-best-practices.md) (Claude Code best practices), [PR #32](../evals/postmortems-as-evals.md) (postmortems as evals), [PR #35](../evals/measuring-agent-reliability.md) (measuring agent reliability), [PR #38](../evals/guardrails-for-coding-loops.md) (guardrails for coding loops)
**Read first:** [Deploying an AI service: CI/CD](./deployment-and-cicd.md), [Git and GitHub beyond the basics](./git-and-github-beyond-basics.md)

*Question this note answers: what are integration, end-to-end, acceptance, property, differential and mutation tests, what are mocks and why ban them, what are merge gates and ratchets, and what is a change-failure rate?*

## 1. Test levels

| Level | What it checks | Speed and cost | Example |
| --- | --- | --- | --- |
| Unit | One function or class on its own | Milliseconds; write many | `apply_discount(1000, 10) == 900` |
| Integration | Your code with one real outside part: database, file system, another service | Seconds | The order is really written to Postgres |
| End-to-end (E2E) | The whole running system, the way a user uses it | Slow, sometimes flaky; write few | **Playwright** (Microsoft's browser automation library) opens a real browser, logs in, buys an item |
| Acceptance | "Is it done?" from the user's side, at any level above | Varies | "A refunded order shows status Refunded and emails the customer" |

The **test pyramid** says: many unit tests, fewer integration tests, very few E2E tests. [PR #32](../evals/postmortems-as-evals.md) leans the other way for agent evals on purpose: Vercel grades outcomes with Playwright on the running app, because a clean build and green unit tests can hide broken navigation or caching. [PR #6](../agents/07-harness/04-claude-code-best-practices.md) has the agent write acceptance tests first, a human approves them, and then edits to them are denied.

## 2. Tests that generate their own inputs

**Property-based testing** states a rule that must hold for every input and lets a library invent the inputs. In Python, **Hypothesis**:

```python
from hypothesis import given, strategies as st

@given(st.integers(0, 10**7), st.integers(0, 100))
def test_discount_is_whole_cents_within_range(price, pct):
    result = apply_discount(price, pct)
    assert isinstance(result, int) and 0 <= result <= price
```

It runs 100 random cases by default and, on failure, shrinks the input to the smallest one that still fails. Agents mostly fail on edge cases ([PR #35](../evals/measuring-agent-reliability.md)'s commonest failure), which is exactly what generated inputs find.

**Differential testing** runs two implementations on the same inputs and compares outputs: old vs new code in a migration, or your function vs a slow, obviously correct reference. Any difference is a bug in one of them.

## 3. Testing the tests: mutation testing

A **mutant** is a copy of the code with one small deliberate bug: `<` becomes `<=`, `+` becomes `-`, a `return x` becomes `return None`. Run the test suite against each mutant:

- Tests fail: the mutant is **killed**. Good.
- Tests still pass: the mutant **survived**. The tests do not check that behaviour.

**Mutation score** = killed / total. Line coverage only says code was *run*; mutation testing says it was *checked*. It is expensive, so Google runs it only on lines changed in a diff and shows surviving mutants in code review. [PR #38](../evals/guardrails-for-coding-loops.md) feeds surviving mutants back to the agent as a repair list, capped at two rounds, because 86% of its agent runs left mutants alive.

## 4. Mocks and "zero-mock" rules

A **test double** stands in for a real dependency. A **stub** returns canned answers; a **mock** also records how it was called; a **fake** is a small working version (an in-memory database). Doubles are fine for slow or external things like a payment API. The danger with agents is mocking the very thing under test: [PR #38](../evals/guardrails-for-coding-loops.md)'s builder mocked the security module so it "approved" 100 contracts in under a second. A **zero-mock gate** rejects test doubles for named core modules at merge time. Simplification: real teams usually ban mocks for specific paths, not everywhere.

## 5. Merge gates and ratchets

A **merge gate** is a check that must pass before code reaches `main`: a required status check in branch protection (note 08). Gates are mechanical, so an agent cannot talk its way past them.

A **ratchet** is a gate that only lets a number move one way. [PR #38](../evals/guardrails-for-coding-loops.md)'s version: record every test that passes on `main`; block any change that makes one of them fail, even if the total number of passing tests goes up. Other ratchets: coverage or mutation score may not drop, lint warnings may not rise.

## 6. DORA metrics

**DORA** (DevOps Research and Assessment, now at Google) measures software delivery with five metrics. Throughput: **change lead time**, **deployment frequency**, **failed deployment recovery time**. Instability: **change fail rate** (share of deployments that need an immediate fix such as a rollback or hotfix) and **deployment rework rate** (share of deployments that were unplanned, caused by an incident). [PR #35](../evals/measuring-agent-reliability.md) compares agent work with the human change-failure range a DORA report gives (5% to 40%).

## Worked example

`apply_discount(price_cents, pct)` raises an error if `pct > 100`, then returns `price_cents * (100 - pct) // 100`. An agent wrote 3 unit tests (10%, 0% and 50% off 1,000 cents), all green.

| Mutant | Unit tests | Result |
| --- | --- | --- |
| `100 - pct` becomes `100 + pct` | 10% case fails | Killed |
| `//` becomes `/` | 1,000 cents x 90 / 100 = 900.0, which equals 900 in Python | **Survived** |
| Guard `if pct > 100: raise` deleted | No test above 100 | **Survived** |

Mutation score 1/3. The repair round adds a property test (result is an `int`, between 0 and the price) and an acceptance test (`pct=150` raises an error). Both survivors die. Later, measured over a month: 40 deployments, 3 rolled back, so change fail rate = 3 / 40 = 7.5%.

**Interview line:** "Green tests written by the same agent prove little, so I lock human-approved acceptance tests, add property and mutation testing to find edge cases the agent missed, and put zero-mock and ratchet checks in the merge gate. Then I track change fail rate so agent work is compared with the team's own baseline."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Integration vs end-to-end? | Integration checks your code with one real dependency; E2E runs the whole system like a user |
| What is a property test? | A rule checked on many generated inputs, with failures shrunk to a minimal case |
| Differential testing? | Run two implementations on the same inputs and compare outputs |
| What does a surviving mutant mean? | A small bug went unnoticed, so the tests do not check that behaviour |
| What is a ratchet gate? | A merge check that blocks any change that makes a previously passing test fail |
| Change fail rate? | Share of deployments needing an immediate fix such as a rollback or hotfix |

## Sources

- [The Practical Test Pyramid](https://martinfowler.com/articles/practical-test-pyramid.html), Ham Vocke, martinfowler.com (2018)
- [Introduction to Hypothesis](https://hypothesis.readthedocs.io/en/latest/tutorial/introduction.html), Hypothesis documentation
- [State of Mutation Testing at Google](https://research.google/pubs/state-of-mutation-testing-at-google/), Goran Petrović and Marko Ivanković, Google Research, ICSE SEIP (2018)
- [DORA's software delivery performance metrics](https://dora.dev/guides/dora-metrics/), DORA

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
