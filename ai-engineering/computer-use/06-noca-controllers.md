# NOCA's controllers: how a click is checked before it lands

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Read first:** [1. How computer-use agents see and act](./01-how-computer-use-agents-see-and-act.md), [2. Transactions for agent actions](./02-transactions-for-agent-actions.md), [4. NOCA architecture](./04-noca-architecture.md)
**Needed for:** [7. Security model](./07-noca-security-model.md)

*Question this note answers: what runs on the target machine, and how does it stop a correct decision from landing on the wrong control?*

## Why it matters to me

The controllers are plain FastAPI services over HTTPS with bearer tokens: my everyday stack. They show how to design a tool API for an agent that is safe to call from a model: every action names the state it was chosen from, every response says what is known and what is not. I can run them **without** the NOCA CLI or any model, and call them from my own agent.

## 1. Three services, three kinds of state

| Controller | Port | State it owns | How an action is bound to state | Staleness it can detect |
| --- | --- | --- | --- | --- |
| **Computer** | 8000 | Windows, screens, accessibility trees, retained observations | `state_id` plus a visual or semantic target | Window replaced, window changed, focus, geometry, occlusion |
| **Browser** | 8001 | Chromium sessions and tabs | `session_id`, selected tab, element index | Only "this index no longer resolves"; the page is not versioned |
| **Terminal** | 8002 | One persistent shell and its async operations | Command, or `operation_id` for async work | None: each command runs against the shell as it is now |

The paper is explicit that protection is **strongest on the desktop**. Each controller verifies a bearer token over TLS; computer tokens can also restrict operations.

The rule across all three: *an HTTP success, a running process or an accepted operation is not proof of the desired effect*. The agent still has to observe the result.

## 2. Computer controller: state-bound actions

**Versioned desktop state.** When the controller discovers a display, process or window it issues an ID bound to the caller and the service instance. It tracks:

- a **generation**: one lifetime of a window. If an app replaces a window with a new one of the same title, the old generation is invalid.
- an **epoch**: a counter advanced whenever the window may have changed.

An observation (screenshot or accessibility snapshot) records the generations and epochs it was taken under and gets a `state_id` naming **that version of the desktop**.

**The flow for a client:**

1. `GET /accessibility/windows` to find windows and their capabilities.
2. `GET /screenshot/?root_id=...` (visual) or `POST /accessibility/snapshot` (semantic). Keep the `state_id`.
3. `POST /actions` with 1 to 20 ordered actions, all tied to that one `state_id` (or the convenience routes `/mouse/click`, `/keyboard/type`, `/accessibility/action`).
4. Read each action's outcome and the **successor observation** with its new `state_id`. Use that for the next action.

**Three checks before execution** (optimistic concurrency, [note 2](./02-transactions-for-agent-actions.md#2-optimistic-concurrency-control-occ)):

```mermaid
flowchart LR
    O[Observe: state_id issued] --> A[1. Admit: scope, ownership, generations, target grounded in this observation]
    A --> L[2. Lease: after waiting for the lock, re-check epochs]
    L --> P[3. Live preflight: focus, geometry, occlusion right before input]
    P --> D[Dispatch, record outcome, bump epochs, capture successor]
    A -. refused .-> O
    L -. refused .-> O
    P -. refused .-> O
```

| Check | Catches |
| --- | --- |
| **Admission** | Wrong caller, an observation from a replaced window, a target not grounded in that observation, unbalanced held keys |
| **Lease grant** | Changes by other requests while this one waited |
| **Live preflight** | Changes from outside the controller: a person moving the window, a dialog covering the button |

A refused action has **no effect**; the agent observes again. Example from the paper: the window moves before the export click, preflight sees the geometry change, the executor re-captures and clicks the new location.

**Partial batches and retries.** A batch stops at the first failed or uncertain action; earlier actions' effects stay. Each action's dispatch and cleanup are recorded. An optional `idempotency_key`, bound to caller, route and exact body, lets a retry join the running request or fetch its saved response.

**What it does not check.** Epochs only track activity the controller knows about, and preflight checks focus, geometry and occlusion, **not application content**. A change inside an app that leaves those unchanged passes. Idempotency records are in memory and vanish on restart.

**Coordinates.** Each screenshot carries both `capture_px` (the image) and `desktop_px` (the real screen) plus scaling metadata, so a point chosen on a crop or a resized image maps back to the right pixel.

**A direct call** (from the controller docs, trimmed):

```python
import os, ssl, httpx
from pathlib import Path

trust = ssl.create_default_context(cafile=os.environ["NOCA_SERVICE_TLS_CA_FILE"])
token = Path(os.environ["NOCA_SERVICE_AUTH_TOKEN_FILE"]).read_text().strip()

with httpx.Client(base_url="https://localhost:8000", verify=trust,
                  headers={"Authorization": "Bearer " + token}, timeout=45) as client:
    roots = client.get("/accessibility/windows").json()["data"]["roots"]
    root = next(r for r in roots if r["focused"] and "visual_observe" in r["capabilities"])
    state = client.get("/screenshot/", params={"root_id": root["root_id"]}).json()["data"]["state"]
    result = client.post("/keyboard/type", json={
        "state_id": state["header"]["state_id"],      # the action names the observation it came from
        "target": {"focused": True},
        "text": "Hello",
    })
    print(result.json())
```

## 3. Browser controller: sessions and element indices

Built on browser-use and CDP. You create a session; the connection to Chromium opens when first needed. `GET` state returns structured page context (numbered interactive elements) and a screenshot. An indexed action refers to an element from the last read. The controller **rejects an index it cannot resolve** but does **not** check the page is unchanged. After any page change, read state again before using an index. Downloads get their own IDs and are tracked after the click returns; check the file before citing it as evidence.

## 4. Terminal controller: one persistent shell

One Bash (Linux, macOS) or PowerShell (Windows) process, so `cd` and variables carry over between calls, guarded by a lock. To know where a command's output ends, the service appends a **unique completion marker** and reads the exit status (and, in Bash, the working directory) from it. Long commands return an `operation_id` to poll. Two cases leave effects uncertain: an operation recorded as cancelled while the native process keeps running, and a shell replaced after a timeout leaving child processes behind. Files already written persist. A `200 OK` can carry a failed command, so read the result fields.

## 5. Screen parsing (optional)

With the parser on, screenshots come back with labelled element boxes. The packaged integration uses **OmniParser** (how it works: [V3](../vision/03-pointing-at-the-screen-grounding.md#3-way-two-set-of-marks-so-the-model-picks-a-label-instead-of-a-pixel)). The agent sends the image to the router with alias `noca/parser` on `/v1/completions`; the router posts it to the configured parser service and returns its JSON unchanged. If parsing fails, the screenshot is kept and the error recorded. Accessibility actions do not need the parser because they use references from the semantic snapshot.

## 6. Using the controllers on their own

The controllers need no CLI, sandbox or model: install from `controllers/` with Python 3.12, supply a TLS certificate and a bearer-token file, start only the services you need. This is how I could put NOCA's safe action API under a LangGraph agent: my agent observes, picks an action and sends it with the `state_id`; the controller refuses stale actions for me. What I would lose is everything in the native runtime (approvals, evidence gate, reconciliation), unless I build it.

**Interview line:** "NOCA moves the staleness check to the point of execution. The controller that runs a click also owns the observation it was chosen from; every action carries that `state_id`, and the controller re-checks window generation, epoch, focus, geometry and occlusion before injecting input. It is optimistic concurrency control on windows. The browser and terminal can bind actions only weakly, so their results must be re-read before they count."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is a `state_id`? | The ID of one observation, tied to the versions of the windows it saw |
| Generation vs epoch? | Generation: one lifetime of a window. Epoch: a counter of possible changes to it |
| Name the three checks | Admission, lease grant, live preflight |
| What happens to a refused action? | Nothing executes; the agent observes again |
| Why is the browser weaker than the desktop? | The page changes through scripts and network the controller cannot version |
| How does the terminal know a command finished? | A unique completion marker appended to the command stream |
| Does a 200 from the terminal mean the command worked? | No; check the return code and output in the body |

## Sources

- [NOCA target controllers overview](https://github.com/NVIDIA/NOCA/blob/main/docs/controllers.md) and [controllers README](https://github.com/NVIDIA/NOCA/blob/main/controllers/README.md); `controllers/docs/computer.md` for the route list and the client example (read 22 Dec 2026).
- [NOCA paper, arXiv 2612.29645](https://arxiv.org/abs/2612.29645), section 4 (Table 3, Figure 9) and section 5.2.
- Added by me: the mermaid version of the three checks and the "use them from LangGraph" section.

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
