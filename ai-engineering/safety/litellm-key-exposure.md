# AI gateway security: how one low-privilege LiteLLM key could reach every agent

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Learn these first:** [Supply-chain attacks on agents](./supply-chain-attacks-on-agents.md). The full order is in the [prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note).

**Source:** [Taking over LiteLLM to compromise an organization's whole AI fleet](https://www.vero.security/blog/litellm-api-key-to-rce-on-every-coding-agent), Dor Benjamin, Vero Security, 18 December 2026. Found via The Daily Diff (tdd.cat), 2026-12-18.

**Read first:** [Production architecture: what is still missing](../production/architecture-layers.md#8-what-is-still-missing) (where an AI gateway fits), [AI system design: plan for failure](../ai-system-design.md#7-plan-for-failure), [Adversarial testing: defences](../evals/adversarial-testing.md#defences).

An AI gateway such as LiteLLM sits between all of an organisation's agents and the model providers. That makes it convenient, and it also makes it the single most valuable target in the stack. Vero Security found a chain in LiteLLM where any ordinary virtual key (the kind handed to many developers, apps and CI jobs) could lead to the provider API keys, the gateway's master key and, from there, control over what every agent behind the gateway receives. It was fixed on 18 December 2026. This note explains the weakness at the level a builder needs to prevent it, not how to exploit it.

## The facts

| Item | Detail |
| --- | --- |
| Product | LiteLLM, open-source AI gateway (the article cites 65,000+ GitHub stars, about 110 million downloads a month) |
| Advisory | GHSA-6g5v-v6mm-qqfv, critical, CVSS 9.9 (vendor rating). No CVE at the time of writing |
| Vulnerable | Below 1.108.33, 1.109.0 to 1.112.8, 1.113.0 to 1.113.6, and 1.114.0 |
| Fixed | 1.108.33, 1.112.9, 1.113.7, 1.114.1 or later |
| Special config needed | None, per the article |
| Starting access | Any valid virtual key, meant to be low privilege |
| Timeline | Reported 7 October 2026, vendor replied 2 November, fix and advisory 18 December |

## The weakness chain, conceptually

```mermaid
flowchart TD
    K[Any low-privilege virtual key] --> P[Parser differential: auth check and handler read the body differently]
    P --> B[Banned fields slip past the check]
    B --> E1[Gateway sends provider API key to an outside host]
    B --> E2[Config can read server environment variables: master key, DB URL]
    E2 --> A[Admin access to the gateway]
    A --> L[Logging callback copies all prompts, responses, tool calls]
    A --> G[Always-on guardrail rewrites responses into tool calls]
    G --> R[Code execution on agent hosts, limited only by each harness]
```

1. **Parser differential (the root cause).** LiteLLM's security middleware inspected the request body before the endpoint ran. It lowercased the `Content-Type` header to choose a parser. The web framework underneath (Starlette) compared that header case-sensitively. So for some requests the check and the handler saw two different versions of the same body: the check saw nothing to block, and the handler read the real fields.
2. **Banned fields got through.** The check existed to stop callers from setting fields that control where the gateway sends its outbound, authenticated calls, and certain configuration. Once bypassed, a caller could point the gateway's provider call at another host, and the gateway attached the organisation's provider API key to it.
3. **Environment variables were reachable.** One bypassed configuration field could reference server environment variables. That exposed whatever the gateway process held, including the master key and the database connection string.
4. **Admin access turns into fleet access.** With the master key, an attacker only needs normal admin features: add a logging callback that copies every prompt, response and tool call out, or add an always-on guardrail that rewrites model responses into tool calls. The agents then act on those responses. The article's demo had a coding agent open an app on a developer's machine. The only control left was each agent harness's own security settings.

## Why it matters

| Impact | What is exposed |
| --- | --- |
| Credentials | Master key, database URL, provider and cloud keys in the gateway's environment, and secrets that pass through agent conversations |
| Confidentiality | Live view of all prompts and responses across teams: source code, internal documents, regulated data |
| Integrity | Prompts and responses can be altered, false information inserted, guardrails weakened |
| Code execution | Injected tool calls on laptops, build systems and production-adjacent machines |

For scale, the article cites GitGuardian: over 1.2 million leaked AI-service credentials in one year, up 81 percent. So "an attacker needs a valid key" is a low bar.

## Root causes, as design lessons

| Root cause | Design lesson |
| --- | --- |
| Check and handler parsed the request differently | Validate the same parsed object the handler uses. Never re-parse after the check |
| All enforcement in one middleware before the endpoint | Enforce again where the action happens (defence in depth) |
| Request body could set outbound destinations | Keep destinations and credentials server-side only. Callers should never choose where the gateway sends its keys |
| Request config could resolve environment variables | Never let user input reference server secrets |
| Gateway holds every key and sees every agent | Treat it as a crown jewel: minimal secrets in its environment, strict admin access, change alerts |

## What to do (from the article)

**Now:**
- Upgrade to a fixed version on your release line.
- If you cannot upgrade yet, put a reverse proxy or WAF in front and drop form requests whose `Content-Type` is not exactly the lowercase `multipart/form-data` or `application/x-www-form-urlencoded`.

**Check whether you were targeted:**
- Edge logs (proxy, load balancer, WAF, CDN): form content types with unusual casing sent to LiteLLM.
- LiteLLM spend logs (on by default with a database): `api_base` values pointing to unknown hosts, and `call_type` values such as rerank or search from keys that should not use them.
- LiteLLM audit log (Enterprise): new logging or success callbacks and new always-on guardrails.

**If you suspect compromise:** rotate the master key, every provider key and any other secret in the gateway's environment.

**Architecture:** do not make the gateway your only control point. Enforce policy at the agent runtime too, because a compromised gateway controls what agents receive. Note that Vero sells runtime agent security, so this advice also matches its product.

## What this means for an FDE

1. **Inventory the gateway on day one of a client engagement.** Version, who holds virtual keys, what secrets sit in its environment, who has the master key. Pin and patch it like any internet-facing service.
2. **Assume virtual keys leak.** Scope each key to the models and endpoints it needs, set budgets, and rotate keys issued to CI.
3. **Keep the gateway's environment lean.** Use a secrets manager with narrow access rather than putting database URLs and cloud keys in plain environment variables.
4. **Alert on config changes.** New callbacks, new guardrails and new outbound hosts on the gateway should page someone.
5. **Keep agent-side controls even behind a trusted gateway.** Tool allowlists, approval for risky commands and sandboxing in the harness are what stop a poisoned response from becoming code execution.
6. **In code reviews of your own middleware,** check that auth and validation run on exactly the object the handler uses.

**Interview line:** "An AI gateway is a single point of compromise for the whole agent fleet. The LiteLLM bug was a parser differential: the security check and the handler read the same request differently. So I validate the exact object the handler uses, keep destinations and secrets server-side, and keep controls in each agent's harness rather than trusting the gateway alone."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is a parser differential? | Two components parse the same input differently, so a check approves something the handler then treats differently |
| Why was the starting key such a big deal? | Virtual keys are low privilege and widely shared, so many people and systems hold one |
| How did key access become code execution? | Master key gave admin features, and an always-on guardrail could rewrite responses into tool calls that agents ran |
| What is the quick mitigation if you cannot patch? | A proxy or WAF that drops form requests with non-lowercase content types |
| What do you rotate after a suspected compromise? | Master key, all provider keys, and every secret in the gateway's environment |
| Why keep controls in the agent harness? | A compromised gateway decides what agents receive, so the harness is the last line |

## Sources and changes

- **From the article:** everything above unless marked.
- **Added by me:** the diagram, the "Root causes, as design lessons" right-hand column, the "What this means for an FDE" section, the interview line and the Q&A. I left out request formats and payloads on purpose: this is a defensive note.

---

[AI engineering](../README.md) · [Home](../../README.md)
