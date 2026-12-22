# Computer use: how agents operate a desktop, and NVIDIA NOCA

How an AI agent operates a real machine through its screen, browser and shell, and how NVIDIA's open-source **NOCA** (NVIDIA-Labs Open Computer Agent) makes that safe: models propose, deterministic code outside the model decides what takes effect.

Added 22 December 2026 from the [NOCA repository](https://github.com/NVIDIA/NOCA), its [paper (arXiv 2612.29645)](https://arxiv.org/abs/2612.29645) and NVIDIA's [five controls blog post](https://research.nvidia.com/ai-security/five-controls-help-keep-computer-use-agents-within-scope). Start after [agent loops](../agents/03-loops/01-agent-loops.md) and [authorising agent actions](../safety/authorising-agent-actions.md). If vision models are new, read the [vision prerequisites](../vision/README.md#the-flow) V1 to V3 first (V4 before C9). The first three notes here are prerequisites written from zero.

## The flow

Read in this order. Each note has a **Read first** line, a "Why it matters to me" section, an interview line and a Quick Q&A.

```mermaid
flowchart TD
    V1["V1. How an image becomes tokens (vision prerequisite)"] --> V2["V2. How a vision-language model is built (vision prerequisite)"]
    V2 --> V3["V3. Pointing at the screen (vision prerequisite)"]
    V2 --> V4["V4. OCR versus vision models (vision prerequisite)"]
    V3 --> P1
    V4 --> F
    P1["C1. How computer-use agents see and act (prerequisite)"] --> P2["C2. Transactions for agent actions (prerequisite)"]
    P1 --> A["C4. NOCA architecture"]
    P3["C3. Sandboxes, egress and credential brokers (prerequisite)"] --> A
    P2 --> R["C5. Task runtime"]
    A --> R
    P2 --> C["C6. Controllers"]
    A --> C
    C --> S["C7. Security model"]
    P3 --> S
    R --> M["C8. Results and measuring"]
    S --> M
    M --> F["C9. Computer use as an FDE"]
```

| # | Note | What it covers |
| --- | --- | --- |
| V1 to V4 | [Vision models, applied](../vision/README.md#the-flow) *prerequisites, own folder* | How an image becomes tokens, what is inside a vision-language model, grounding a point on the screen, OCR versus vision models and image costs |
| C1 | [How computer-use agents see and act](./01-how-computer-use-agents-see-and-act.md) *prerequisite* | The observe, decide, act loop; screenshots, accessibility trees, screen parsing, CDP; the four core problems; the benchmarks |
| C2 | [Transactions for agent actions](./02-transactions-for-agent-actions.md) *prerequisite* | TOCTOU, optimistic concurrency, the lost acknowledgement, idempotency keys, write-ahead logging, reconcile vs replay, a runnable toy |
| C3 | [Sandboxes, egress and credential brokers](./03-sandboxes-egress-and-credential-brokers.md) *prerequisite* | Blast radius, OpenShell, Landlock, per-binary egress rules, the model router pattern, mTLS and tokens, Cosign and signed manifests |
| C4 | [NOCA architecture](./04-noca-architecture.md) | Host, sandbox and target; components; sandbox-target pairs; native, Codex and Lite loops; a task end to end with the real CLI commands |
| C5 | [Task runtime](./05-noca-task-runtime.md) | Planner, executors, assessor and the orchestrator; typed plans; approvals bound to exact calls; the task whiteboard; evidence-gated completion; crash recovery; budgets |
| C6 | [Controllers](./06-noca-controllers.md) | Computer controller `state_id`, generations and epochs, three checks before a click; browser sessions; the persistent terminal; OmniParser |
| C7 | [Security model](./07-noca-security-model.md) | Five adversaries, properties P1 to P8, the five controls, authority on the target, guarantees by entry point, guardrails limits |
| C8 | [Results and measuring](./08-noca-results-and-measuring.md) | OSWorld, WebArena-Verified, MyPCBench, WeaveBench numbers and caveats; failure analysis; how to measure secure computer use |
| C9 | [Computer use as an FDE](./09-computer-use-as-an-fde.md) | When to use it, a hospital billing scenario, NOCA patterns for my ServiceNow and LangGraph agents, how to try NOCA, interview questions |

## How does this happen, in one paragraph

A model cannot touch a computer. Code takes a screenshot (or reads the accessibility tree, the web page, the shell output), the model replies with one proposed action, and code performs it with operating-system input or the Chrome DevTools Protocol, then looks again ([C1](./01-how-computer-use-agents-see-and-act.md)). NOCA wraps that loop in three domains: a **host** that holds every credential and routes model calls by alias, an **OpenShell sandbox** where the agent runs with no keys and a tight egress allowlist, and a **target** machine where three HTTPS controllers refuse any action whose observation has gone stale ([C4](./04-noca-architecture.md)). Inside the sandbox a deterministic **orchestrator** validates the planner's plan, holds state-changing actions for exact-call approval, checkpoints intent before acting, and marks a task done only when every requirement cites recorded evidence ([C5](./05-noca-task-runtime.md)).

## Jump to

- [The four core problems of computer use](./01-how-computer-use-agents-see-and-act.md#6-why-this-is-hard-in-four-problems)
- [Optimistic concurrency, as SQL and as windows](./02-transactions-for-agent-actions.md#2-optimistic-concurrency-control-occ)
- [The credential broker sequence](./03-sandboxes-egress-and-credential-brokers.md#4-credential-brokers-the-agent-names-the-host-signs)
- [The CLI commands for a first task](./04-noca-architecture.md#6-a-task-end-to-end)
- [Evidence-gated completion and its honest limit](./05-noca-task-runtime.md#5-evidence-gated-completion)
- [The three checks before a click](./06-noca-controllers.md#2-computer-controller-state-bound-actions)
- [Properties P1 to P8](./07-noca-security-model.md#2-eight-properties) and [the five controls](./07-noca-security-model.md#3-the-five-controls-nvidias-blog-version)
- [Restricting an interface does not restrict an effect](./07-noca-security-model.md#4-authority-on-the-target-the-part-no-sandbox-fixes)
- [Same-model, different-harness comparisons](./08-noca-results-and-measuring.md#1-reported-results)
- [Five NOCA patterns for my ServiceNow agent](./09-computer-use-as-an-fde.md#3-five-patterns-to-borrow-without-any-desktop)

## Check yourself

Answer from memory, then open the note.

1. Walk through one loop of a computer-use agent. Who performs the click?
2. A person drags the window between the screenshot and the click. What does a version check do, and what would an idempotency key add?
3. Why does NOCA's sandbox hold no model keys, and how do model calls still work?
4. Name NOCA's three domains and what credentials each holds.
5. What makes an observation eligible as evidence, and what does the evidence gate not prove?
6. Name the three checks the computer controller runs before injecting input. Why is the browser weaker?
7. Which adversary subsumes prompt injection, and why does that make the analysis stronger?
8. Why are approvals "oversight, not a security boundary"?
9. NOCA reports 44.4% and 83.0% on OSWorld 2.1. What do the two numbers mean, and what else would you ask?
10. A client wants an agent for a desktop app with no API. Which questions decide yes or no, and what is the first control you'd insist on?

## Related

- [Vision models, applied](../vision/README.md): how the model reads the screenshot and points at a spot.
- [Agent loops](../agents/03-loops/01-agent-loops.md) and [build an agent loop](../agents/07-harness/06-build-an-agent-loop.md): the loop NOCA wraps.
- [Making agents robust](../agents/04-keep-it-alive/01-making-agents-robust.md): checkpoints and idempotency keys in a general agent.
- [Authorising agent actions](../safety/authorising-agent-actions.md), [layered agent security](../safety/layered-agent-security.md), [SSRF and the confused deputy](../safety/ssrf-and-confused-deputy.md): the security background.
- [Grade the final state](../evals/grade-the-final-state.md) and [benchmarks and contamination](../evals/benchmarks-and-contamination.md): reading computer-use results.

---

[Up one level](../README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
