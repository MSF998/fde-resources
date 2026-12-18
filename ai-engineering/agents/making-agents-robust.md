# Making agents robust: file context, checkpoints and human in the loop

**Source:** Applied AI cohort, session 3 (part 2)

**You are here:** stage 4 of 8 in the [agents flow](./README.md#the-flow). Before this: [agent loops](./agent-loops.md). Next: [agent memory](./agent-memory.md).

**Read first:** [Agent loops](./agent-loops.md). See the [learning path](../learning-tree.md#the-learning-path).

*Question this note answers: what happens when the run crashes, the context fills up, or a step is risky?*

```mermaid
flowchart LR
    P1[Context fills with repeated files] --> F1[File system as context]
    P2[The run dies mid-way] --> F2[Checkpoint and resume]
    P3[A step is high stakes] --> F3[Human in the loop]
```

| Problem | What goes wrong | Fix |
| --- | --- | --- |
| Context fills with repeated files | Each iteration re-adds the same text | File system as context |
| The run dies mid-way | A pod dies, you deploy, a spot instance goes. A run can last 20 minutes | Checkpoint and resume, with idempotent side effects |
| A step is high stakes | The model may act on a wrong guess | Human in the loop, backed by checks in code |

## File system as context

- Terminal agents keep metadata on every file they read (path, last modified time). If the file is already in the context and unchanged, they reuse it. If the modified time changed, they reload it.
- This stops each iteration from re-adding redundant text to the context.

## Checkpoint and resume

Every agent is effectively long-running. A pod can die, you may deploy mid-run, or you may run on spot instances. Draining for 5 minutes does not work when an agent can run for 20.

- **Why:** saves LLM cost, makes the system robust, and allows safe deployments.
- **Idempotency keys:** if step 2 placed a phone call (ElevenLabs example) and the run restarts, the customer must not get called again.
- **What to save:** the history (every prompt and response), plus metadata such as model config, task definition and file timestamps. Dump after every successful step to a file, JSONL or a database (Postgres, Mongo, Dynamo). Claude sessions are already JSON files, so you can store them in S3 by session id.
- **Restore:** load the saved messages as the conversation and continue from there. You do not replay the LLM calls.
- **Trade-offs:** you can skip tool calls that a later step already used, but keeping them helps prompt caching.
- **Demo:** designing a URL shortener with plan and execute and a checkpoint.json. After a kill and restart, completed steps are skipped and it resumes at the next one.

**Interview line:** "I checkpoint the full context after each successful step, make side effects idempotent, and resume by reloading the messages instead of replaying the LLM calls."

## Human in the loop (HITL)

Do not trust the LLM blindly when stakes are high. Frameworks that give you durable runtimes with HITL: Temporal (most popular), Agno, DBOS.

**When to ask a human:**

- A top-level confirmation, like Claude asking before each bash command (a decorator on the tool).
- Confidence-based: skip approval when the agent is sure.
- At specific points in a workflow, for example before deployment.

**How to implement it:**

1. Synchronous blocking: Python input() or a UI dialog.
2. Polling: a loop that waits until a response arrives.
3. An approval queue: GitHub PRs are one (approve, then merge and deploy). Or a table in Postgres with an owner per request, plus a Slack message or a UI.
4. Tool call interception: wrap a risky tool.
5. HITL as a tool: define a request\_human\_input tool with a question argument and let the model decide when it needs a human.

**Uses:** approval gates before critical actions, ambiguity resolution ("did you mean Q3 2025?"), risk checkpoints for deletes and database changes, anomalies, quality review (posting to LinkedIn), compliance and audit sign-off. Example: an abandoned-cart agent may negotiate up to a 10 percent discount alone, but a 15 percent request goes to an approval queue.

**Demo and guardrails:** an incident report agent asked for missing facts through the human-input tool. When the system instruction to ask for missing facts was removed, it made up an incident. Without any guardrail it also answered "2 plus 2", like the early public chatbots that people used as free ChatGPT. Lessons:

- System prompts matter, but they are not hard guardrails. Add input checks (for example cosine similarity between the input and the task) and deterministic validation in code (an incident ID must exist in the database).
- Uppercase and markdown bold do affect behavior. Words like "please" do not help and cost tokens.

**Interview line:** "I use HITL for high-stakes steps through approval gates, queues or a request-human-input tool, and back it with deterministic validation, because system prompts alone are not guardrails."

**Next:** [agent memory](./agent-memory.md), then [several agents](./multi-agent-systems.md). To see these loops in a full design, read [paper to code](../evals/worked-designs.md#system-design-paper-to-code).

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Why checkpoint and resume? | Crashes and deploys happen mid-run. Save cost and avoid repeating side effects, using idempotency keys |
| What do you save in a checkpoint? | The full message history, plus metadata like model config, task definition and file timestamps |
| How do you implement HITL? | Blocking input, polling, approval queues, tool interception, or a human-input tool |
| How do you run LLM-generated code safely? | Sandbox it in Docker or a subprocess, with a restricted executor tool instead of full bash. See [paper to code](../evals/worked-designs.md#system-design-paper-to-code) |
| Are system prompts guardrails? | No. Add input validation and deterministic checks in code |

The question on controlling tokens in a paper-to-code agent moved with the design to [worked designs](../evals/worked-designs.md#quick-qa).

## Notes

- **Split out** of the old "Session 3: building agents" note. This is the second half (robustness). Headings keep their names.
- **Moved out:** the paper-to-code system design lives in [worked designs](../evals/worked-designs.md#system-design-paper-to-code).
- **Added by me:** the problem-and-fix table and the diagram above it. They summarise the session and add no new claims.

---

[Agents](./README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
