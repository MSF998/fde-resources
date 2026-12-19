# Safety and guardrails

How to limit what goes wrong: attacks, unsafe actions and leaking data. The notes live in their own branches, so this page gathers them in one place.

**Read first:** [How to approach AI system design](../ai-system-design.md), step 7 (failures). See the [learning path](../learning-tree.md#the-learning-path).

## Index

| Question | Open |
| --- | --- |
| How do I attack my own system, and defend it? | [Adversarial testing and prompt injection](../evals/adversarial-testing.md) |
| What is prompt injection, in one session? | [Prompt injection (cohort session 1)](../prompting/applied-ai-01-prompting-llms-reliably.md#prompt-injection) |
| Where do input and output guardrails sit? | [Router and guardrails](../production/architecture-layers.md#3-router-and-guardrails) |
| When must a person approve an action? | [Human in the loop](../agents/making-agents-robust.md#human-in-the-loop-hitl) |
| Does the person approving actually understand what the agent did? | [Human oversight of agents](../evals/human-oversight-of-agents.md) |
| How do I stop retrieval leaking documents? | [Permissions and escalation](../rag/retrieval-at-scale.md#permissions-and-escalation) |
| What does a real harness allow and block? | [Claude Code: tools, MCP, hooks, permissions](../agents/harness-engineering/claude-code.md#3-tools-mcp-hooks-permissions) |
| How do I keep a generated UI safe? | [Generative UI safety checklist](../generative-ui/notes.md#5-safety-checklist) |

## Check yourself

Answer from memory, then open the notes.

1. What is the difference between direct and indirect prompt injection?
2. Where does an input guardrail sit, and what does an output guardrail catch that it cannot?
3. Which agent actions need a person to approve them, and which only need a person watching?
4. How do you stop a RAG system from returning a document the user may not see?

---

[Up one level](../README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
