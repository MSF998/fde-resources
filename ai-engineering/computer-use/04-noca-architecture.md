# NOCA architecture: how one task travels from your terminal to a desktop

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Read first:** [1. How computer-use agents see and act](./01-how-computer-use-agents-see-and-act.md), [3. Sandboxes, egress and credential brokers](./03-sandboxes-egress-and-credential-brokers.md)
**Needed for:** [5. Task runtime](./05-noca-task-runtime.md), [6. Controllers](./06-noca-controllers.md), [7. Security model](./07-noca-security-model.md)

*Question this note answers: what is NVIDIA NOCA, what are its parts, and what actually happens, step by step, when I run a task?*

## Why it matters to me

NOCA (**NVIDIA-Labs Open Computer Agent**) is a full, open-source reference for a production-grade computer-use agent: Go CLI, Python agent on Pydantic AI, FastAPI controllers, a model router, sandboxes. Its shape (sandboxed agent, credentials on the host, typed services on the target) is the shape I would propose to a client that wants an agent operating a legacy desktop app. It is also a good system-design answer for "design a computer-use agent".

## 1. What NOCA is, in one paragraph

NOCA is an **experimental research toolkit** from NVIDIA (Apache-2.0; paper v1 on arXiv 2612.29645, 17 Dec 2026; the changelog still lists everything as "Unreleased", so treat it as early software) for studying **secure** computer use: an AI agent operating a desktop, a browser and a terminal on an isolated target machine. Its central idea is **separating proposal from authority**: models propose plans, actions and "I'm done" claims; deterministic code outside the model decides which proposals take effect and when the task is complete. NOCA does not train models and ships no weights. Any model you can route to (NVIDIA, OpenAI, Anthropic, a local vLLM or Ollama) can fill each role.

## 2. Three domains

```mermaid
flowchart LR
    subgraph Host["Host (holds all credentials)"]
        CLI[noca CLI, Go]
        GW[OpenShell gateway]
        R[Model router :8090]
        RL[Tool relay and transfer broker]
    end
    subgraph SB["OpenShell sandbox (holds only the target's token)"]
        AG[Agent: planner, executors, assessor]
        DB[(Task record: SQLite + artifacts)]
    end
    subgraph TG["Target VM or PC"]
        C1[Computer controller :8000]
        C2[Browser controller :8001]
        C3[Terminal controller :8002]
    end
    CLI --> GW --> SB
    AG -- "model alias, no key" --> R --> P[(Model providers)]
    AG -- "signed calls" --> RL
    AG -- "HTTPS + bearer token" --> C1 & C2 & C3
```

| Domain | Runs | Credentials it holds | What survives a restart |
| --- | --- | --- | --- |
| **Host** | CLI, OpenShell gateway, model router, tool relay, transfer broker | Model provider keys, MCP tool credentials, SSH logins to targets | Registries of sandboxes, VMs and links |
| **Agent sandbox** | The agent loop and the task record | Only the CA certificate and bearer token of **its own** target | The task record (plans, observations, approvals) |
| **Target** | Three HTTPS controllers acting through a logged-in user session | Controller TLS keys and token verifiers | Files and app state; in-memory IDs are lost |

The paper's summary of the failure model: *intent persists in the sandbox, effects persist on the target, but the identifiers that connect the two do not*. That is why recovery must reconcile, not replay ([note 5](./05-noca-task-runtime.md#6-crash-recovery-reconcile-dont-replay)).

## 3. The components

| Component | Language | Job |
| --- | --- | --- |
| **CLI** (`noca`) | Go, Cobra | Creates VMs (Multipass) or registers your own over SSH, manages the OpenShell gateway, creates and links sandboxes, runs the model router and optional NeMo Guardrails, starts and controls tasks |
| **Agent** (`noca-agent`) | Python, [Pydantic AI](https://ai.pydantic.dev) | Planner, executors and assessor; orchestrator; SQLite task store; published as the signed image `ghcr.io/nvidia/noca` |
| **Controllers** | Python, FastAPI | Computer (screens, accessibility, input), browser (Chromium via browser-use and CDP), terminal (persistent shell) on ports 8000 to 8002 |
| **Model router** | Go, inside the CLI | OpenAI-compatible proxy on `127.0.0.1:8090`; maps aliases like `noca/planning` to a provider and model, adds the key, translates to Anthropic's format when needed |
| **Docs site** | Fern | `hosted_docs/` |

## 4. The unit of isolation: one sandbox, one target

Linking a sandbox to a target writes the target's address, CA certificate and token into the sandbox and opens only that target's controller ports in its network policy. Two rules: **a target is linked to at most one sandbox**, and **a sandbox runs at most one active task**. To run eight tasks in parallel you create eight pairs (the README video shows eight VMs from one terminal). Pairs share nothing but the host's container engine, router and model rate limits.

## 5. Three agent loops on the same substrate

| Loop | Who decides each action | Gets runtime guarantees (evidence-gated completion, approvals, checkpoints)? |
| --- | --- | --- |
| **Native** | NOCA's own planner, executor and assessor | Yes |
| **Codex** | OpenAI Codex CLI in its own image, calling the same controllers through the router's Responses API. Its own sandbox and approval prompts are turned off; OpenShell is its only containment | No |
| **Lite** | No model inside: you, a script or an outside agent send one controller request at a time (`noca task send`, `noca task view`) | No; each request is validated against the route catalog and recorded |

Guarantees enforced **below** the loop (sandbox, router, controller authentication, stale-action refusal) hold for all three. That layering is how NOCA can host agents it did not write. Lite mode is also how I could drive the controllers from my own LangGraph agent.

## 6. A task, end to end

From the quickstart, with the model IDs and VM name as placeholders:

```bash
# 1. Host: gateway and model routes (keys stay on the host)
noca gateway start
noca router provider create --name nv --type nvidia --from-existing      # reads NVIDIA_API_KEY
noca router route add --alias noca/planning --provider nv --model <vision-model-id>
noca router route add --alias noca/general  --provider nv --model <vision-model-id>
noca router start

# 2. Target: a Multipass VM with the three controllers installed from a signed package
noca vm create --service-tag "$NOCA_TAG"

# 3. Sandbox: verified image, then link it to the VM
noca sandbox create --name demo --base-tag "$NOCA_TAG"
noca sandbox link demo <vm-name>
noca router probe demo                      # sandbox can reach the router

# 4. Task: start, watch, approve, resume, read the result
noca task start demo --task-id t1 --query 'Take a screenshot and describe the desktop. Change nothing.'
noca task status demo --task-id t1
noca task feedback list demo --task-id t1   # pending approvals or questions
noca task respond demo --task-id t1 --request-id <id> --decision approve
noca task start demo --task-id t1           # resume the same task
noca task result demo --task-id t1
noca task events demo --task-id t1 --limit 100
```

What happens inside after `task start`:

1. The CLI runs the agent inside the sandbox with `openshell sandbox exec` and records the active task locally.
2. The **planner** (via alias `noca/planning`) turns the query into requirements and a graph of steps.
3. The **orchestrator** validates the plan and checkpoints the first batch to SQLite.
4. An **executor** (via `noca/general`) takes a screenshot through the computer controller (read-only, no approval needed), and proposes actions.
5. Any action that could change the target pauses the task with an approval request; you `respond` and resume.
6. The controller checks each action against the observation it was chosen from, runs it, and returns a fresh observation.
7. When required steps are done, the **assessor** cites recorded observations for each requirement. Only if the citations check out does the orchestrator mark the task `succeeded`.

## 7. Where it runs

Operator host: Linux (amd64, arm64), macOS on Apple Silicon, or Windows through WSL2, with Docker, Cosign and (for managed VMs) Multipass. Targets: Linux, macOS and Windows desktops; the computer controller needs a real graphical session (X11 on Linux). This is a laptop-plus-VM setup, not a hosted service.

**Interview line:** "NOCA splits a deployment into host, sandbox and target. The host holds every credential and runs the model router; the agent runs in an OpenShell sandbox that can reach only the router and its own target's three controllers; the target runs desktop, browser and terminal services that check each action against current state. Models only propose; NOCA's code decides what takes effect."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What does NOCA stand for? | NVIDIA-Labs Open Computer Agent |
| What are its three domains? | Host, agent sandbox, target |
| What credential does the sandbox hold? | Only its own target's CA certificate and bearer token |
| How does it run tasks in parallel? | More sandbox-target pairs; each pair runs one task |
| What are the three agent loops? | Native, Codex, Lite |
| Which guarantees does Codex lose? | Evidence-gated completion, approvals, checkpoints, reconciliation |
| How does the agent pick a model? | By alias; the host router maps it to a provider, model and key |

## Sources

- [NOCA repository README](https://github.com/NVIDIA/NOCA) and [CLI architecture](https://github.com/NVIDIA/NOCA/blob/main/docs/architecture.md), read 22 Dec 2026 (cloned at the head of `main`).
- NOCA quickstart (`hosted_docs/docs/quickstart/index.mdx` in the repo) for the command sequence; the published docs live at [nvidia-noca.docs.buildwithfern.com](https://nvidia-noca.docs.buildwithfern.com/noca/docs/quickstart).
- [NOCA paper, arXiv 2612.29645](https://arxiv.org/abs/2612.29645) (v1, 17 Dec 2026), sections 2 and 2.1 to 2.4, Table 1.
- Added by me: the mermaid diagram (simplified from the paper's Figure 1) and the Lite-mode-with-LangGraph remark.

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
