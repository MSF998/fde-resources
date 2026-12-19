# Production failure modes

Where an order-and-email agent breaks under real traffic, and the fix for each. Stage 5 of 5.

**You are here:** stage 5 of 5. Before: [Agents](./create-agent.md). Next: [LangGraph](../langgraph/README.md).

```mermaid
flowchart TD
    P["Working order agent"] --> I["1. Duplicates"]
    P --> V["2. Bad but valid input"]
    P --> O["3. Wrong order of work"]
    P --> R["4. Partial failure and loops"]
```

## 1. Duplicates

A retry (double click, timeout, framework retry, repeated queue message) runs the whole request again, and one order becomes two.

**Idempotency** means that running an operation many times has the same effect as running it once.

| Rule | Why |
| --- | --- |
| The app creates the **request ID** when the user acts | It stays the same across retries |
| The database makes it **unique** | Checking first and then inserting can still race |
| The backend creates the order ID | It is your identifier |
| The model never creates IDs | Its output varies from run to run |

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, request_id TEXT UNIQUE, total INT)")

def place_order(request_id: str, total: int) -> int:
    with db:
        db.execute(
            "INSERT INTO orders (request_id, total) VALUES (?, ?) ON CONFLICT(request_id) DO NOTHING",
            (request_id, total),
        )
    return db.execute("SELECT id FROM orders WHERE request_id = ?", (request_id,)).fetchone()[0]
```

In an agent, the request ID arrives through context (stage 4), not as a tool argument. One request that places two different orders needs a key per action.

## 2. Bad but valid input

A schema checks **shape**, not **policy** (stage 3). Check discounts, limits and permissions in code, then reject or ask a person. Never silently change the value.

## 3. Wrong order of work

- **Two readings of one message.** If one call reads the order for the database and another reads it for the chef, they can disagree. **Extract once, validate once, reuse the object.**
- **Wrong parallelism.** The chef's email must wait until the order is saved. Run only independent work in parallel. Where order matters, enforce it in code.

## 4. Partial failure and loops

The order saves, then the email fails. In this order:

1. **Retry** a few times, with a growing pause (backoff).
2. **Queue** the email so another worker can finish it.
3. After too many failures, move it to a **dead-letter queue**: messages set aside to inspect and replay.
4. If the step cannot be left undone, **undo** the earlier ones (a compensating action, such as cancelling the order) and tell the user.
5. **Log** every attempt.

Writing the order and an "email to send" row in the same database transaction stops the email being lost between the two steps. This is the **outbox** pattern.

**Endless tool loop.** The model asks, the tool fails, it asks again. Cap the number of model calls, and set a timeout on each call too: a count does not stop one call that hangs.

## 5. Build exercise: meeting to GitHub issues

Goal: from a chat transcript, create an issue for each **confirmed** commitment ("I will fix the Safari login"), and none for a tentative idea ("we could add dark mode").

| Step | Build | Proves |
| --- | --- | --- |
| 1 | A tool with title, description, owner, commitment and evidence | Schema design |
| 2 | An agent with that tool, the request ID passed as context | The model never makes IDs |
| 3 | A call limit and a retry limit | No endless loop |
| 4 | A table keyed on request ID plus issue title, or a stable hash of the evidence | Running twice creates no duplicates |
| 5 | An ideas table for the tentative items | Nothing is lost |

Test with three transcripts, one of which has no commitment at all. Use a test repository, give the token only the access it needs, and keep it out of code and notes.

## Quick Q&A

| Question | Answer |
| --- | --- |
| Where is the request ID created? | In the app, when the user acts |
| Why a unique column, not a check? | Two requests can both pass a check |
| Does Pydantic enforce business rules? | Only the ones about shape and range |
| What caps a loop? | A call count, plus a timeout per call |

## Check yourself

1. A user clicks twice. Walk through what stops the second order.
2. The email fails after the order is saved. What do you do?

## Notes

- **Source:** FDE course technical session, 2026-07-18, including the build exercise.
- **Corrected:** the class passed the request ID into the prompt for the model to fill into the tool. Passing it as context is safer. The class also said to use a count and not a timer; use both.
- **Added by me:** the unique-key code, the outbox pattern, and the per-action key in the exercise.

**Next: [LangGraph](../langgraph/README.md)** LangChain is done. LangGraph is for when you need to control the steps yourself.

---

[LangChain](./README.md) · [Home](../../../README.md)
