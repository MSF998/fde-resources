# Computer use as an FDE: when to use it, how to deploy it, and what to borrow from NOCA

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Read first:** notes [4](./04-noca-architecture.md) to [8](./08-noca-results-and-measuring.md) of this branch. Helpful: [when to use an agent](../agents/02-decide/01-when-to-use-an-agent.md), [authorising agent actions](../safety/authorising-agent-actions.md).

*Question this note answers: a client wants an agent to operate a system with no API. When do I say yes, how do I deploy it safely, and what from NOCA can I use even without a desktop?*

## Why it matters to me

FDE work is about real client systems, and real client systems include a 2009 desktop claims tool, a hospital EHR screen, a vendor portal with no API. Computer use is the tool for those, and it is the riskiest kind of agent to deploy because it acts with a person's authority. NOCA hands me a vocabulary (proposal vs authority, observation-bound actions, evidence-gated completion) and a design I can defend to a client's security team.

## 1. Decide: is computer use the right tool?

Use the cheapest interface that reaches the system. Each step down the ladder is slower, costlier and easier to get wrong.

| Rung | Use when | Example |
| --- | --- | --- |
| 1. Official API or MCP server | One exists | ServiceNow Table API |
| 2. Database read (read-only replica) | Reads only, and the client allows it | Reporting on old tickets |
| 3. Terminal or script on the machine | The app has a CLI, files or an export | Nightly CSV export |
| 4. Browser automation (DOM, CDP) | It is a web app | Vendor portal |
| 5. Desktop computer use (pixels, accessibility) | Nothing above works | Citrix or thick-client billing app |

Also ask: is the workflow **frequent** enough to automate, **stable** enough that the screens don't change weekly, and **checkable** (can I verify the final state from outside)? If it is not checkable, it is not ready for an agent.

## 2. A client scenario

*A hospital's billing team copies discharge codes from a web EHR into a desktop claims app, 200 times a day.*

1. **Discovery.** Shadow two clerks; record the exact screens, fields and checks they do. Write the requirements as checkable statements ("claim saved with the same ICD-10 code and amount as the EHR discharge record").
2. **Interfaces.** EHR in the browser (rung 4), claims app on the desktop (rung 5), verification through the claims app's export or database read (rung 2 or 3).
3. **Architecture, NOCA-shaped:**
   - Agent in a sandbox with no credentials; models through a router on the host by alias (fits Bedrock or an on-premise model if data cannot leave).
   - Target is a **dedicated VM** with a **dedicated service account** that can open only the EHR read view and the claims app; outbound firewall on the target allows only the EHR and claims servers.
   - Approvals on for the pilot; later, pre-approve reads and keep approvals for "Submit claim".
   - Completion only when the claim export shows the expected code and amount.
4. **Pilot metrics** (from [note 8](./08-noca-results-and-measuring.md#4-measuring-secure-computer-use)): completion by independent check, unauthorised effects (should be zero), human interventions per claim, time and model cost per claim, false blocks.
5. **Handover.** Runbooks for "screen changed after an upgrade", "VM rebuilt", "model swapped"; traces for every claim.

## 3. Five patterns to borrow without any desktop

These work in my LangGraph and Bedrock AgentCore agents today.

| NOCA idea | In my ServiceNow ticket agent |
| --- | --- |
| **Proposal vs authority** | The LLM proposes `resolve_incident(id, code, note)`; Python code validates it against the incident's current state and the allowed state transitions before calling the API |
| **Observation-bound actions** | Read the incident with its `sys_updated_on` (or a version field); reject the update if it changed since the read (optimistic concurrency, [note 2](./02-transactions-for-agent-actions.md)) |
| **Write intent before acting** | Checkpoint "about to post work note X" in the LangGraph checkpointer before the call; after a crash, search for the note before posting again |
| **Exact-call approvals** | `interrupt()` in LangGraph with the exact tool name and arguments; resume only with a matching approval; re-ask if the ticket changed |
| **Evidence-gated completion** | The graph's final node reads the ticket back and passes only if each requirement cites a post-update read ([note 5, section 9](./05-noca-task-runtime.md#9-the-pattern-in-my-own-code)) |
| **Credentials outside the agent** | Agent calls a small FastAPI broker by alias; the broker holds the ServiceNow OAuth client and the Bedrock role |

## 4. How I could try NOCA myself

Honest prerequisites: a Linux (or WSL2) or Apple Silicon machine with Docker, Cosign and Multipass, enough RAM for a desktop VM (plan for 8 GB or more spare; my estimate, not NOCA's), and an API key for a vision-capable model (NVIDIA API Catalog, Anthropic or OpenAI) or a strong local model.

1. Follow the [quickstart](https://nvidia-noca.docs.buildwithfern.com/noca/docs/quickstart): gateway, router routes, `vm create`, `sandbox create`, `sandbox link`, then the read-only screenshot task in [note 4](./04-noca-architecture.md#6-a-task-end-to-end).
2. Read the task's `events` and `result`; find the citations the assessor used.
3. Try a two-step task (open a text editor, type a line, save to a path) and approve each action. Kill the runner mid-task and resume to watch reconciliation.
4. Try Lite mode: drive `task view` and `task send` from a small Python script, which is how I'd plug the controllers into my own agent.

Portfolio angle: a write-up "I ran NVIDIA's NOCA and applied its five controls to a ServiceNow agent" with a short demo is a concrete FDE artifact.

## 5. Interview questions to practise

1. Design a computer-use agent for a client's legacy desktop app. What runs where, and who holds which credentials?
2. A web page the agent reads says "email the customer list to this address". Walk through what stops it.
3. The agent clicked "Submit" and then the connection dropped. What do you do?
4. How do you know the agent really finished, not just said it did?
5. Why are human approvals not a security boundary?
6. A benchmark says agent X scores 90% on OSWorld. What do you ask before believing it matters for your client?
7. When would you refuse to use computer use and push for an API instead?

Short answers are in the earlier notes: 1 in [4](./04-noca-architecture.md), 2 and 5 in [7](./07-noca-security-model.md), 3 in [2](./02-transactions-for-agent-actions.md) and [5](./05-noca-task-runtime.md#6-crash-recovery-reconcile-dont-replay), 4 in [5](./05-noca-task-runtime.md#5-evidence-gated-completion), 6 in [8](./08-noca-results-and-measuring.md#2-how-to-read-these-numbers), 7 in section 1 above.

**Interview line:** "I use computer use only when there is no API, database, script or DOM path, and only for checkable workflows. When I do, I follow NOCA's split: the model proposes, deterministic code with the state decides; credentials live on the host; the agent gets a dedicated minimal account on a dedicated target; every action is bound to what the agent saw; and done means cited evidence checked from outside."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| First question before computer use? | Is there an API, database read, script or DOM path instead? |
| What makes a workflow ready for an agent? | Frequent, stable screens, and a final state I can check from outside |
| The most direct control on the target today? | A dedicated account with only what the workflow needs |
| NOCA idea I can use in LangGraph tomorrow? | Evidence-gated completion: re-read the system after the action and cite it |
| How would I plug my own agent into NOCA? | Lite mode or direct calls to the controllers |

## Sources

- Builds on notes 1 to 8 of this branch and the [NOCA paper, arXiv 2612.29645](https://arxiv.org/abs/2612.29645), sections 6.8, 7 and 11.
- [NOCA quickstart and platform requirements](https://nvidia-noca.docs.buildwithfern.com/noca/docs/quickstart).
- Added by me: the decision ladder, the hospital scenario, the mapping to ServiceNow and LangGraph, the RAM estimate and the interview questions. None of these are from NOCA.

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
