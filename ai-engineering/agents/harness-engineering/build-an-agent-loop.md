# Build an agent loop

**Source:** Cohort session "Agent loop and multi-agent with Gemini" (2026-12-07)

**You are here:** stage 6 of 6 in the [agents flow](../README.md#the-flow), part 3 of 3 in the [harness flow](./README.md#the-flow). Before this: [Claude Code as a harness](./claude-code.md).

**Read first:** [Harness engineering](./notes.md), [how one agent runs](../applied-ai-03-building-agents.md#part-1-how-one-agent-runs-stage-2). See the [learning path](../../learning-tree.md#the-learning-path).

*Question this note answers: what is the smallest working agent loop, which tools does a general coding agent need, and how do I add more than one agent?*

```mermaid
flowchart LR
    A["1. Why build your own"] --> B["2. One tool, hard-coded"]
    B --> C["3. The loop"]
    C --> D["4. General tools"]
    D --> E["5. Several agents"]
    E --> F["6. Traces and model changes"]
```

The aim was **not** to rebuild Claude Code. It was to understand the building blocks well enough to customise a harness, strip one down, or build a small one for a flow of your own.

## 1. Why build your own

| Situation | Choice |
| --- | --- |
| A general task for a person, in a normal codebase | Use a finished harness (Claude Code, Codex, OpenCode) |
| One flow that runs again and again, for example every pull request scanned for vulnerabilities, 200 customer order queries a day, invoice tracking | **Build or customise your own**: part of the flow is deterministic, part needs the model, and you want control over tokens, tools and permissions |
| An old harness with many tools you do not need | Start small (Pi) and add what you need, rather than start with a thousand things and remove 900 |

Using AI to develop your repository is different from **building an AI agent that runs a flow many times a day**. This note is about the second.

## 2. One tool, hard-coded

**The case:** an e-commerce support agent. A dictionary holds one order (status, ETA, carrier). The questions are "where is the order?" and "should I email the customer?".

**The setup, in order:**

1. Write a plain function, `get_order(order_id)`, that looks up the order. It could be a table or a database.
2. Describe it to the model: a **name**, a **description** ("look up the shipping status and ETA for a customer order ID") and typed arguments.
3. Send the user's question **to the model**, not to a keyword rule. If a rule is deterministic and simple, run it first. Otherwise the model decides.
4. If the model asks for the tool, **your Python runs it**, not the model. Send the result back.
5. The model writes the answer.

The quiz answer: **local Python executes the function** and sends the output back. The model never runs your code. That is also what makes the system reliable, since the deterministic part is taken away from the model.

**The weak spot:** this version handles exactly one tool call and the sequence is hard-coded (result 1 goes to step 2). It cannot chain tools.

**Descriptions matter more as tools multiply.** With one tool, any model can work it out. With many tools, a vague name, a generic description or two tools that overlap makes the model pick the wrong one. If a person could not tell them apart, neither can the model. The problem is context, not intelligence.

## 3. The loop

The natural next step: give the model the tools, and let it decide how many to use and in which order. That is the **agent loop**.

```mermaid
flowchart TD
    G["Goal and tools"] --> C["Call the model"]
    C --> Q{"Did it ask for a tool?"}
    Q -->|no| A["Final answer"]
    Q -->|yes| R["Run the tool in Python"]
    R --> F["Feed the result back"]
    F --> S{"Steps left?"}
    S -->|yes| C
    S -->|no| X["Stop: max steps reached"]
```

A vendor-neutral sketch (mine). The session used Gemini, which chains turns with a **previous interaction ID**, and `tools` was passed again on every call.

```python
def run_agent(goal, tools, max_steps=8):
    next_input, prev_id = goal, None
    for step in range(max_steps):                     # hard limit
        reply = call_model(next_input, tools=tools, previous_id=prev_id)
        prev_id = reply.id
        calls = [p for p in reply.parts if p.type == "function_call"]
        if not calls:                                 # no tool requested: done
            return reply.text
        results = []
        for c in calls:
            try:
                out = TOOL_FUNCS[c.name](**c.args)    # your code runs it
            except Exception as e:
                out = f"ERROR: {e}"                   # give the error to the model
            results.append(function_result(c, out))
        next_input = results                          # becomes the next turn
    return "Stopped: max steps reached"
```

**The four rules the session stressed:**

| Rule | Why |
| --- | --- |
| **Cap the steps** | The model can loop and burn tokens with no guardrail. On reaching the cap, you may add a last call asking it to summarise what it did, so the stop is useful |
| **Catch tool errors and return them to the model** | It can retry or change approach. Python in the middle captures every error so the next turn knows what happened |
| **Pass the tools on every turn** | Tool definitions are scoped to one interaction, even when you chain turns with the previous ID. The model uses only the tools you list |
| **Keep the goal and history in the next input** | So it knows what it has done and what is left |

**Do not trust a "done".** Even the best models sometimes say "I ran the tests, everything looks good" when they did not. Check with a **hook** or an assertion: did a test actually run, and does its output match the claim? High accuracy is not 100 percent. Run the same flow hundreds of times and some runs will fail.

**Limits on checking the tool choice.** A student's design: a runtime check that compares the tool called, its arguments and the schema against what you expect, and scores tool selection accuracy. The instructor agreed and added: capture wrong calls with hooks, or have a **reflection sub-agent** review a tool call before the run continues. He reported moving tool-call accuracy from about 85 to 90 percent to close to 100 with this (his own cases). The price is latency and tokens, so use it where accuracy matters.

**Memory.** The session deliberately left memory out of the loop and promised it next time. It noted three kinds: session-only, learned from past failures, and personal preferences. Models tend to **over-index** on stored memories, so handle what gets stored outside the model's own judgement. See [memory](../applied-ai-04-memory-and-multi-agent.md#part-1-memory-stage-4).

## 4. General tools

The previous flow had one specific tool. A general **coding agent** needs tools that fit any task. The demo gave three and let the loop use them in turn.

| Tool | Does | Notes |
| --- | --- | --- |
| `read_file` | Returns the file | |
| `edit_file` | Writes the change | Decide whether overwriting is acceptable |
| `run_python` | Runs code to verify | Use a **timeout** (5 seconds in the demo) and capture the error. Managing a real Python runtime safely is hard. A small sandbox written in Rust for agents was mentioned (Pydantic's Monty), untested by me |

**Fix and verify, as the loop:** "find the discount bug in `checkout.py` and verify it on one value". The model read the file, edited it, ran Python to check, and gave the final answer. It can repeat read, edit and run if the check fails, which is what the step cap and retries protect.

### The standard set for a bigger repository

When the model does not know which file holds the bug, it needs more than read and edit.

| Tool | Job |
| --- | --- |
| **glob** | List files by name pattern, so the model sees the structure without reading everything |
| **grep** | Search file contents, like Ctrl-F. Fast and not clever, so the **intelligence comes from the model** choosing what to search for |
| **read** | Read a file, often a **piece at a time** so one large file does not fill the window |
| **edit** | Change part of a file |
| **write** | Create a file |

The run on a three-file demo shop: glob listed the files, grep found the file that mentions "discount", read opened it, edit fixed it, write added a test, Python ran it. In a real repository there are thousands of files, so the same loop runs many more times.

**Where it breaks.** Grep finds only the words you guess. If the code names things differently (pre-LLM code, custom vocabulary), the harness can retry the same searches again and again. A better search tool, or a hint in the instructions, fixes it.

**Model and tool fit.** A model is post-trained with its own harness in mind. A Claude model is trained with Claude Code's tools, so it does well with the **common-denominator tools** (read, edit, grep, bash) in your own harness. Add many custom tools, and **there is no guarantee** the model uses them well. A 99 percent result with the basic set could fall to 90, 70 or 50 percent with unfamiliar ones, so test each addition.

**Pi** is a minimal harness that ships a handful of tools and lets you add the rest, "adapt the harness to your workflow, not the other way round". The instructor asked everyone to read through Pi first, then bigger ones. The next class covers `AGENTS.md`, compaction and skills, which are built on these primitives.

## 5. Several agents

The case: "order failed at checkout, investigate and draft a short customer email." Data: order, customer, tier, amount, logs. The customer was charged 120 instead of 80.

### Sequential

```mermaid
flowchart LR
    U["Request"] --> CO["Coordinator"]
    CO -->|investigate| RS["Researcher (has tools)"]
    RS -->|bullet facts| CO
    CO -->|facts| WR["Writer (no tools)"]
    WR -->|draft email| CO
    CO --> OUT["Final reply"]
```

- The **coordinator** (orchestrator) is what you talk to, like talking to Claude Code. It owns the final answer.
- The **researcher** gathers facts with tools and returns bullet points.
- The **writer** has **no tools**. It only turns the facts into a calm, professional email. Limiting tools gives clear boundaries and a focused job.
- Set it up in this order: define the **workers' tools**, then the workers, then the coordinator.

**Why two agents rather than one prompt?** A quiz the class split on. The agreed reason was **focus**: each agent has a clean, dedicated prompt and only the context it needs. It is a design choice, not a technical necessity. Claude Code's stance moved from "use sub-agents" to "use them only when you need them", and a main agent can research and write by itself.

### Parallel

Checking the order and reading the error logs do not depend on each other, so they can run at the same time. The email needs both.

```mermaid
flowchart LR
    CO["Coordinator"] -->|fan out| O["Order agent"]
    CO --> L["Log agent"]
    O --> M["Merge"]
    L --> M
    M --> W["Writer (waits for both)"]
    W --> E["Email"]
```

- **Fan out** independent workers (a thread pool in the demo), **merge** their results, then run the dependent step.
- You must define what can run in parallel. Only steps that do not need each other qualify. The writer waits because it needs both results.
- Wrap each worker's result in a **safe result with a fallback**. If one worker fails, the coordinator degrades gracefully instead of failing the whole task. A form of checkpoint.

### When it is overkill

If the workflow is simple, say one or two lookups, **one agent in a loop is enough**. More agents cost more tokens and time and add nothing. Use several agents when you need isolated context (to avoid **context pollution**), parallel work, or distinct roles and tools.

## 6. Traces and model changes

A trace of the one-tool run showed the model, the interaction, the thinking tokens, the `get_order` call, the output, and totals for turns, agents, tool calls and tokens. Setting it up takes care, and you may miss subtle things, but once it is in place it answers the questions that come up in production.

**What to look for in a trace of the loop:** turn by turn, which tools were called, how many, errors, tokens and time. A slow tool or a stuck read shows as latency in one step.

**Three things to evaluate:**

1. How the **model** performs on a kind of task.
2. How the **agent** behaves inside the harness (the trace).
3. Whether the **final task** came out right. The agent may do something odd and still give a good result. Then you may not need to worry.

**Close the loop.** Compare **what you intended** with **what actually happened**, then adjust. For example, if the agent keeps "checking this and that" after the work is done and adds a dollar per session, tell it the task is complete once a named check passes, and stop.

**Model changes need evidence.** Every model version has its own post-training, so you cannot just swap one for another. Keep about **100 cases of ideal behaviour**, then run a different model (say a cheaper one) against them. If it behaves the same, move to the cheaper one. See [evals](../../evals/evals.md).

**Overbuilding.** Coding agents tend to write too many unit tests, which can miss what matters. The behaviour comes from post-training, so read the intermediate steps and not only the answer.

**Interview line:** "An agent loop calls the model with the goal and the tools, runs any tool the model asks for in my own code, feeds the result back, and stops when no tool is requested or a step cap is hit. I catch errors, return them to the model, and check the claims with hooks."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Who runs the function the model asks for? | Your local code (the harness), never the model |
| What makes an agent loop stop? | The model asks for no tool, or the step cap is reached |
| Why cap the steps? | The model can loop and burn tokens |
| What if a tool raises an error? | Catch it and return the message to the model so it can retry or change course |
| Why pass the tools on every turn? | Tool definitions are scoped to one interaction |
| What do glob and grep add? | The model finds the right file without reading everything |
| Why is a bare custom tool risky? | The model may not have been trained to use it well, so test each one |
| Why split researcher and writer? | Each gets a focused prompt and only the context it needs |
| What runs in parallel? | Steps that do not depend on each other, then merge |
| When is multi-agent overkill? | When the workflow is simple, so one agent is enough |
| How do I safely switch to a cheaper model? | Run about 100 ideal cases and compare behaviour |

## Notes

- **Corrected:** none against the instructor. A repeated quiz question (why tools are passed on every turn) was answered in the room as "tool definitions are interaction-scoped", which I kept.
- **Added by me:** the stage line, all diagrams, the vendor-neutral code sketch (the session's code used Gemini and was not in the transcript), the tables of rules and tools, the "when it is overkill" summary, the interview line and the Q&A.
- **Not verified:**
  - The cited accuracy gain from about 85 to 90 percent to close to 100 percent with reflection (his own experience).
  - The claim that Pi ships only a few tools, and that the standard set is exactly glob, grep, read, edit and write. He said Pi has "just these four" in one place and listed five tools elsewhere, so I did not fix a number.
  - That Monty is a Rust-written Python sandbox for agents, as he described it.
  - That Claude's team changed its advice on sub-agents. This is his account, repeated in the previous note.
- **Left out:** the rate-limited Gemini run, the break for his eyes, the discussion of a design-systems site for chart look, and a student's note on turning a markdown file into a presentation.
- **Gap:** compaction, memory, skills, `AGENTS.md`, and reading traces in depth were promised for the next class and are not in these transcripts.

---

[Harness engineering](./README.md) · [Home](../../../README.md)
