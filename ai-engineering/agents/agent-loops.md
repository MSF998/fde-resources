# Agent loops: OTA, Ralph, ReAct and plan and execute

**Source:** Applied AI cohort, session 3 (part 1)

**You are here:** stage 3 of 8 in the [agents flow](./README.md#the-flow). Before this: [when to use an agent](./when-to-use-an-agent.md). Next: [making agents robust](./making-agents-robust.md).

**Read first:** [What an agent is](./what-is-an-agent.md), [Prompting](../prompting/). See the [learning path](../learning-tree.md#the-learning-path).

*Question this note answers: what does the loop inside an agent look like, and which loop do I pick?*

```mermaid
flowchart LR
    A["What an agent is: an LLM in a loop"] --> B["Four loops at a glance"]
    B --> C[OTA]
    B --> D[Ralph]
    B --> E[ReAct]
    B --> F[Plan and execute]
```

## The agent as a loop

An agent is multiple LLM calls in a while loop until the task is finished. It uses tools, memory (today only the context window) and multi-step reasoning. "An agent is just a while loop": the skill is deciding what the loop does and how it ends.

- Claude Agent SDK and the Anti-gravity SDK already wrap these loops (Claude Code and Gemini CLI use them). Writing your own loop works with any model and uses far fewer tokens.
- Measured in the class: the same task took about 12 to 13 seconds in a hand-written loop and 2 to 2.5 minutes in the Agent SDK, because the SDK does a lot more.
- Most real agents are loops inside loops. The "harness" people talk about is exactly that. See [harness engineering](./harness-engineering/).

**Interview line:** "An agent is an LLM in a loop with tools and an exit condition. I choose the loop pattern for the task, cap the iterations, and decide what goes back into the context."

## The four loops at a glance

| Loop | What it does | Use when | Main risk |
| --- | --- | --- | --- |
| **OTA** (observe, think, act) | Run, read the result, fix, repeat | You can observe and test the result (code, QA, forms) | The context grows each iteration |
| **Ralph** | Same prompt again and again, a fresh context each time, state in files and git | Long coding tasks where the context would bloat | Poor fit for chat. Patches can fail |
| **ReAct** | Write the reasoning into the context before each action | Open-ended, exploratory tasks where the path is unknown | Needs real reasoning tokens |
| **Plan and execute** | Plan the sub-tasks first, then run them one by one | The task splits cleanly up front, or you want human review or parallelism | A bad plan (for example a hallucinated tool) |

```mermaid
flowchart TD
    A{Can you split the task into steps up front?} -->|Yes| P[Plan and execute]
    A -->|No| B{Can you run it and observe the result?}
    B -->|Yes| O[OTA]
    B -->|No, it is exploratory| R[ReAct]
    O --> L{Will the context get too big?}
    L -->|Yes, a long coding task| RA[Ralph around the loop]
    L -->|No| OK[Stay with OTA]
```

The chooser table and diagram are my summary of the session. The loops combine: plan first, then run OTA, ReAct or Ralph inside each step.

## Observe, think, act (OTA) loop

Observe the environment, reason about what to do, act, and repeat. It is the human debugging loop: run the code, read the error, fix it, run again.

- **Observe** depends on the domain: code output and errors, the state of a UI (is there a login screen?), test results, pagination state.
- **Uses:** fixing code, QA (test, observe errors, fix), form filling with dynamic fields, scraping with logins and pagination.
- **Always cap the iterations** (the demo used 3) or the loop can run forever.
- **Demo:** a Python file with a typo. Run it as a subprocess, capture stdout, stderr and the exit code, send the code and the error to the LLM, ask for the complete fixed code, replace the file, run again. Fixed in two iterations.
- **Gotcha:** the model did not always wrap the code in the same backticks, so strip the fences in code. Outputting the whole file is wasteful for large files (10,000 lines would not fit well).
- In one session the context keeps growing, since each iteration adds the previous steps. You can choose not to keep history.

**Interview line:** "OTA is run, read the failure, fix, repeat. I capture stdout, stderr and the exit code as the observation and cap the iterations."

## Ralph loop

A loop that feeds the same prompt to the agent again and again until a completion criterion is met. Every iteration starts with a fresh context, and the state lives on disk (the files and the git history).

- **Prompt (for example spec.md):** the task, the completion criteria, and constraints (do not modify this file, add no new dependencies, commit progress with clear messages).
- **Exit condition:** the agent prints an exact marker such as COMPLETE, or a script returns exit code 0 (for example test.sh passes). Similar to Claude's /goal.
- **Why it got famous:** long tasks in one session fill the context, and hallucination rises past a threshold. Ralph checkpoints to files and restarts clean. With Claude Code, the --continue flag keeps the session (context fills up), and leaving it out gives a fresh start.
- **Works best** when the state changes a lot, and for long-running coding tasks.
- **Demo:** a file with 10 bugs, annotated as if a reviewer agent had left comments. Each iteration reads the file fresh, fixes one bug, and outputs a unified diff patch. The patch is applied with git apply (fallback: the patch command), then git add. Some patches failed and the iterations ran out, so a few bugs were left.
- **Why patches:** a diff lets you accept or reject a change, gives history, and avoids rewriting the whole file. Be explicit about the diff format with an example, so the model does not hallucinate it.
- **Cheaper context:** use the error's line number, read about 10 lines above and 20 below with grep or head, use language servers (LSP), or a code knowledge graph (graphify). Claude Code started with a vector DB and switched to grep because it worked better.
- **Guard expensive runs:** run a linter or AST parse first, and only execute if the code is syntactically valid.
- **Nest them:** a reviewer agent leaves comments, Ralph fixes one at a time, a linter checks, and an OTA loop runs and tests. The LLM is acting like a compiler for natural language.
- **Taste matters:** there is no single right loop. Your decisions (diff or full file, how to nest, keeping it decomposable) are the engineering.

**Interview line:** "Ralph is a fresh-context loop with a completion check. State lives in files and git, so the context never bloats, which suits long coding tasks."

## OTA vs Ralph: how to choose

- They are not alternatives. Ralph is a loop around an agent loop, and the agent inside (Claude Code, for example) is itself an OTA or ReAct loop.
- **Default to OTA** when you can observe and test the result. Its weakness is context growth and cost.
- **Ralph** helps when the task is long and the context would blow up. It does not magically fix everything.
- **Chat applications:** Ralph does not fit, because a chat needs one continuous thread. OTA and ReAct are used in production agents in any domain. Ralph is mostly for coding.
- **Legacy migration question:** do it component by component (the strangler pattern), so each part is verifiable (for example a PR per 10 APIs). Smaller context means less hallucination. Divide and conquer only works if the parts are independent and independently verifiable.
- **Which context to keep?** Claude's auto-compaction just summarizes everything. It does not pick and choose, because prompt caching needs a stable context and a miss costs extra round trips. The subject matter expert (you) decides what context a use case needs. For huge reviews, batch (for example 50 functions at a time) with plan and execute.

**Interview line:** "I start with OTA, add Ralph when the context or runtime gets too big, and break big migrations into independently verifiable pieces."

## ReAct (reason and act)

The model's thought is written into the context as a first-class citizen. That reasoning makes the next step easier and more relevant. Use it for open-ended, exploratory tasks. The key idea: thought is precious.

- **Examples:** a support bot that finds the item and places a replacement, a SQL builder that first fetches the schema and then writes the query (better than one shot), a travel planner, an email agent, medical triage.
- **Demo:** a small knowledge base with search, calculator and summarizer tools. The system prompt says: do not use your own knowledge for facts, always use search, do not do math yourself, wait for each observation. Task: find India's population, take 0.1 percent, summarize in one sentence. The context grows step by step, and the 1.44 billion value flows into the calculator call through that context.
- **Reasoning tokens:** in the first demo the thought showed up only as tool calls. For real thinking the model must generate reasoning tokens (a thinking mode, or a prompt like "think step by step and output your thinking"). A paraphrase of the instruction works as well as the exact words.

**Interview line:** "In ReAct I make the model write its reasoning into the context before each action, so each step builds on its own thought. I use it when the path is not known upfront."

## Plan and execute

Break the task into sub-tasks first, then execute them one by one. A human can review the plan. It suits structured, fairly deterministic work: a research report with sub-topics, a feature (plan, design, implement, test), a trip itinerary, a procurement estimate.

- **Share context** between steps when they depend on each other (in a trip plan, day 2 must know day 1 already uses Marina Bay).
- **Risk:** a bad plan (for example a hallucinated tool). Fix it by re-planning.
- **Benefits:** parallel execution of independent steps, and a human can edit the plan. Without either, it behaves much like a thinking-mode agent.
- **Hybrid is the norm:** plan first, then run OTA, ReAct or Ralph inside each step. Open-ended task, use ReAct. Task you can split up front, use plan and execute. Claude Code does both, including spawning sub-agents.
- **Demo (procurement cost for a junior developer setup):** the planner returns a JSON array of steps (happy path only). The executor runs each step with the prior results as context and calls atomic tools (get\_item\_info, calculate\_total). The model decided on one tool call per item.
- **Carrying context across steps:** persist each step's output to a file and pass it to the next. External knowledge is a separate matter (retrieve it with BM25 or semantic search, or let the agent grep), unrelated to Ralph itself.

**Interview line:** "I plan first when the task splits cleanly and run an OTA or ReAct loop inside each step. For open-ended problems I go straight to ReAct."

**Next:** [making agents robust](./making-agents-robust.md): what keeps the loop alive and safe.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is an agent? | An LLM in a while loop with tools and an exit condition |
| OTA vs ReAct? | OTA observes the environment and acts on it. ReAct writes its reasoning into the context and suits exploratory tasks |
| What is a Ralph loop? | The same prompt run repeatedly with a fresh context each time, with state in files and git and a completion check |
| OTA or Ralph? | OTA by default. Ralph for long tasks where the context would bloat. They nest |
| Why cap iterations? | To avoid infinite loops and runaway token cost |
| Why output diffs instead of full files? | Smaller output, reviewable, accept or reject, and history |
| When plan and execute? | When the task splits cleanly up front, you want human review or parallelism |
| Plan and execute failure mode? | A broken sub-task or hallucinated tool. Re-plan |

## Notes

- **Split out** of the old "Session 3: building agents" note, which held two stages. This is the first half (the loops). Headings keep their names.
- **Added by me:** the four-loops table and the loop chooser diagram. They summarise the session and add no new claims.

---

[Agents](./README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
