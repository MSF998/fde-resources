# Claude Code as a harness

**Source:** Cohort session "Build your own agent harness 2" (2026-11-23)

**You are here:** stage 6 of 6 in the [agents flow](../README.md#the-flow), part 2 of 3 in the [harness flow](./README.md#the-flow). Before this: [what a harness is](./notes.md). Next: [build an agent loop](./build-an-agent-loop.md).

**Read first:** [Harness engineering](./notes.md) (the six areas), [Model Context Protocol](../../frameworks/model-context-protocol/). See the [learning path](../../learning-tree.md#the-learning-path).

*Question this note answers: what are the working parts of a real, popular harness, and which of the six areas does each one serve?*

```mermaid
flowchart LR
    A["1. The parts and the flow"] --> B["2. Context: prompt, CLAUDE.md, skills"]
    B --> C["3. Tools, MCP, hooks, permissions"]
    C --> D["4. Orchestration: the loop"]
    D --> E["5. Sub-agents"]
    E --> F["6. Hands-on runs"]
    F --> G["7. A fast-moving target"]
```

The instructor used Claude Code as the worked example because it is the most popular harness, and mapped each part to the six areas from [the previous note](./notes.md#3-the-six-areas). What is true of it is mostly true of Codex and OpenCode too.

## 1. The parts and the flow

```mermaid
flowchart TD
    YOU["You: terminal, desktop app, web or IDE"] --> LOOP["Agent loop (the conductor)"]
    LOOP --> CTX["Context: system prompt, CLAUDE.md, history"]
    LOOP --> LLM["Model API"]
    LOOP --> TOOLS["Built-in tools: read, grep, bash, edit, search"]
    LOOP --> MCP["MCP servers: GitHub, database, Jira"]
    LOOP --> SUB["Sub-agents"]
    LOOP --> HK["Hooks and permissions"]
    TOOLS --> FS["Your files, shell, Git"]
```

The key point: **the model never touches your files.** The model asks, the **harness** acts on your files and returns the result. One request loops through the model several times before it is done.

| Part | What it is | Area it serves |
| --- | --- | --- |
| **Agent loop** | The core program. Builds the context, calls the model, runs the tools the model asks for, feeds results back, and decides when to stop | Orchestration |
| **System prompt** | The harness's own instructions: where the model is working and what tools exist | Context |
| **CLAUDE.md** | A file of your own rules and preferences, loaded into the context | Context, memory |
| **Skills** | Separate instruction files loaded **only when needed** | Context |
| **Slash commands, plugins** | Ways to customise without changing the core program | Tools |
| **Built-in tools** | Read, grep, glob, edit, write, bash, web search | Tool system |
| **MCP servers** | Connections to outside data and services | Tool system |
| **Hooks** | Deterministic scripts that run at fixed points | Constraints, observability |
| **Permissions** | What may run without asking you | Constraints |
| **Sub-agents** | Separate sessions the main one can delegate to | Orchestration |

## 2. Context: prompt, CLAUDE.md, skills

- **A session starts with a cost.** The system prompt, the tool definitions and your instructions can be about 15,000 to 20,000 tokens before you type anything (instructor's estimate, see Notes).
- **CLAUDE.md** holds conventions you would otherwise repeat: money is stored in whole cents, every method needs type hints and a test. It is a form of long-term memory. It is loaded into every session, so a bloated one costs tokens and the instructor said very busy files can make the newer models perform worse. Keep it short and review it.
- **Skills versus CLAUDE.md.** A skill is a runbook or playbook for a kind of task. Why not put it in CLAUDE.md? Because a skill is **just-in-time**: it stays out of the context until the task needs it, which avoids context bloat. CLAUDE.md says how the agent behaves in general. Skills hold the more detailed behaviours. Technically you could put them anywhere.
- **Context is the top of the funnel.** Define the boundary (goal and done), include only relevant material, and give the structure clearly. Leaving the agent with a vague brief means you pay for it later.

The class also asked how to keep the context from bloating across many data sources. The answer given:

1. Know what is in the window (system prompt, tools, history) by reading the **traces**.
2. Keep large data outside and give tools to reach into it.
3. Cull what is not needed. Compaction at about 75% is a fallback, not a plan.

## 3. Tools, MCP, hooks, permissions

**Built-in tools.** The harness ships read, grep, glob, edit, write, bash and search. You can modify or add to them. A tool can be anything, such as grep with a semantic layer on top.

**MCP servers** bring external data in. The instructor's examples: a health dashboard fed by a wearable, Jira (people dislike its interface, so an agent works with it through MCP), and a bank or trading interface. Authenticate once and the agent uses the server's tools. See [MCP](../../frameworks/model-context-protocol/).

**Hooks** are **deterministic** scripts that run at a set point. Claude Code's defaults include a **pre-tool-use** hook (before a tool runs) and a **post-tool-use** hook (after it). Use them to:

- log what a tool did, how long it took and how many tokens it used,
- check a rule that must always hold, because "the model does it 99 percent of the time" is not 100,
- send a case to a human when a condition is met (for example, a bank agent that cannot verify two items),
- take a summary or a checkpoint.

For guardrails, **a hook is how you make the rule certain**, since a prompt only asks.

**Permissions** are the human-in-the-loop layer. Personally, you may accept an auto mode. Claude Code now runs its own classifier that auto-approves actions that look safe for the task, and you can change it. In an enterprise, expect strict permissions and a person approving even routine commands. Regulated industries such as pharma and banking may review every decision to run code or open a file.

**Where do the tools run?** By default Claude Code asks permission to edit files in a folder, and works in a sandbox. Once you grant access to your real files or a server, it works there directly. A student's case: on a staging server it will grep real logs, since you gave it that access. The instructor agreed.

**Settings you do not get.** You cannot set temperature in Claude Code. You choose the **model** and the **effort**. A raw API call can set more.

## 4. Orchestration: the loop

The **agent loop** controls the exchange between you, the model and the tools. In one task it:

1. builds the context and sends it with the list of available tools,
2. gets back either an answer or a request to use a tool,
3. runs the tool (after permission and hook checks, which sit **between the model asking and the tool running**),
4. sends the result back,
5. repeats until the work is done.

This matches the quiz answer: look at the context, decide, use a tool, check the result, repeat. The [next note](./build-an-agent-loop.md) builds it by hand. For the named variants (observe, think, act; Ralph; ReAct; plan and execute) see [how one agent runs](../applied-ai-03-building-agents.md#part-1-how-one-agent-runs-stage-2).

**Session versus model call.** A **session** holds many **model calls**. Each call sends the context (history, tools, request) to the model and gets one response. Within a warm cache, resending is cheap. After it expires, the whole history goes again.

## 5. Sub-agents

A **sub-agent** is a session inside a session, with its **own context window** and its own tools.

| Why use one | Detail |
| --- | --- |
| Protect the main context | A side task burns its own window, and only the result comes back |
| Run in parallel | Independent tasks at the same time |
| Specialise | A different tool set or prompt per sub-agent |

- **Who passes information?** The main session (the orchestrator) decides what a sub-agent gets and receives its result. Sub-agents do not talk to each other by default. You can make them, for example with a script that carries output from one to the next.
- **The tool that starts one.** The orchestrator uses a built-in tool, called Task in the session, to start a defined sub-agent. So the harness spawns it through a tool, and the result returns through the same tool.
- **Nesting.** A sub-agent can have its own sub-agents. The instructor said Claude Code allows five levels. Others in the class argued a sub-agent that delegates becomes an orchestrator itself, and nobody knew exactly how results flow back.
- **Is Claude Code multi-agent?** The capability is there. Whether your use case uses it is your call.
- **Do you need many agents?** A student's team was considering migrating a single agent with tools to a multi-agent design, against online views that one agent with planning is enough. The instructor's advice: try it, because it depends on your case. A workflow that already needs more than a 200,000 token window is a reason to split. Cost rises and quality can fall with bloat.

## 6. Hands-on runs

The instructor ran Claude Code on a small shopping cart repository with four tests, one failing, and mapped each run to an area.

| Task | What happened | Area shown |
| --- | --- | --- |
| "The tests are failing, find out why and fix it" | It ran the tests, read the file, edited it, ran the tests again. Tools used: bash, read, grep, edit. The session showed cost in dollars and time | **Orchestration**: run, observe, edit, re-run |
| "Add a `remove_item` method to the cart with a test and run the tests" | It searched for the right place, read only the relevant files, edited the code and test, and summarised the diff | **Context management**: it finds what it needs rather than reading everything |
| Same request twice, with and without a `CLAUDE.md` saying "money is whole cents, every method needs type hints and a test" | With the file, the new method followed the rules | **Memory**: a written rule changes the result |

Reading the traces afterwards shows which tools ran, how much context each used and what each step cost.

## 7. A fast-moving target

- **Philosophy changes with the model.** Early in the year the advice was to use sub-agents, CLAUDE.md and many skills. A month or two before the session, Claude's team changed the stance: sub-agents are no longer started on their own, you define and invoke them. The instructor's reading: once the model understood the work, the need for scaffolding dropped.
- **Version changes can change cost.** He saw costs balloon after a move between two versions of the SDK, because the way information passed between agent and orchestrator changed and the **cache** no longer applied. Watch cost and cache hits when you upgrade.
- **Every model has its own post-training.** Swapping one model version for another can change behaviour. See [build an agent loop](./build-an-agent-loop.md#6-traces-and-model-changes).
- **Where it runs.** The class asked whether the tools run inside the model or locally. They run in the harness, in a sandbox or on the machine you grant.

**Interview line:** "Claude Code is a harness: an agent loop with a system prompt and CLAUDE.md for context, built-in tools and MCP for action, hooks and permissions for control, and sub-agents with their own context windows. Each is one of the six areas."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Who touches your files, the model or the harness? | The harness. The model only asks |
| What is a hook? | A deterministic script that runs at a set point, such as before or after a tool call |
| Why use a hook for a guardrail? | A prompt only asks. A hook makes the rule certain |
| Where do permission and hook checks sit? | Between the model requesting a tool and the tool running |
| Skill versus CLAUDE.md? | CLAUDE.md is always loaded. A skill loads when a task needs it, which avoids bloat |
| What is a sub-agent? | A separate session with its own context window and tools, started and read by the orchestrator |
| Do sub-agents talk to each other? | Not by default. The orchestrator passes the information |
| Can you set temperature in Claude Code? | No. You choose the model and the effort |
| Why can a version upgrade raise cost? | Changes in how data is passed can break cache reuse |
| What does MCP add to a harness? | A standard way to reach outside data and services |

## Notes

- **Corrected:** none made against the instructor. A student's question about whether the sub-agent tool is a "tool" or the "harness" is answered as the instructor did: both, since the harness starts it through a tool.
- **Added by me:** the stage line, both diagrams, the parts table mapped to the six areas, the table of why to use a sub-agent, the hands-on table's "area shown" column, the interview line and the Q&A.
- **Not verified:**
  - The 15,000 to 20,000 token starting cost and the 75% compaction default.
  - The tool being named Task, and the five levels of nesting, which he said were introduced recently (June). Tool names and limits change between releases.
  - The change of stance on sub-agents, and the cost jump after an SDK upgrade. Both are his account.
  - That Claude Code is not open source while Codex, OpenCode and Pi are.
  - The claim that a very busy CLAUDE.md hurts the latest models.
- **Left out:** the planning for a fine-tuning presentation, the interview-session discussion and the topic wish list, the tool used to draw the diagram, and the questions about prompt injection in shared markdown files beyond the one line that organisations are cautious about downloaded skill files.

---

[Harness Engineering](./README.md) · [Home](../../../README.md)
