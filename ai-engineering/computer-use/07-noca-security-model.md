# NOCA's security model: what a hijacked agent can still reach

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Read first:** [3. Sandboxes, egress and credential brokers](./03-sandboxes-egress-and-credential-brokers.md), [4. Architecture](./04-noca-architecture.md), [6. Controllers](./06-noca-controllers.md). Helpful: [SSRF and the confused deputy](../safety/ssrf-and-confused-deputy.md), [layered agent security](../safety/layered-agent-security.md).
**Needed for:** [8. Results and measuring](./08-noca-results-and-measuring.md), [9. Computer use as an FDE](./09-computer-use-as-an-fde.md)

*Question this note answers: what exactly does NOCA protect, against whom, how, and where does its protection stop?*

## Why it matters to me

A client's security team will ask "what happens if a web page tells your agent to email our data out?" NOCA gives a model answer: name the assets, name the adversaries, list properties with the mechanism behind each, then say plainly what is **not** covered. That structure is worth copying for any agent proposal, and the "five controls" are easy to say in an interview.

## 1. Threat model

**Assets protected:** host credentials (model keys, tool credentials, SSH logins); other tasks and targets on the same host; integrity of relayed tool calls, transfers and approvals; integrity of the task record and its completion claim.

**Trusted:** the operator, the host OS and kernel, OpenShell's gateway and policy enforcement, the target OS. Model providers are trusted to serve requests faithfully, but **model output is not trusted**.

**Five adversaries:**

| Adversary | Example |
| --- | --- |
| Untrusted content | A page or document with instructions crafted to redirect the agent (prompt injection) |
| Faulty model | Picks the wrong action, acts on a stale screen, claims "done" without doing it. A person using the same desktop causes the same staleness without malice |
| **Compromised sandbox** | Arbitrary code running in the sandbox as the agent's user. Subsumes the first two |
| Network attacker | Reads or changes traffic between host, sandbox and target |
| Supply-chain attacker | Swaps the agent image or a controller package |

**Out of scope:** a compromised host, kernel or operator; denial of service; the security of the target machine itself. The paper also says it **does not measure** robustness to injected instructions; it bounds what a misled agent can reach instead.

## 2. Eight properties

| # | Property | Against | Mechanism |
| --- | --- | --- | --- |
| P1 | Host credentials never enter the sandbox | Compromised sandbox | Router adds model keys; relay holds tool credentials; SSH stays on the host |
| P2 | Relayed calls and approvals cannot be forged or replayed | Compromised sandbox, network | Signed requests, nonces, kernel peer-credential checks; approvals stored on the host, bound to sandbox, task, tool schema and exact arguments |
| P3 | A sandbox can call only its own target's controllers | Compromised sandbox | Network policy opens only the linked target's ports; clones get their own credentials |
| P4 | Sandbox egress is limited to an allowlist | Compromised sandbox | OpenShell endpoint-plus-executable rules; router reachable only on named HTTP method and path pairs |
| P5 | Connections authenticate their peers | Network attacker | TLS to controllers checked against the target CA plus bearer token; mTLS to the gateway; pinned SSH host keys |
| P6 | Only verified artifacts are deployed | Supply chain | Cosign signature and digest for images; Ed25519-signed manifests, size and SHA-256 for controller packages, re-checked before deployment |
| P7 | Stale actions are refused; uncertain effects are not replayed | Faulty model | `state_id`, generation and epoch checks and live preflight; checkpoint before dispatch; reconciliation |
| P8 | Success requires cited evidence | Faulty model | Each satisfied requirement cites an eligible observation |

P1 to P4 bound the **blast radius**. Because a misled agent can do no more than a compromised one, the same bound holds for prompt injection **whatever the model does**. P5 and P6 protect the channels and artifacts the bound relies on. P7 and P8 are integrity without an attacker.

## 3. The five controls (NVIDIA's blog version)

NVIDIA's research blog (18 Dec 2026) compresses this into five controls:

1. **Separation of authority:** credentials and reach live outside the agent.
2. **Observation-bound actions:** an action runs only if the interface still matches the state it was chosen from.
3. **Reconciliation instead of replay:** an uncertain action is checked against the target or a person, never blindly retried.
4. **Exact-call approvals:** each approval covers one call with its arguments and lapses if the target changes.
5. **Evidence-gated completion:** done only when each requirement cites recorded observations and nothing is unresolved.

## 4. Authority on the target: the part no sandbox fixes

P1 to P6 bound **what the agent can reach**. They do not bound **what it does inside its own target**. The controllers act through a logged-in user session, so the **target account's permissions** are the real boundary there.

**Restricting an interface does not restrict an effect.** Several paths lead to the same effect:

| Path | Reach | Bounded by |
| --- | --- | --- |
| Desktop input | Any app in the session, including a terminal or browser opened by clicking, and the clipboard | Account permissions and OS policy |
| Browser controller | Any URL, downloads, clipboard reads | Target network and account |
| Terminal controller | Any command or file the account can reach | Account permissions |
| File-transfer broker | Only the task workspace and a per-task folder | Broker confinement |
| Outbound network from the target | Anywhere the target can reach | Target network config. **NOCA does not restrict it**; the sandbox allowlist does not apply to traffic that starts on the target |

So "block the terminal" is useless if the agent can open a terminal window with the mouse. Scope must be stated as **effects** (which files may be read, which destinations may receive data, which settings may change) and enforced where they happen: the account, the OS, the apps, the target's network.

Two more honest points from the paper:

- The browser and terminal controllers check only the bearer token, and **one token serves all three controllers**. The computer controller supports per-token scopes, but deployments currently issue tokens with every scope. Task-scoped tokens are the natural next step.
- **The most direct control available today is a dedicated target account** with only the apps, files and privileges the workflow needs.

## 5. Guarantees depend on how you drive it

| Property | Native | Lite | Codex | Direct request to controllers |
| --- | --- | --- | --- | --- |
| P1 credentials stay out | Yes | Yes | Yes, no tool relay | Not applicable |
| P3 linked target only, P4 egress allowlist | Yes | Yes | Yes (OpenShell is Codex's only containment) | Not applicable |
| P6 verified artifacts | Image and controllers | Image and controllers | Controllers only (Codex image not signature-verified) | Controllers, if installed by the CLI |
| P7 stale actions refused | Yes, plus reconciliation | Yes; uncertain outcomes reported, not reconciled | Yes | Yes |
| P8 evidence-gated success | Yes | No, the caller judges | No | No |
| Approvals | Yes | None | None | None |

Lesson: controls enforced **below** the agent loop (sandbox, router, controller checks) protect any agent you plug in. Controls **inside** the loop (approvals, evidence gate) protect only that loop.

## 6. Input guardrails, and why they are not an injection defence

The router can pre-check user text with **NeMo Guardrails** (a separate local container calling its own safety model). A blocked check returns 403; an unavailable, failed or modifying check returns 503 (**fail closed**); non-text user content returns 400. But it checks **user input at the router only**: not model output, tool arguments, tool results, screenshots, or **web pages the agent reads on the target**. So it is not a defence against indirect prompt injection. NOCA's answer to injection is P1 to P4, not a filter.

## 7. Limits the paper states

- Evidence is checked for **eligibility**, not **relevance**.
- Staleness protection is strongest on the desktop; the browser page and the shell are not versioned.
- **Approvals are oversight, not a security boundary** against a compromised sandbox.
- Authority on the target is the account's.
- Injection robustness is **bounded, not measured** (measurement experiments are in progress, [note 8](./08-noca-results-and-measuring.md#4-measuring-secure-computer-use)).
- Runtime guarantees apply only to the native loop.

**Interview line:** "I'd describe NOCA's security the way its paper does: assume the sandbox is fully compromised, then show it still can't get host credentials, can't forge relayed calls or approvals, can reach only its own target and an allowlist, and runs only signed images. What it can't fix is the target account's authority: a restriction on one interface doesn't restrict the effect, so I'd give the agent a dedicated, minimal account and enforce scope as effects on the target."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Which adversary subsumes prompt injection? | The compromised sandbox: a misled agent can do no more than code running in its place |
| Which properties bound the blast radius? | P1 to P4 |
| Are approvals a security boundary? | No, oversight. A compromised sandbox has the controller token |
| What bounds the agent inside the target? | The target account's permissions and OS policy |
| Does NOCA restrict the target's outbound network? | No |
| What does NeMo Guardrails check here? | User text going to the router only, not content read from the target |
| Name the five controls | Separation of authority, observation-bound actions, reconciliation not replay, exact-call approvals, evidence-gated completion |

## Sources

- [NOCA paper, arXiv 2612.29645](https://arxiv.org/abs/2612.29645), section 6 (Tables 6, 8, 9) and section 11.
- [NVIDIA research blog: five controls that help keep computer-use agents within scope](https://research.nvidia.com/ai-security/five-controls-help-keep-computer-use-agents-within-scope) (18 Dec 2026).
- [NOCA router guardrails doc](https://github.com/NVIDIA/NOCA/blob/main/docs/router-guardrails.md) (403, 503, 400 behaviour; input-only scope).
- Added by me: the "five controls" mapping to properties and the "lesson" under section 5.

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
