# Harness Engineering

**Source:** FDE course, technical session 10 (2026-07-29), and the cohort session "Build your own agent harness 1" (2026-11-16)

**You are here:** stage 6 of 6 in the [agents flow](../README.md#the-flow), part 1 of 3 in the [harness flow](./README.md#the-flow). Before this: [several agents](../applied-ai-04-memory-and-multi-agent.md#part-2-several-agents-stage-5). Next: [Claude Code as a harness](./claude-code.md).

**Read first:** [Building agents](../applied-ai-03-building-agents.md), [Evals](../../evals/evals.md). See the [learning path](../../learning-tree.md#the-learning-path).

*Question this note answers: what surrounds the model in a real agent, why is the model alone not enough, and how do I find which part is at fault?*

```mermaid
flowchart LR
    A["1. What a harness is"] --> B["2. Why a bare model is not enough"]
    B --> C["3. The six areas"]
    C --> D["4. Debug by symptom"]
    D --> E["5. Seeing what it did"]
```

## 1. What a harness is

**Harness engineering** is managing models, tools, memory and skills effectively. The model is one part. The **harness** is everything around it that turns a model into an agent you can run in production.

The formula the cohort used: **agent = model + harness.** The model predicts the next piece of text, and the lab that trained it sets the ceiling. The harness decides how much of that ceiling you actually get.

The harness is also where the job is. As an FDE or AI engineer, much of the work is not one-off prompts. It is setting up systems that run the same way again and again for a marketing, sales, finance or developer team, with the right context, the right permissions and a human in the loop where it matters.

**Earlier list of parts (session 10):**

| Part of the harness | What it does | Where it is covered |
| --- | --- | --- |
| System prompt | Sets the persona, rules and output | [Prompting](../../prompting/) |
| Tool definitions | What the agent can do | [MCP](../../frameworks/model-context-protocol/) |
| Memory | What it remembers and what stays in the context | [Memory](../applied-ai-04-memory-and-multi-agent.md#part-1-memory-stage-4) |
| Routing logic | Which agent or step runs next | [Several agents](../applied-ai-04-memory-and-multi-agent.md#part-2-several-agents-stage-5) |
| Output validation | Checks before anything is acted on | [Make it reliable](../../prompting/applied-ai-01-prompting-llms-reliably.md#part-2-make-it-reliable-stage-3) |
| Feedback loop | Results and errors go back to the model | [Agent loops](../applied-ai-03-building-agents.md#part-1-how-one-agent-runs-stage-2) |

The later session regrouped the same ideas into six areas (section 3). Both lists describe the same thing, from the inside (parts) and from the behaviour (what goes wrong).

```mermaid
flowchart LR
    U[User] --> H
    subgraph H["The harness"]
        SP[System prompt] --> M[Model]
        M --> T[Tools]
        T --> V[Output validation]
        V --> M
        MEM[Memory] --> M
    end
    H --> O[Result]
    H -.traces and metrics.-> OB[Observability]
```

The table of parts and the diagram are my summary.

### Ready-made harnesses, toolkits and your own

| Kind | Examples | Use when |
| --- | --- | --- |
| **Finished harness (product)** | Claude Code, Codex, OpenCode, Pi | You want a working agent now. Many organisations just use one |
| **Toolkit or framework** | Google ADK, LangGraph | You build your own harness from parts. LangGraph is a way of structuring the flow, and the instructor preferred it to raw LangChain |
| **Your own** | Built on a toolkit or a thin loop | The same flow runs hundreds of times a day, or you must control tools and permissions tightly |

The instructor's picture: a LEGO set. The finished harnesses are built models, and the frameworks are the bricks. See [Claude Code as a harness](./claude-code.md) and [building a loop](./build-an-agent-loop.md).

## 2. Why a bare model is not enough

The first session ran a plain model call (a free model through OpenRouter) and tried things it should and should not manage. One lesson per row.

| What you try | What happens | What fixes it |
| --- | --- | --- |
| Ask the same question twice | Often the same answer, **never guaranteed** | Nothing makes a sampled model fully deterministic (see Notes) |
| Rewrite, summarise, extract JSON, write a short function | Works well, because all the context is in the prompt | Nothing needed |
| "My name is Rutvik, remember it", then a second call | It forgets. **Every API call is stateless** | The app **resends the whole conversation each time**. Chat "memory" is just that |
| Ask for today's news or a live price | It cannot know, or it invents | A **tool** that calls an API |
| Ask it to read a file in the current folder | It says it has no access | File tools in a harness |
| Count letters, multiply large numbers | Unreliable | A calculator or a Python tool, plus a way to **verify** |
| Ask about a library method that may not exist | May make it up confidently | Retrieval or a tool to check |

The same applies to a reply you read: the API returns more than text. It returns a **finish reason** (`stop`, or `length` when the output limit or the context window is hit), token counts (prompt, completion, total), and sometimes reasoning text. The instructor's warning: do not trust visible reasoning text as the true cause of an action (see Notes).

**Memory in a chat app.** Resending the history is why a long chat gets costly. Providers offer **prompt caching**, which keeps the already-computed part of the prompt warm on their server for a short window, so resending it is cheaper and faster. Return after the cache expires and you pay full price again. This is why changing models mid-task, or changing the system prompt, can wipe out savings.

**Interview line:** "A model is stateless and cannot act. The harness gives it memory by resending history, tools to act and look things up, and checks to verify the result. Agent equals model plus harness."

## 3. The six areas

The session grouped what a harness provides into six areas. This is the checklist for building one and the checklist for debugging one.

| Area | The question it answers | What it covers |
| --- | --- | --- |
| **Context management** | What does the model see? | Role, goal and expected outcome; **selection and exclusion** (give relevant material, leave out the rest, because noise costs attention and money); structure (fixed rules, task, run state, outside evidence in stable layers) |
| **Tool system** | What can it touch, and when should it call it? | The tools, their descriptions, **when to call** (guard against over-calling and under-calling), and what happens to results |
| **Orchestration** | What happens next, and when does it stop? | The **agent loop**: steps, decision points, intermediate artifacts, **termination conditions**, escalation to a human |
| **State and memory** | What persists? | Run state inside a session, session memory the later steps need (also across compaction), and long-term memory across sessions |
| **Evals and observability** | How do I know it works, and what did it do? | Structured traces, then evals built on them |
| **Constraints and recovery** | What keeps it safe, and how does it survive failures? | Permissions, hooks, sandbox walls, validation, retries and fallbacks, checkpoints |

### Context management in practice

- A **200,000 token window** is shared. The system prompt and the tool definitions come first. Around **75%** full, Claude Code summarises the conversation (**compaction**) by default (instructor's figure, see Notes).
- **Do not paste a repository, a database or a file system into the window.** Keep it outside and give the model **tools** that look inside it. Only the small snippets it fetched enter the window.
- **Retrieval counts.** Claude Code finds code with **grep** (a text and pattern search), which the instructor called a naive but real form of retrieval. A better tool, such as a semantic or hybrid search (lexical plus embedding), can mean fewer calls and lower cost. This also settled a classroom debate: pass the whole corpus when it fits, or retrieve a slice when it does not. Both ground the answer. The goal is the same: the relevant material and nothing else.
- One research idea the instructor named but did not teach: **recursive language models**, where the model never receives the whole context but calls itself or other models on snippets it fetches as variables.

### Who judges the agent's work?

A quiz question the class debated.

| Judge | For | Against |
| --- | --- | --- |
| **The same agent** | Has the most context | Biased, shares the model's blind spots, and quality drops after a long context |
| **A separate reviewer** (a fresh session, ideally another model) | The only option at scale, for example a job that runs a thousand times a day | You must build and tune it, and it must handle many cases |
| **A human** | Best for something you own and are building | Cannot scale |

The instructor's view: for his own codebase, he judges. At scale, a separate reviewer. Nothing is perfect, and even the best option needs work.

### Sub-agents and who talks to whom

In Claude Code, sub-agents do not talk to each other by default. The **orchestrator** (the main session) sends work to a sub-agent and the sub-agent reports back to it. "The kids do not talk to each other, an adult in the room passes the information." You can make them exchange information through a script that carries it. See [Claude Code as a harness](./claude-code.md#5-sub-agents).

## 4. Debug by symptom

If you cannot say which area failed, you cannot fix it. The instructor's exercise, as a table. Look first at the area in the second column.

| Symptom | Look first at |
| --- | --- |
| Quality varies even with identical inputs | **Context management**: is the role, goal and information always present? |
| It makes things up although the right tool exists | **Tool system**: does it have the tool, and do the traces show it tried and failed to find the right file? |
| Each piece looks good, but the whole is incoherent | **Orchestration**: how information flows between steps |
| It asks things it already knew yesterday | **State and memory**: every session starts from zero |
| Failures are found only by users | **Evals and observability**: no data on what it did, or evals that do not match real use |
| One flaky call wipes out a long run | **Constraints and recovery**: checkpoints and retries |

Another quiz case: a 10 step job fails at step 9 because of a brief network error. A sound harness retries and resumes from a checkpoint, not from step 1. See [checkpoint and resume](../applied-ai-03-building-agents.md#checkpoint-and-resume).

## 5. Seeing what the harness did

You cannot fix an agent you cannot see. The session introduced the vocabulary:

| Term | What it means |
| --- | --- |
| **OpenTelemetry (OTel)** | An open-source framework for collecting observability data from applications: traces, metrics and logs |
| **Trace** | One complete run, for example one request and response cycle |
| **Span** | One step inside a trace |
| **Metrics** | Logs, traces and spans aggregated and turned into charts |

A trace holds spans. A metric summarises many traces. For how to use them, including the five-layer way to diagnose a bad run, see [observability](../../observability/notes.md#diagnose-by-layer).

**Agent observability differs from ordinary observability.** You still need latency and token counts. You also need a **record of what the agent decided**: what the orchestrator did, which tool it chose, what the tool returned, and what was handed to a sub-agent. Agent evals are built on that record. Tools named for storing traces so they can be queried: LangSmith, Weights and Biases, Phoenix.

Two kinds of agent eval, as the instructor framed them:

1. **Behaviour:** did it take sensible steps, in a sensible number of attempts and tokens?
2. **Output:** given this input, did it produce what you wanted? Gather about 500 examples, as with RAG.

**AgentCore** (the managed AWS service) creates its own virtual environment for the agent. The one link the course gave is in [resources](./resources.md). For the AgentCore pieces see [AgentCore](../../cloud/amazon-bedrock/agent-core.md) and [AgentCore observability](../../observability/agent-core-observability.md).

**Interview line:** "The model is one part of an agent. The harness is context, tools, orchestration, memory, evals and constraints around it. When something fails I match the symptom to one of those six areas, then confirm it in the traces."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is harness engineering? | Managing models, tools, memory and skills effectively. It is the system around the model |
| What is an agent? | The model plus the harness |
| What are the six areas of a harness? | Context management, tool system, orchestration, state and memory, evals and observability, constraints and recovery |
| Why does a chat app seem to remember? | It resends the whole conversation on every call, since each call is stateless |
| Why not paste the whole repository into the context? | Noise costs attention and money, and compaction loses detail. Give tools that fetch what is needed |
| Who should judge an agent's output? | A separate reviewer at scale, a human for work you own, and not only the agent itself |
| Quality varies with identical inputs: where do I look? | Context management |
| It asks again for what it knew yesterday: where? | State and memory |
| What is OpenTelemetry? | An open-source framework for collecting traces, metrics and logs |
| Trace vs span? | A trace is one complete run. A span is one step inside it |
| What is a metric? | An aggregate of logs, traces and spans, turned into a chart |

## Notes

- **Restructured** from a short outline (session 10) by adding the November session. Session 10's points (the harness, OpenTelemetry, traces and spans, metrics, and AgentCore's own environment) are all kept.
- **Corrected:**
  - The session said temperature zero "tends to zero" like a limit and so does not guarantee the same output. That explanation is loose. At temperature zero a model picks the most likely token, but outputs can still differ, for example from floating point and request batching on shared hardware. The conclusion stands: never rely on identical output. The session also said newer models often drop the temperature setting and expose an "effort" setting instead.
  - The session described the KV cache as tokens being "attention scores". The cache stores the computed keys and values for earlier tokens so they need not be recomputed, which is why reuse saves compute and latency.
- **Added by me:** the stage line and diagrams, the parts table of the earlier list, the bare-model table layout, the debug-by-symptom table layout, the judge comparison table, the two interview lines and the Q&A.
- **Not verified:**
  - Cache lifetimes: the instructor said Claude offers 5 minutes and 1 hour, and OpenAI 30 minutes and 12 hours, and said he might be off.
  - The default compaction trigger of about 75%.
  - His claim that models now show reasoning text that does not reflect the real cause, to deter copying by other labs. It is his observation, with no source.
  - His point that harnesses profit from token use. It is an opinion, and the cost point (grep results all enter the context) stands without it.
- **Left out:** the holiday chat, the plan for a fine-tuning exercise and interview sessions, tool recommendations for slides, and the notebook's rate-limit errors.
- **Gap:** the session gave no detail on what AgentCore's virtual environment contains.

---

[Harness engineering](./README.md) · [Home](../../../README.md)
