# NOCA's task runtime: models propose, the orchestrator decides

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Read first:** [2. Transactions for agent actions](./02-transactions-for-agent-actions.md), [4. NOCA architecture](./04-noca-architecture.md). Helpful: [orchestrator pattern](../agents/07-harness/10-orchestrator-pattern.md), [making agents robust](../agents/04-keep-it-alive/01-making-agents-robust.md).
**Needed for:** [8. Results and measuring](./08-noca-results-and-measuring.md), [9. Computer use as an FDE](./09-computer-use-as-an-fde.md)

*Question this note answers: inside the sandbox, how does NOCA turn "export the April report" into checked, recoverable work, and how does it decide the task is really done?*

## Why it matters to me

This is the part I can reuse tomorrow without any desktop. My LangGraph agents already have a planner and tool-calling nodes. What they lack is what this runtime adds: a typed plan the code validates, approvals bound to exact arguments, a "done" that must cite evidence, and recovery that checks reality instead of re-running a step. These are also strong answers to "how do you make an agent reliable?" in an FDE interview.

## 1. Three model roles, one deterministic boss

| Role | Model alias (default) | Proposes | Tools |
| --- | --- | --- | --- |
| **Planner** | `noca/planning` | Requirements plus a graph of steps | None |
| **Executor** (one per step) | `noca/general` | Tool calls that carry out one step, then a structured step result | Its profile's tools |
| **Assessor** | `noca/planning` | For each requirement: satisfied, unmet or unknown, with citations | None |
| **Orchestrator** | Plain code, no model | Nothing: it validates, schedules, admits tool calls, records, and decides | n/a |

*No model output changes the task record until the orchestrator has checked it.* A model ending its own turn never counts as success.

## 2. The plan is a typed proposal, not a script

The planner returns requirements and steps. Each step has an ID, a description, a **profile** (`computer_use`, `browser_use` or `terminal_use`), dependency IDs and optional skills. The orchestrator rejects a plan with unknown fields, duplicate steps, unknown or self-referencing dependencies, or a cycle. In other words it checks the plan is a valid **directed acyclic graph** before anything runs.

**Profiles reserve resources.** This is how the scheduler knows which steps can run together:

| Profile | Reserves | Can run alongside |
| --- | --- | --- |
| `browser_use` | Desktop | A terminal step |
| `terminal_use` | Terminal, workspace | A browser step |
| `computer_use` | Desktop, terminal, workspace | Nothing |

Parallel mode (up to 4 executors by default) runs steps whose reservations do not overlap. Managed deployments run sequentially in plan order.

**Replanning keeps verified work.** New instructions, a failed step or an assessment that finds gaps can trigger a replacement plan. The old plan stays active until the new one validates. A completed step is reused only by its ID (`reuse=true`), and only if it finished with cited evidence, left nothing unresolved and its artifacts still exist. The orchestrator restores the recorded step, not the planner's retelling of it.

## 3. Tool admission and approvals

Every tool call the executor proposes passes through the orchestrator.

- **Runs without asking:** screenshots, accessibility reads, zooms, waits, commands recognised as read-only.
- **Needs approval:** desktop actions that can change state, commands not known to be read-only (including any command on the agent's own side), unknown tools, every MCP tool call, and **every browser call** (the first one opens a browser on the target).
- **Approval is bound to the exact call and arguments.** The request is saved, the task pauses at a safe point, and only a matching response resumes it with that exact call. An approval granted against an earlier state of the target lapses if the target changed.
- `run --approve-tools` pre-approves ordinary tools for one task, except file-transfer overwrites, and the pre-approval is dropped after a crash.

The paper is honest about the limit: **approvals are oversight, not a security boundary**. A compromised sandbox holds the controller token and could act without them ([note 7](./07-noca-security-model.md)).

## 4. Context: a task whiteboard, not one long chat

Steps do not share a conversation. Each role gets a **view built from the task record**:

| Role | Sees about earlier steps |
| --- | --- |
| Executor | For steps it depends on: cited evidence up to 2,000 characters each and the last 3 observations at 240 characters. For others: 240-character excerpts |
| Planner | Outcome, state left on the target, recorded facts, brief evidence |
| Assessor | Full observations of steps in the active plan |

When an executor finishes it records **state** (what it left on the target) and **facts** (exact values later steps need, like a file path or a total). A later step can page through full history with `step_details` or reopen a screenshot with `inspect_image`. Inside a long step, optional **compaction** archives older tool exchanges into a handoff summary (objective, constraints, verified progress, remaining work), cutting only between complete call-and-result pairs; `recall_context` reads the archive back. This is the [context engineering](../agents/07-harness/11-sharing-context-with-subagents.md) problem solved with a database.

## 5. Evidence-gated completion

A task is `succeeded` only when:

1. Every required step in the active plan succeeded; none pending, failed or blocked.
2. No action has an unresolved, unknown outcome.
3. Every requirement, including later updates, is **satisfied with cited evidence**, and no question is still open.
4. A final typed result lists each requirement's status and its citations (`step_id` plus `observation_id`).

The work is split: the **assessor** judges what the observations mean; the **orchestrator** checks structure and **eligibility**. An observation is eligible only if it comes from a completed step in the active plan whose effects have settled, with no unresolved calls, and whose artifacts still exist. Loading a skill or re-reading old observations is not new evidence. Wrong citations get up to 2 corrections per plan; then an attended run pauses for a person and an unattended run fails.

**The honest limit:** the check proves each citation is **real and settled**, not that it **supports** the claim. An assessor could cite an irrelevant observation and pass. The gate makes success claims **auditable**, not automatically correct. The paper's own failures include one OSWorld task that finished although its assessment said incomplete, and one WebArena task that reported a change it never made.

## 6. Crash recovery: reconcile, don't replay

The runtime **records intent before acting**: before each batch it commits the in-flight step IDs to SQLite (write-ahead logging, [note 2](./02-transactions-for-agent-actions.md#5-write-ahead-logging-and-checkpoints)). Model and tool calls run outside any transaction. Every write checks task ownership and revision, so a stale runner cannot overwrite newer state.

States: `planning`, `running`, `pausing`, `paused`, `awaiting_input`, `interrupted`, then final `succeeded`, `failed` or `stopped`. On `resume`:

1. The **configuration must match** what the task started with (models, services, parser, skills, MCP). Only limits may change, and the stricter value wins. A continuation never silently runs under a different setup.
2. The runtime compares **target fingerprints**: for the desktop, the controller instance, window identities with their generation and epoch, screen geometry and focused window; for the browser, session, URL, title and interactive elements; for the terminal, the working directory.
3. Lost reads are simply repeated. A call that **may have changed the target** gets an `uncertain_call_id`: an attended run asks the operator what happened and requires fresh approval; an unattended run replans to inspect the target (up to 3 recoveries per task).

## 7. Worked example: exporting a report

From the paper: *"Export the April 2026 sales report from the desktop app to /home/analyst/reports/sales-april.pdf. Check that the month and total in the PDF match the April entry on the sales dashboard."*

```mermaid
flowchart LR
    S1["1. Read dashboard (browser): April 2026, $184,320"] --> S4["4. Check the PDF (terminal)"]
    S2["2. Check destination path is unused (terminal)"] --> S3["3. Export the report (desktop)"]
    S1 --> S3
    S3 --> S4
```

- **Batching.** Steps 1 and 2 reserve different resources and run together; step 3 reserves everything and runs alone; step 4 follows. Each batch's step IDs are committed first.
- **Approvals.** The operator approves the browser calls, each desktop action and the PDF text-extraction command.
- **Whiteboard.** Step 4 receives the export path and the expected month and total as facts.
- **Completion.** The assessor cites the file check for "PDF exists" and both the dashboard observation and the PDF text for "values match".
- **Crash case.** If the app saved the PDF just before the runner died, the checkpoint names step 3 as uncertain. Recovery inspects the dialog or the output path instead of exporting again.

## 8. Budgets and retries

| Limit | Default |
| --- | --- |
| Step attempts per task | 400 |
| Model predictions per step | 400 (one prediction can request several tools) |
| Total model requests | Unlimited unless set; one reserved for assessment when set |
| Model retries | 4 within 120 s, exponential backoff with jitter, honours `Retry-After` |
| Invalid tool-call corrections | 3 |

The provider SDK's own retries are off so every attempt is logged and counted. A call that may have changed the target is **never** retried; it goes to recovery. Running out of budget never counts as success.

## 9. The pattern in my own code

The same split works in LangGraph without a desktop. A sketch of the completion gate:

```python
from pydantic import BaseModel

class Citation(BaseModel):
    step_id: str
    observation_id: str

class Outcome(BaseModel):
    requirement_id: str
    status: str                 # "satisfied" | "unmet" | "unknown"
    citations: list[Citation] = []

def accept(outcomes: list[Outcome], requirements: set[str], eligible: set[tuple[str, str]]) -> bool:
    """Orchestrator check: coverage and eligibility only. Meaning stays with the assessor."""
    ids = [o.requirement_id for o in outcomes]
    if sorted(ids) != sorted(requirements):          # every requirement exactly once
        return False
    for o in outcomes:
        if o.status != "satisfied":
            return False
        if not o.citations or any((c.step_id, c.observation_id) not in eligible for c in o.citations):
            return False
    return True
```

For a ServiceNow agent, "eligible observations" would be API reads made **after** the update (the incident's state is `Resolved`, the work note exists), not the model's sentence "I resolved it".

**Interview line:** "In NOCA the planner, executors and assessor only propose. A deterministic orchestrator validates the plan as a DAG, admits each tool call with approvals bound to exact arguments, checkpoints intent before acting, and accepts success only when every requirement cites a settled observation. After a crash it compares target fingerprints and reconciles uncertain actions instead of replaying them."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Who decides that a task succeeded? | The orchestrator (code), after checking the assessor's citations |
| What makes an observation eligible as evidence? | From a completed step in the active plan, effects settled, nothing unresolved, artifacts present |
| What does the evidence gate not prove? | That the cited evidence actually supports the claim |
| Why does a desktop step run alone? | Its profile reserves desktop, terminal and workspace |
| What is checkpointed before a batch? | The in-flight step IDs |
| What happens to an action with an unknown outcome after a crash? | Marked uncertain; operator asked or target inspected; never blindly retried |
| Why is resuming with a different model refused? | The configuration is part of the task, so results stay explainable |

## Sources

- [NOCA agent architecture](https://github.com/NVIDIA/NOCA/blob/main/agent/docs/architecture.md) and [budgets, retries and audit guide](https://github.com/NVIDIA/NOCA/blob/main/agent/docs/guides/budgets-and-audit.md), read 22 Dec 2026.
- [NOCA paper, arXiv 2612.29645](https://arxiv.org/abs/2612.29645), sections 3.1 to 3.7, Table 2, Table 22 (defaults) and section 11 (limits).
- Added by me: the role table, the mermaid version of the task graph, the Pydantic sketch (my own, not NOCA's code; run locally against three cases: full coverage passes, a missing requirement fails, an ineligible citation fails) and the ServiceNow example.

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
