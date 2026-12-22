# Making agents robust: file context, checkpoints and human in the loop

**Source:** Applied AI cohort, session 3 (part 2)

**You are here:** stage 4 of 8 in the [agents flow](../README.md#the-flow). Before this: [agent loops](../03-loops/01-agent-loops.md). Next: [agent memory](../05-memory/01-agent-memory.md).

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

The idea: the context window is small and costly, so the agent treats the file system as **external memory**. It writes things to files and reads them back only when it needs them.

| Technique | What it does |
| --- | --- |
| **External memory** | Notes, tool results and intermediate work go into files instead of staying in the context |
| **Just-in-time loading** | Keep lightweight pointers (file paths, URLs) in the context and load the contents with tools only when needed |
| **Restorable compression** | Drop bulky content but keep its path or URL, so nothing is lost for good |
| **Todo file** | The agent keeps rewriting a `todo.md`, so the goal stays in its recent attention |
| **Note-taking** | A file such as `NOTES.md` survives when the context is trimmed or summarised |

**Re-reading unchanged files.** The session's point: keep metadata on each file read (path, last modified time). If it is unchanged, reuse the copy already in the context. If the modified time changed, reload it. This saves tokens in your own agent, with one catch: you also need to know that the model can **still see** the earlier copy. After a summary or a rewind it may not, and then "unchanged" leaves it with nothing. Claude Code added this de-duplication to its Read tool (2.1.86) and later removed it (2.1.317), so reading an unchanged file there returns the content again.

**Interview line:** "I treat the file system as external memory: keep pointers in the context, load on demand, and make any compression reversible."

## Checkpoint and resume

Every agent is effectively long-running. A pod can die, you may deploy mid-run, or you may run on spot instances. Draining for 5 minutes does not work when an agent can run for 20.

Save the progress after each step, like a save point in a game. A missed-delivery agent, for example:

| Step | What the agent does | What is saved |
| --- | --- | --- |
| 1 | Looks up the order | Messages from step 1 |
| 2 | Phones the customer | Messages from steps 1 and 2 |
| 3 | Books a new delivery slot | **The server crashes here** |

On restart, the program loads the saved messages and hands them to the model as the conversation so far. It carries on with step 3, and the earlier model calls are not run again.

**Terms:** a **pod** is one running copy of your app, a **spot instance** is a cheap cloud server that the provider can take back at short notice, and **draining** means letting running work finish before a server shuts down.

- **Why:** saves LLM cost, makes the system robust, and allows safe deployments.
- **Idempotency keys:** if step 2 placed a phone call (ElevenLabs example) and the run restarts, the customer must not get called again.
- **What to save:** the history (every prompt and response), plus metadata such as model config, task definition and file timestamps. Dump after every successful step to a file, JSONL or a database (Postgres, Mongo, Dynamo). Claude sessions are already JSON files, so you can store them in S3 by session id.
- **Restore:** load the saved messages as the conversation and continue from there. You do not replay the LLM calls.
- **Trade-offs:** you can skip tool calls that a later step already used, but keeping them helps prompt caching.
- **Demo:** designing a URL shortener with plan and execute and a checkpoint.json. After a kill and restart, completed steps are skipped and it resumes at the next one.

**The gap an idempotency key closes.** If the call is made and the server dies *before* the save, the checkpoint says step 2 never happened, and the agent would call again. An **idempotency key** is a fixed ID for one action, such as `order-123-call`:

1. Before acting, the code checks whether the key is already recorded.
2. If it is, the code skips the action and returns the earlier result.
3. If it isn't, it records the key and then acts.

Build the key from the task and the step, not a new random value, or the restarted run will not recognise it. It works best when the service you call accepts the key itself. Otherwise a crash between recording and acting leaves you unsure whether it happened, and you have to check. Checkpoints stop you redoing work; idempotency keys stop you repeating actions.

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

**Is the human really overseeing it?** An approval gate is not enough if the reviewer does not understand what the agent decided. See [human oversight of agents](../../evals/human-oversight-of-agents.md) for how to measure it.

**Interview line:** "I use HITL for high-stakes steps through approval gates, queues or a request-human-input tool, and back it with deterministic validation, because system prompts alone are not guardrails."

**Next: [stage 5, agent memory](../05-memory/01-agent-memory.md).** It covers what an agent remembers and how to keep the context from overflowing.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Why checkpoint and resume? | Crashes and deploys happen mid-run. Save cost and avoid repeating side effects, using idempotency keys |
| What do you save in a checkpoint? | The full message history, plus metadata like model config, task definition and file timestamps |
| How do you implement HITL? | Blocking input, polling, approval queues, tool interception, or a human-input tool |
| How do you run LLM-generated code safely? | Sandbox it in Docker or a subprocess, with a restricted executor tool instead of full bash. |
| Are system prompts guardrails? | No. Add input validation and deterministic checks in code |

## Notes

- **Split out** of the old "Session 3: building agents" note. This is the second half (robustness). Headings keep their names.
- **Moved out:** the paper-to-code system design lives in the worked designs note, which is not part of this flow.
- **Added from the web, not the session:** the technique table, the "can still see" catch, the Claude Code versions and the interview line under "File system as context". Sources: [Manus on context engineering](https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus), [Anthropic on context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents), [Claude Code changelog](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md).
- **Corrected:** the session said terminal agents reuse unchanged files. That is no longer true of Claude Code's Read tool.
- **Added by me under "Checkpoint and resume":** the delivery example, the terms, and the crash-before-save explanation with its key steps. The session mentioned idempotency keys but did not spell these out.
- **Added by me:** the problem-and-fix table and the diagram above it. They summarise the session and add no new claims.

---

[Agents](../README.md) · [Home](../../../README.md) · [Tree](../../learning-tree.md)
