# Transactions for agent actions: stale reads, lost replies and safe retries

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Prerequisite** for [NOCA's task runtime](./05-noca-task-runtime.md) and [controllers](./06-noca-controllers.md).
**Read first:** [How computer-use agents see and act](./01-how-computer-use-agents-see-and-act.md). [Making agents robust](../agents/04-keep-it-alive/01-making-agents-robust.md) (checkpoints, idempotency keys) and [queues and streams](../../system-design/07-queues-and-streams.md) (at-least-once delivery) give a head start.

*Question this note answers: which ideas from databases and distributed systems does NOCA borrow, and why does an agent clicking on a screen need them?*

## Why it matters to me

The NOCA paper says its mechanisms "borrow from transaction processing". If I can explain optimistic concurrency, idempotency and write-ahead logging, I can explain NOCA in an interview in two minutes, and I can apply the same ideas to my own LangGraph agents that close ServiceNow tickets or send emails, where a retried step can do the thing twice.

## 1. Time-of-check to time-of-use (TOCTOU)

A **TOCTOU** bug happens when you check something, then act on it later, and it changed in between.

| Step | Database example | Computer-use example |
| --- | --- | --- |
| Check | Read balance = 100 | Screenshot shows "Save" at (100, 40) |
| Something else happens | Another request withdraws 80 | A person drags the window 250 px right |
| Use | Withdraw 50 based on the old 100 | Click (100, 40), which is now some other control |

The model's "thinking time" makes this gap long: seconds, not microseconds.

## 2. Optimistic concurrency control (OCC)

Two ways to stop TOCTOU:

- **Pessimistic locking:** lock the row (or the screen) from read until write. Nobody else can touch it. Safe but blocks others, and you cannot lock a human out of their own desktop.
- **Optimistic concurrency:** do not lock. Remember the **version** you read. When you write, send that version. The server rejects the write if the version moved on, and you read again.

```sql
-- OCC in SQL: the write carries the version it was computed from
UPDATE ticket SET state = 'resolved', version = version + 1
WHERE id = 'INC001' AND version = 7;   -- 0 rows updated means someone changed it: re-read
```

NOCA's computer controller applies this to windows. Each observation gets a `state_id` tied to the window's **generation** (a new window replaces the old one) and **epoch** (a counter bumped on any change the controller knows about). An action carries its `state_id`; if the epoch moved, the action is refused and the agent observes again ([note 6](./06-noca-controllers.md#2-computer-controller-state-bound-actions)).

## 3. The lost acknowledgement

A side effect and the message that reports it are two different things.

```mermaid
sequenceDiagram
    participant A as Agent
    participant T as Target machine
    A->>T: click "Submit order"
    T->>T: order placed
    T--xA: reply lost (network drop, agent crash)
    Note over A: Did it happen? Retry = maybe two orders. Skip = maybe none.
```

No protocol can make "do X" and "know X was done" one atomic event across a network that can fail. Distributed systems live with this and pick one of:

| Delivery | Meaning | Cost |
| --- | --- | --- |
| At most once | Never retry | Can lose the action |
| At least once | Retry until acknowledged | Can do it twice |
| Effectively once | At least once **plus** a way to recognise a repeat | Needs idempotency or a check of the real state |

## 4. Idempotency keys

An operation is **idempotent** if doing it twice has the same effect as once. "Set state to resolved" is idempotent; "add a comment" is not.

To make a non-idempotent call safe to retry, the client sends an **idempotency key**: a unique ID for this intended action. The server stores the result under the key. A retry with the same key returns the stored result instead of acting again. Build the key from the task and step (for example `task1-step3-attempt1`), not a random value per retry.

NOCA's computer controller accepts an `idempotency_key` bound to the caller, route and exact request body. A retry with the same key joins the running request or gets its saved response; the same key with a different body is a conflict. The limit: the records live in memory and are lost if the controller restarts.

## 5. Write-ahead logging and checkpoints

A database survives a crash because it writes **what it is about to do** to a log before doing it (**write-ahead logging**, WAL). After a crash it reads the log and knows which work was in flight.

NOCA does the same with the task: before dispatching a batch of steps, it commits a checkpoint listing the in-flight step IDs to SQLite. Model and tool calls run **outside** any database transaction, and results are committed afterwards. If the process dies in between, the checkpoint names exactly which steps may have had effects nobody recorded.

Two extra database ideas NOCA uses for the task record:

- **Ownership and revision checks.** Every progress write checks that the writer still owns the task and that the record is at the expected revision, so a stale runner cannot overwrite newer state (OCC again, on the agent's own data).
- **Short transactions.** No model or tool call ever runs inside a transaction, so a crash loses only in-flight work.

## 6. Reconcile, don't replay

After a crash, the naive fix is "re-run the last step". For a read this is fine. For an action with an uncertain outcome it may double the effect. **Reconciliation** means: look at the real state of the target (does the PDF exist? is the order in the list?) and decide from that, or ask a person. This is the same idea as Kubernetes controllers comparing desired state with actual state.

## 7. Worked example (run locally)

A toy controller with OCC and idempotency keys:

```python
import uuid

class Window:
    def __init__(self, title):
        self.title, self.epoch, self.buttons = title, 0, {"Save": (100, 40)}
    def move(self, dx):
        self.buttons = {k: (x + dx, y) for k, (x, y) in self.buttons.items()}
        self.epoch += 1          # anything that may change the window bumps the epoch

class Controller:
    def __init__(self, win):
        self.win, self.observations, self.done = win, {}, {}
    def observe(self):
        state_id = str(uuid.uuid4())[:8]
        self.observations[state_id] = self.win.epoch          # remember what version was seen
        return state_id, dict(self.win.buttons)
    def click(self, state_id, x, y, idempotency_key):
        if idempotency_key in self.done:                     # retry of a request we already ran
            return {"status": "replayed", **self.done[idempotency_key]}
        if self.observations.get(state_id) != self.win.epoch:
            return {"status": "refused_stale"}                # optimistic concurrency check
        self.win.epoch += 1
        result = {"clicked": (x, y)}
        self.done[idempotency_key] = result
        return {"status": "ok", **result}

c = Controller(Window("Export"))
sid, buttons = c.observe()
c.win.move(dx=250)                                   # a person drags the window
print(c.click(sid, *buttons["Save"], idempotency_key="task1-step3-a1"))
sid, buttons = c.observe()                           # look again
print(c.click(sid, *buttons["Save"], idempotency_key="task1-step3-a1"))
print(c.click(sid, *buttons["Save"], idempotency_key="task1-step3-a1"))  # reply was lost, client retries
```

Output:

```text
{'status': 'refused_stale'}
{'status': 'ok', 'clicked': (350, 40)}
{'status': 'replayed', 'clicked': (350, 40)}
```

The first click is refused because the window moved; the agent looks again and clicks the right place; the retry does not click twice.

**Interview line:** "An agent acting on a live system has the same problems as a distributed database: stale reads, lost acknowledgements and duplicate retries. I bind each action to the version of state it was chosen from, give side effects idempotency keys, write intent before acting, and after a crash I check the real state instead of replaying."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is TOCTOU? | Acting on a check whose result changed before the action |
| Optimistic vs pessimistic concurrency? | Optimistic: no lock, reject the write if the version moved. Pessimistic: lock from read to write |
| Why can't you make "act" and "know it acted" atomic over a network? | The reply can be lost after the effect happens |
| What is an idempotency key? | A client-chosen ID for one intended action, so the server can recognise a retry |
| What does write-ahead logging give you? | A record of in-flight work, so recovery knows what may have happened |
| Reconcile vs replay? | Reconcile checks the real state before deciding; replay just repeats the action |

## Sources

- [NOCA paper, arXiv 2612.29645](https://arxiv.org/abs/2612.29645), sections 1, 3.5 and 4.1 ("borrow from transaction processing", checkpoints, generations and epochs, idempotency keys).
- [SQLite write-ahead logging](https://www.sqlite.org/wal.html).
- [Stripe: idempotent requests](https://docs.stripe.com/api/idempotent_requests), the best-known public idempotency-key design.
- Added by me: the SQL example, the delivery table and the Python toy (run with Python 3.12, output above).

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
