# Sandboxes, egress allowlists and credential brokers

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Prerequisite** for [NOCA architecture](./04-noca-architecture.md) and [NOCA's security model](./07-noca-security-model.md).
**Read first:** [Authorising agent actions, section 5: sandbox isolation levels](../safety/authorising-agent-actions.md#5-sandbox-isolation-levels), [hashes, signatures and TLS](../../system-design/auth/02-hashes-signatures-and-tls.md). Docker basics are assumed.

*Question this note answers: if an agent may be tricked by what it reads, how do you limit what it can reach, and how do you let it call paid APIs without giving it the keys?*

## Why it matters to me

At Accenture my agents call AWS Bedrock and ServiceNow with credentials in environment variables inside the same process that reads ticket text written by anyone. NOCA's design answer is "the agent should never hold those keys". This note covers the four building blocks (sandbox, egress allowlist, credential broker, signed artifacts) so the NOCA security notes read easily. The same blocks apply to any agent I deploy for a client.

## 1. Assume the agent is compromised

The security question for an agent that reads untrusted content (web pages, emails, tickets) is not "will the model resist prompt injection?" but:

> If the agent is fully taken over, what can it still reach?

Security people call this the **blast radius**. NOCA's threat model takes the strongest version: an attacker runs arbitrary code inside the sandbox. A misled model can do no more than that, so a bound that holds against arbitrary code also holds against any injection ([note 7](./07-noca-security-model.md#1-threat-model)).

## 2. The sandbox

A **sandbox** is an environment where code runs with limited access to files, processes and network. [Authorising agent actions](../safety/authorising-agent-actions.md#5-sandbox-isolation-levels) lists the levels (process sandbox, container, gVisor, microVM, WASM). Two specifics NOCA uses:

**NVIDIA OpenShell.** An open-source runtime for agents. A **gateway** is its control plane: it creates sandboxes (containers, via Docker or Podman) and enforces filesystem, network and process **policies** on the code inside. Every outbound connection is checked against policy before it leaves. NOCA pins one OpenShell version (`v0.1.4` in its docs at the time of reading) and manages its own gateway.

**Linux Landlock.** A kernel feature (since Linux 5.13) that lets an unprivileged process restrict its **own** file access, and that of its children, for example "writes only under `/tasks/42/`". NOCA uses it as a write guard for commands the agent runs inside its own sandbox: writes go only to the current task's folder. It does not limit reads, and on non-Linux systems those commands are refused rather than run unguarded.

## 3. Egress allowlists, per binary

A perfect filesystem sandbox can still leak data over the network. An **egress allowlist** permits only named destinations. OpenShell goes further: a rule names the **endpoint and the executable** allowed to reach it, and for HTTP, the method and path.

```text
allow  binary=/usr/bin/python3  host=host.openshell.internal:8090  POST /v1/chat/completions
allow  binary=/usr/bin/python3  host=<linked-target-ip>:8000-8002  (controller ports)
deny   everything else
```

(Illustrative, not OpenShell's exact syntax.) So even if the agent runs `curl attacker.example`, the connection is refused, and a Python process cannot call arbitrary paths on the model router.

## 4. Credential brokers: the agent names, the host signs

Giving a sandbox an API key means a compromised sandbox can steal it and use it anywhere. A **credential broker** (also called credential injection or a gateway) fixes this:

```mermaid
sequenceDiagram
    participant S as Sandbox (no keys)
    participant B as Broker on the host (holds keys)
    participant P as Provider (OpenAI, Anthropic, NVIDIA)
    S->>B: POST /v1/chat/completions, model = "noca/planning"
    B->>B: check route and policy, map alias to real model
    B->>P: same request + Authorization: Bearer sk-...
    P-->>B: response
    B-->>S: response (no key)
```

The sandbox only knows an **alias** ("noca/planning"); the host decides which real model and which key. The worst a compromised sandbox can do is spend through the broker within its allowed routes, and that is visible and stoppable. An AI gateway like LiteLLM is the same pattern, and a leaked gateway key is its failure mode ([AI gateway security](../safety/litellm-key-exposure.md)).

NOCA has three brokers on the host: a **model router** (model keys), a **tool relay** (credentials for MCP tools, with signed, nonce-protected requests and per-call approvals) and a **transfer broker** (SSH login to the target, used for file copies).

## 5. Authenticating every hop

| Mechanism | What it proves | Used in NOCA for |
| --- | --- | --- |
| **TLS with a private CA** | The client talks to the real server (server certificate checked against a CA the client trusts) | Sandbox to target controllers |
| **Bearer token** | The caller holds a secret the server knows | Sandbox to controllers |
| **mTLS** (mutual TLS) | Both sides present certificates | CLI to OpenShell gateway |
| **Pinned SSH host key** | The SSH server is the one seen before (trust on first use, mismatch rejected) | Host to target |

## 6. Signed artifacts: supply-chain checks

If an attacker can swap the agent image or the controller package, none of the above matters. Two checks:

- **Cosign** (from the Sigstore project) signs container images. Before creating a sandbox, NOCA verifies the image's signature against an embedded public key and builds from the **digest** (a hash of the exact image), not a mutable tag like `latest`.
- **Signed manifests** for other downloads: NOCA's controller archives come with an Ed25519-signed manifest listing size and SHA-256; the CLI checks signature, size and digest before installing, and again at deployment.

More on this class of attack: [supply-chain attacks on agents](../safety/supply-chain-attacks-on-agents.md).

## 7. What these blocks do not cover

They bound **what the agent can reach**. They do not bound **what it does with what it can reach**. If the agent's target session is a user account with admin rights, the agent has admin rights there. That is why the account you give an agent is a security decision ([note 7, section 4](./07-noca-security-model.md#4-authority-on-the-target-the-part-no-sandbox-fixes)).

**Interview line:** "I assume the agent can be fully hijacked and design so that doesn't matter much: it runs in a sandbox with a per-binary egress allowlist, it never holds credentials because a host broker adds them per request by alias, every hop is authenticated, and every image is verified by digest and signature. What remains is the authority of the account it acts as, so I give it a narrow one."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is blast radius? | What a compromised component can still reach or damage |
| What does OpenShell's gateway do? | Creates sandboxes and enforces filesystem, network and process policy |
| What is Landlock? | A Linux kernel feature that lets a process restrict its own file access |
| Why a per-binary egress rule? | So only the agent process can reach the router, and only on named paths |
| What is a credential broker? | A host service that adds the real credential to a request the sandbox names by alias |
| Why verify an image by digest? | A tag can be moved to a different image; a digest names exact bytes |
| What do these controls not limit? | What the agent does with the target account's permissions |

## Sources

- [NOCA paper, arXiv 2612.29645](https://arxiv.org/abs/2612.29645), sections 2, 5 and 6.2 to 6.5.
- [NOCA CLI architecture](https://github.com/NVIDIA/NOCA/blob/main/docs/architecture.md) (OpenShell gateway, router policy, Cosign, signed manifests).
- [NVIDIA OpenShell README](https://github.com/NVIDIA/OpenShell) (gateway as control plane, policy-checked connections).
- [Linux Landlock documentation](https://docs.kernel.org/userspace-api/landlock.html) and [Sigstore Cosign](https://docs.sigstore.dev/cosign/signing/overview/).
- Added by me: the illustrative allowlist, the sequence diagram and the mechanism table. The allowlist is not OpenShell's real policy syntax.

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
