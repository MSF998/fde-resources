# Session 3: Building agents that work

**Source:** Applied AI cohort, session 3

**Read first:** [Agentic AI](./notes.md), [Prompting](../prompting/). See the [learning path](../learning-tree.md#the-learning-path).

Single agent patterns: observe-think-act, Ralph, ReAct, plan and execute, file system as context, checkpoint and resume, human in the loop, and a paper-to-code system.

## What an agent is

An agent is multiple LLM calls in a while loop until the task is finished. It uses tools, memory (today only the context window) and multi-step reasoning. "An agent is just a while loop": the skill is deciding what the loop does and how it ends.

- Claude Agent SDK and the Anti-gravity SDK already wrap these loops (Claude Code and Gemini CLI use them). Writing your own loop works with any model and uses far fewer tokens.
- Measured in the class: the same task took about 12 to 13 seconds in a hand-written loop and 2 to 2.5 minutes in the Agent SDK, because the SDK does a lot more.
- Most real agents are loops inside loops. The "harness" people talk about is exactly that.

**Interview line:** "An agent is an LLM in a loop with tools and an exit condition. I choose the loop pattern for the task, cap the iterations, and decide what goes back into the context."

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

## System design: paper to code

**Goal:** given a research paper, produce working code. The agent reasons, writes code, runs it, and loops for at most K steps.

**Non-functional requirements:**

- A step budget, and observability on cost per run, so you can justify the ROI against a human or deterministic code.
- Isolated execution (a subprocess at minimum, ideally Docker), because generated code can call os.exit or shut the server down.
- Correctness: the code must run and reproduce the paper's trend (not necessarily the exact numbers, and a smaller dataset is fine). This goes in the prompt, not a tool.

**Tools:**

| Tool | Notes |
| --- | --- |
| PDF extraction | An existing library, called as a tool. LLMs read images and LaTeX directly. |
| File read and write | Source of the code the agent produces. |
| Python file executor | A restricted tool, not full bash. Run main.py in a Docker sandbox. |
| get\_section | Semantic lookup over sections (approach, results) so you do not load all 20 to 30 pages. |
| Web search | Constrained: use only for terms it does not know. Otherwise it may find a GitHub repo and copy it. |
| finish | Deterministic exit: save to S3, send Slack, Telegram or email. |

- **Token saving:** a deterministic ingest step splits the paper into sections in a vector DB, and the agent fetches only the approach and results. Use a fallback ladder: sections first, the whole paper if stuck after about five iterations, and web search as the last resort.
- Tools are also a way to structure your flow, not only to reach external systems. Atomic tools let the LLM decide how many calls to make.
- HITL is not needed here, because nothing is high stakes.

**Demo (Isolation Forest paper, ReAct loop):**

- The first run cost more than 5 dollars because the whole paper sat in the system prompt. Better: send the paper as the first user message, or fetch sections by tool.
- The agent picked the anomaly detection section, wrote the code (twice before running, for no controllable reason), hit a missing numpy error, and rewrote the algorithm in plain Python.
- With a bash tool added, it ran pip install numpy and succeeded. It also fixed a random seed to get repeatable output.
- Extensions: reproduce the paper's results, give it AWS infrastructure for a systems paper, add formal verification.
- Know your code's root causes. The instructor's point is that understanding why it behaves a certain way is the skill, since the LLM only does the typing.

**Interview line:** "I would build paper to code as a ReAct loop with a step cap, sandboxed execution, section-level retrieval to save tokens, and a finish tool for deterministic delivery."

## Next session preview

Memory (budgeting, compression, summarization, write strategies), then multi-agent patterns (orchestrator and specialist, critic and refiner, mixture of agents, deadlock), and an incident auto-remediation system with a strict SLA.

## Interview questions

| Question | Short answer |
| --- | --- |
| What is an agent? | An LLM in a while loop with tools and an exit condition. |
| OTA vs ReAct? | OTA observes the environment and acts on it. ReAct writes its reasoning into the context and suits exploratory tasks. |
| What is a Ralph loop? | The same prompt run repeatedly with a fresh context each time, with state in files and git and a completion check. |
| OTA or Ralph? | OTA by default. Ralph for long tasks where the context would bloat. They nest. |
| Why cap iterations? | To avoid infinite loops and runaway token cost. |
| Why output diffs instead of full files? | Smaller output, reviewable, accept or reject, and history. |
| When plan and execute? | When the task splits cleanly up front, you want human review or parallelism. |
| Plan and execute failure mode? | A broken sub-task or hallucinated tool. Re-plan. |
| Why checkpoint and resume? | Crashes and deploys happen mid-run. Save cost and avoid repeating side effects, using idempotency keys. |
| What do you save in a checkpoint? | The full message history, plus metadata like model config, task definition and file timestamps. |
| How do you implement HITL? | Blocking input, polling, approval queues, tool interception, or a human-input tool. |
| How do you run LLM-generated code safely? | Sandbox it in Docker or a subprocess, with a restricted executor tool instead of full bash. |
| How do you control tokens in a paper-to-code agent? | Section-level retrieval, a fallback ladder, and the paper as a message, not in the system prompt. |
| Are system prompts guardrails? | No. Add input validation and deterministic checks in code. |
