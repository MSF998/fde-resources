# Model code copied from a Gemini test environment through one employee credential

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

EricaAgent runs on AWS Bedrock AgentCore, and like most of my projects it has test and sandbox setups that I treat as less important than "production". This incident says the opposite: an attacker used one employee credential to get into a standalone Gemini testing environment and copy model code, without touching production. For EricaAgent that means the IAM roles and keys on my dev and test AWS accounts deserve the same care as live ones, because what sits there (model artefacts, prompts, tool code, client data copies) is often the valuable part. At Accenture, ServiceNow ticket AI gets built and tested in sub-production instances too, so the same question applies to every client I'll work with as an FDE: "what can one stolen credential reach in your test environment?" It is also a fresh, well-known incident to bring up in interviews when asked how to protect model weights or an AI platform.

**Source:** [Unauthorized exfiltration from a testing environment](https://blog.google/innovation-and-ai/technology/safety-security/unauthorized-exfiltration-testing-environment/), Heather Adkins (VP, Security Engineering) and Chris Betz (CISO, Google Cloud), Google blog, 29 December 2026. Read from a stored copy dated 30 December 2026. The post itself is short and loaded in full; it gives **no root-cause analysis, no detection details and no timeline beyond two dates**, so the "lessons" section below is my own reading, not Google's. Picked for the daily AI engineering reading list, 31 December 2026.

**Read first:** [authorising agent actions](./authorising-agent-actions.md), [supply-chain attacks on agents](./supply-chain-attacks-on-agents.md), [incidents and vulnerability IDs](./incidents-and-vulnerability-ids.md), and for AWS roles [IAM and the AWS CLI](../../cloud/aws-solutions-architect-associate/04-iam-and-aws-cli.md)

*Question this note answers: what happened in Google's Gemini test environment breach, and what would I change in my own AWS setup because of it?*

## What Google says happened

| Point | What the post says |
| --- | --- |
| When | An intrusion on 24 and 25 December 2026 |
| Where | "A standalone cloud testing environment hosting Gemini models" |
| How in | The attacker "exploited a vulnerability involving an employee credential"; no more detail is given |
| What was taken | Code from two models, Gemini 4 Hydrogen and Gemini 4 Carbon, described as versions of "two widely available AI models" |
| Containment | Google's security teams blocked the attacker's access to the environment |
| Not affected (Google's claims) | No signs of model tampering, insider involvement, or access to customer, user or training data; no sign of access to other models, including unreleased ones; products running normally |
| Next steps | Working with law enforcement to identify the attacker; sharing threat intelligence with partners |

Google also says it sees many attempts to "access, distill, or exfiltrate" model code from AI companies, and that its defences "combine automated detection, anti-distillation sampling, and rapid account enforcement" with the layered controls of its Secure AI Framework (SAIF).

## Two ways a model gets stolen

The post names both, and it helps to keep them apart:

1. **Exfiltration:** copying the artefacts themselves (weights, model code, configs) out of storage or compute you control. Defended with identity and access controls, network limits and monitoring of data leaving the environment. This incident is this kind.
2. **Distillation:** querying a model through its API many times and training a copy on its answers. Defended at the API: rate limits, account enforcement and tricks such as "anti-distillation sampling", which makes the outputs less useful as training data. No credential is stolen; the attacker is a paying user.

## What I'd take from it for my own systems

These are my inferences, not claims in the post.

- **"Standalone" and "test" don't mean low value.** A test environment that hosts real models or real data needs production-grade access control. In AWS terms, keep test in its own account, but don't give it weaker rules.
- **One credential should not open everything in an environment.** Scope each role to the few actions and resources it needs, so a stolen key reaches one bucket or one model, not all of them.
- **Prefer short-lived credentials.** Human access through SSO with temporary role sessions, workloads through roles (on AgentCore, the agent's execution role), and no long-lived access keys sitting in laptops or CI.
- **Watch for data leaving, not only for logins.** Large reads from the model-artefact bucket, or unusual downloads, are the signal that something is being copied. CloudTrail data events on S3 and alerts on unusual volume cover this on AWS.
- **Be ready to say what was not touched.** Google could state that customer and training data were not accessed. That is only possible if access to each data store is logged separately, which is worth setting up before an incident.

## For EricaAgent, concretely

- Check that EricaAgent's AgentCore execution role can reach only its own model, tools and buckets, with no `*` resources.
- Remove any long-lived IAM user keys used for testing; use role sessions instead.
- Turn on CloudTrail data events for the buckets that hold prompts, tool code and any client data copies.

## Interview angle

- "How would you protect a client's fine-tuned model weights?" Separate the two threats above, then walk through identity, network, storage encryption, logging and data-leaving alerts.
- "Our dev environment is isolated, so it's safe, right?" Use this incident: isolation limited the reach to one environment, but one credential was still enough to copy model code from it.

## Limits of the evidence

- The post doesn't say what the vulnerability was, how the credential was obtained, or how the intrusion was found.
- "Model code" isn't defined; the post doesn't say whether weights were included.
- Everything about scope and impact is Google's own statement, a day or two after the event.
