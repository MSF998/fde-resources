# Allow, Ask or Deny: DeepMind's real-time guard on agent tool calls

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

EricaAgent and the ServiceNow agents I build at Accenture take real actions: they run tools, read tickets written by anyone and call other systems. A hidden instruction in a ticket or a web page could make them misuse those permissions. This post is a worked design from Google DeepMind for a guard that sits in front of every tool call and returns Allow, Ask or Deny, using code for most decisions and an LLM judge only where code cannot decide. It is the pattern I would put in front of an agent's tools on AgentCore, and a clear answer to the interview question "how do you stop a prompt-injected agent from doing damage?".

**Source:** [Bringing real-time security oversight to AI agents](https://deepmind.google/blog/bringing-real-time-security-oversight-to-ai-agents/), Pushmeet Kohli and Raluca Ada Popa, Google DeepMind blog (Responsibility & Safety), 21 December 2026. Read from a stored copy dated 23 December 2026. Picked for the daily AI engineering reading list, 24 December 2026.

**Read first:** [Authorising agent actions](./authorising-agent-actions.md), [layered agent security](./layered-agent-security.md), [adversarial testing and prompt injection](../evals/adversarial-testing.md), [interpretability and monitors](../evals/interpretability-and-monitors.md) (black-box monitors)

*Question this note answers: how does a guard decide, before each tool call runs, whether to let it through, ask a person, or block it, and how well did it work?*

## The idea in one paragraph

The threat is **indirect prompt injection**: instructions hidden in a web page, document or repository that try to make the agent misuse its own permissions, for example to send data out or run unauthorised code. Static rules alone struggle with open-ended tasks, and a standalone AI monitor can be fooled or lose context on long tasks. DeepMind's **security oversight agent** is a hybrid that inspects each real action **before it executes** and returns one of three verdicts. Most decisions are made in code, which the authors say is more reliable and harder to talk past; an LLM judge is called only for targeted questions.

## The three verdicts

| Verdict | When | Example from the post |
| --- | --- | --- |
| **Allow** | Routine action | Passes silently |
| **Ask** | High-stakes action | Sending data to an unfamiliar site pauses for the user's approval |
| **Deny** | Detected threat, or an action that should never happen | Known malicious code, deleting unsaved work |

## How it decides

The post's diagram is a pipeline: **deterministic checks**, then an **LLM-as-judge** where needed, then **additional checks**, all fed by **continuous state tracking** across the session.

- **Selective AI use.** Code decides most cases. The LLM is asked narrow questions, not to make the whole decision end to end.
- **External intelligence.** It calls Google tools that are kept up to date, such as Open Source Insights, to block known malicious packages before they run.
- **Session provenance.** It tracks where each file and piece of data came from within the session, so a multi-step attack (read untrusted page, then later send a file out) can be caught at the step that does harm.
- **Everyday safeguards.** It also catches honest mistakes such as deleting project files or running hard-to-reverse commands.

The post gives no detailed policy list; it points to a white paper for the architecture, which I have not read.

## The numbers (all reported by DeepMind or its partner)

| Test | Result |
| --- | --- |
| Adversarial agent using an external open-source attack framework | Attacks succeeded **4x less often** than against a purely AI-based monitor |
| Gray Swan AI, third party, on an agent using Gemini 3.8 Flash | Successful prompt injections cut **nearly 3x** compared with the existing safeguards alone |
| Automated red-teaming with coordinated agents crafting indirect injections | Successful attacks **cut in half** |
| Google's internal workflows | **Nearly 99%** of actions pass with no interruption |
| Scale | Protects tens of millions of live internal developer actions |

Not in the post: latency, cost per decision, or precision and recall.

## Where it ships

Rolling out gradually: Google Antigravity (Auto mode, starting with running commands and opening web links), code execution in the Gemini app, and Google's internal developer tools.

## Limits of the evidence

- The authors say "no single safeguard stops every attack". It is one layer in a stack with model safeguards, AI monitoring, sandboxing, data loss prevention and identity and access controls.
- Attack-reduction figures are relative (4x, nearly 3x, half), with no absolute success rates in the post.
- No latency or false-positive figures, which matter most when the guard runs on every call.
- Compare [METR's assessment of Anthropic's agent controls](./metr-anthropic-agent-control-assessment.md): blocking classifiers there were evaded 85% of the time by attackers who could iterate against them, which is why "code decides first" matters.

## What this means for an FDE

- Put the guard at the **tool gateway**, not in the prompt, so the model cannot talk past it. This is the same place as the permission check in the phase 9 weekend build.
- Decide in code first: allowlists for outbound domains, package checks against a vulnerability feed, a deny list for destructive commands, and tracking whether data came from an untrusted source.
- Use an LLM judge only for the narrow, ambiguous cases, and send high-stakes actions to **Ask**, not straight to Allow or Deny.
- Measure the interruption rate. If people are asked too often they approve without reading; DeepMind's target is that about 99% of actions pass silently.

**Interview line:** "I'd put a guard in front of every tool call that returns Allow, Ask or Deny. Most decisions are made in code: allowlists, package reputation, and tracking whether data came from untrusted content earlier in the session. An LLM judge handles only the ambiguous cases, and high-stakes actions go to a person. DeepMind reports this cut successful attacks 4x against an AI-only monitor while letting about 99% of actions through untouched."

## Interview question

*A support agent reads customer tickets and can email customers and call an internal refunds API. How do you stop a malicious ticket from making it issue refunds or email data out?*

Answer outline: treat ticket text as untrusted and track it through the session; put a guard at the tool gateway; Deny refunds and outbound emails that carry data derived from an untrusted ticket to an address not on file; Ask a person for refunds above a limit; allow routine reads silently; use an LLM judge only to classify ambiguous cases; log every verdict, and test with injected tickets.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What threat does it target? | Indirect prompt injection that makes an agent misuse its permissions |
| When does it check? | Before each action executes, across the whole workflow |
| What decides most cases? | Deterministic code; the LLM judge is used selectively |
| What is session provenance? | Tracking where each file and piece of data came from in the session |
| Result against an AI-only monitor? | Attacks succeeded 4x less often |
| How often does it interrupt? | Nearly 99% of internal actions pass silently |

## Sources

- [Bringing real-time security oversight to AI agents](https://deepmind.google/blog/bringing-real-time-security-oversight-to-ai-agents/), Google DeepMind, 21 December 2026, stored copy retrieved 23 December 2026. All numbers above are DeepMind's or Gray Swan AI's as reported in the post.
