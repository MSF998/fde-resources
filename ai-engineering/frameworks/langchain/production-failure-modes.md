# Production failure modes

Where the order-and-email design breaks when it meets real traffic, and the fix for each. Stage 4 of 4.

**You are here:** stage 4 of 4. Before: [Pydantic code](./pydantic-code.md). Next: [LangGraph](../langgraph/README.md).

**Source:** FDE course technical session, 2026-07-18, including the build exercise.

```mermaid
flowchart TD
    P["Order chain from stage 3"] --> I["Identity"]
    P --> V["Validation"]
    P --> O["Orchestration"]
    P --> R["Reliability"]
    I --> I1["Duplicate orders on retry"]
    I --> I2["LLM-made business IDs"]
    V --> V1["Valid shape, invalid business"]
    O --> O1["Two readings of one message"]
    O --> O2["Wrong parallelism"]
    R --> R1["Partial failure"]
    R --> R2["Endless tool loop"]
```

The instructor calls out about 13 layers of a real deployment (taught later). This note covers the four that the stage 3 design fails first.

## 1. Identity

**Problem:** a retry (double click, front-end timeout, a rerun cell, a framework retry, a duplicated worker event) runs the whole chain again. The backend creates a fresh order ID each time, so one request becomes two orders (101, then 102).

**Idempotency** means running an operation many times has the same effect as running it once.

| Rule | Why |
| --- | --- |
| The **request ID** comes from the front end (a session or UUID created when the user acts) | The same click keeps the same ID across retries |
| The **order ID** is created in the backend | It is a business identifier you control |
| Check "does this request ID already exist?" before inserting | A repeat becomes a no-op. Store the request ID as a unique column |
| The LLM never generates IDs | Output varies run to run. Use a deterministic backend step |

## 2. Validation

Pydantic checks **shape**, not **policy**. With `le=10` on discount, a customer asking for 90 percent got **10**. Pydantic did not change it (it rejects, it never clamps). The model saw the limit in the schema and filled in 10, so the request passed silently. A Pydantic bound is not a business rule.

Fix: after extraction, run explicit policy checks in the tool or in a policy function or module: how much discount is allowed, for whom, whether it needs approval. Reject or escalate, do not silently clamp.

## 3. Orchestration

**Two readings.** Two chains each read the same text, one saves to the database and one emails the chef. Being probabilistic, one may extract "paneer tikka" and the other "paneer wrap", or a different discount. The database and the chef disagree.

Fix: **extract once, validate once, reuse the object.** One extraction chain produces one validated object, and every later step reads that object. It is the single source of truth.

**Wrong parallelism.** In the build the chef email should come after the database save succeeds, yet it ran in parallel. Parallelise only independent work. Dependent work runs in sequence, and you branch on tool results. The homework: make the chef pipeline run after the database one.

## 4. Reliability

**Partial failure:** the database write works, the email fails (for example an SMTP error). Escalate in this order:

1. Retry a few times.
2. Hand the task to another worker (a lease), and keep checking for completion with **long polling** (the caller waits on the request up to a time limit instead of asking again and again).
3. A dead-letter queue holds messages that could not be processed so they can be replayed.
4. If a critical step still fails, **roll back** what was done (the transfer analogy: money deducted but the credit failed).
5. Log everything, including a report of every rollback so the customer can be told.

**Endless tool loop** (an AI-specific one): the model keeps asking for a tool, it fails, it asks again. Cap it.

```text
for round in range(MAX_ROUNDS):          # for example 5
    response = llm.invoke(messages)
    messages.append(response)             # the AIMessage goes in first
    if not response.tool_calls: break     # model answered in text
    for call in response.tool_calls:
        run tool, append ToolMessage      # on error, send the error back as the result
else:
    fail the request                      # treat as a system-level failure
```

Why a count and not a timer: a time-based retry keeps the whole system waiting on one slow part. Five tries of about 8 seconds each spend 40 seconds for nothing. Fail fast, then let system-level handling take over. Keep a list of the retries so you can see them. Also keep your tool registry, because the model sometimes asks for a tool that does not exist.

## 5. The build exercise: meeting to GitHub issues

Goal: given a chat transcript, create a GitHub issue for each **confirmed** commitment ("I will fix the Safari login"), and do not create one for a tentative idea ("we could add dark mode").

| Task | What you build |
| --- | --- |
| 1 | A tool, made with Pydantic, that wraps a provided create-issue function (owner, repo name, token). Fields: request ID, title, description, owner, commitment (confirmed or tentative), evidence |
| 2 | A tool registry, a `ChatPromptTemplate` that takes the request ID and transcript separately, and an LLM bound to the tool |
| 3 | The loop with a retry cap, then the chain, run on three sample prompts |

Check the output type of each stage (`AIMessage`, `ToolMessage`, Pydantic object). That was the point of the exercise.

Setup trap: the repo setting is the repo **name**, not its URL, and the classic token needs the repo scopes. Never paste a token into notes.

Homework (production rules): idempotency using a database table (Supabase suggested, SQLite as a fallback), save non-confirmed ideas to an ideas table, a capped retry loop, a bonus whole-chain retry after a pause, and an optional email to each owner.

## Quick Q&A

| Question | Answer |
| --- | --- |
| Where is the request ID created? | The front end |
| What is idempotency? | Same request, same result, no duplicate effect |
| Does Pydantic enforce business rules? | No. It enforces shape. Check policy explicitly |
| What stops the model reading one message two ways? | Extract once and reuse one validated object |
| What caps a tool loop? | A round count, then fail |

## Notes

- **Corrected:** the transcript called the lease-and-poll step a "dead worker". It is a lease to another worker, separate from a dead-letter queue.
- **Added by me:** the diagram, the loop sketch and the exercise table.
- **Corrected:** the instructor described the 90 to 10 result as Pydantic clamping the value. Pydantic raises an error for an out-of-range value, so the 10 came from the model.
- **Corrected:** the earlier loop sketch never appended the new `AIMessage` before its `ToolMessage`, and could fail a request that had just succeeded on the last round.
- **Left out:** the instructor's email address for the homework and the GitHub token steps.

**Next: [LangGraph](../langgraph/README.md)** LangChain is done. LangGraph turns this hand-written loop into a graph with state.

---

[LangChain](./README.md) · [Home](../../../README.md)
