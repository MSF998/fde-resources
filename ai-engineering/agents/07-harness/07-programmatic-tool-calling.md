# Programmatic tool calling: let the model write a program instead of one call at a time

**Source:** [lisptc: a Lisp built for AI agents](https://blog-worker.hachem-betrouni.workers.dev/blog/lisptc/), Hachem Betrouni, 2026-08-16 (updated 2026-10-26). Found via The Daily Diff (tdd.cat), 2026-12-13.

**Read first:** [Build an agent loop: the loop](./06-build-an-agent-loop.md#3-the-loop), [MCP: tools, resources, prompts](../../tools-and-mcp/model-context-protocol/notes.md#3-tools-resources-prompts)

Normal tool calling is call and wait: the model emits one structured call, the runtime runs it, and the result goes back into the context before the next call. Every step is a round trip, and every intermediate value passes through the context. **Programmatic tool calling (PTC)** has the model write a short program instead, in which tools are functions it can compose, loop over and branch on. The runtime runs the whole program and returns only what it chooses to surface. The author's take, called lisptc, solves PTC's main risk (running agent-written code) by giving the agent a small Lisp that never had dangerous abilities in the first place.

## Call and wait vs programmatic

```mermaid
flowchart TB
    subgraph JSON["Call and wait"]
        M1[Model] -- call 1 --> R1[Runtime]
        R1 -- full result into context --> M1
        M1 -- call 2 --> R1
        R1 -- full result into context --> M1
    end
    subgraph PTC["Programmatic"]
        M2[Model] -- one program --> I[Interpreter]
        I -- calls tools, loops, filters --> T[Tools]
        T --> I
        I -- only the final value --> M2
    end
```

**What PTC gives you, per the article:**

- No JSON schema boilerplate and no large system prompt up front.
- Real control flow: loops, conditions, variables.
- Intermediate data stays out of the context window.
- Existing libraries can be reused.

**The catch:** agent-written code can be malicious, prompt-injected or greedy with resources. Most PTC setups run a general language (TypeScript, say) in a sandbox: V8 isolates, containers or microVMs, from services such as Cloudflare, e2b or exe.dev.

## lisptc: a language with nothing to strip out

Instead of sandboxing a big language (a deny-list: remove what is dangerous), the author built a Lisp dialect where nothing exists unless it was put there (an allow-list): "Nothing exists in the runtime unless I put it there, so there is nothing to strip out." The interpreter itself is the isolation boundary.

| Part | Detail |
| --- | --- |
| Language | A Lisp dialect, files end in `.ptc`. Closures, macros, exact bigint arithmetic |
| Origin | Adapted from a TypeScript version of the "Make a Lisp" (mal) project. The mal C reference is about 500 lines |
| Tooling | Interpreter, language server (LSP), formatter (built on Topiary) and a REPL, packaged as a Nix flake |
| Tools | Ordinary global functions named `<server>/<tool>`, loaded from MCP servers. Loading a server also updates the LSP, so completion and docs appear at once |
| Constrained output | A GBNF grammar (llama.cpp, and providers such as Fireworks AI) can force the model to emit valid lisptc. A full grammar is about 10 lines |
| Context | Variables are read with grep-like, paginated commands. A read-only variable holds the conversation history |
| Memory | Stored as Lisp data and macros, so facts and procedures are both code the interpreter can keep and run |

A small example from the article:

```lisp
(defun classify (n)
  (cond ((< n 0) 'negative) ((= n 0) 'zero) (t 'positive)))
(mapcar classify '(-3 0 7))   ; => (negative zero positive)
```

And an MCP tool called as a plain function (the article uses a real site, replaced here with example.com):

```lisp
(playwright/browser_navigate :url "https://example.com")
```

## lisptc vs TypeScript in a sandbox

| Point | lisptc | TypeScript in a sandbox |
| --- | --- | --- |
| Security model | Allow-list: only what you add | Deny-list: strip what is dangerous |
| Isolation cost | The interpreter itself | Isolates, containers or microVMs |
| Grammar for constrained decoding | About 10 lines | Much larger |
| Model fluency | Lower. Models know JS and Python better | High |
| Libraries | Few. The author argues MCP covers most agent needs | Huge (npm) |

## Limits the article admits

- **No benchmarks.** The article reports no measured tokens, latency, accuracy or cost. Benchmarking against harness-style agents is the author's stated next step.
- **Fluency.** The author feared bracket errors. Proprietary models did well with the interpreter described in the system prompt, and open models did well under the grammar. Claude made at least one early mistake.
- **Grammar support** is only available from some providers, so open models may need self-hosting.
- **Work in progress.** The roadmap includes generative UI, declarative agents, a distributed file system and Git-versioned agent changes.
- The author's claim that "The LLM is *not* the agent. It's one module in a larger system" is argued, not measured. The author prefers the term "cognitive architecture" to "harness".

## What this means for an FDE

1. **Know the pattern by name.** When an agent makes many small calls and drags large results through the context, PTC (the model writes one script, the runtime returns only the answer) is the standard fix to propose.
2. **The real design question is the sandbox.** Running model-written code on a client's systems needs a clear answer: a hosted sandbox for a general language, or a tiny language with an allow-list like lisptc. Security teams will ask.
3. **Expose tools as functions, not prompts.** Wrapping MCP tools as plain functions in a runtime keeps tool definitions out of every prompt. (My link: the harness tax study in this batch found unused tool definitions were 31% of one harness's cost.)
4. **Ask for numbers before adopting.** This article is a design, not an evaluation. Run your own eval on cost, latency and success before moving a client's agent to PTC.

**Interview line:** "With programmatic tool calling the model writes a small program that calls tools, loops and filters, and only the final result enters its context. That saves round trips and tokens, but you must run model-written code safely, either in a hosted sandbox or in a tiny language that only has the functions you allow."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is programmatic tool calling? | The model writes a program that calls tools as functions. The runtime runs it and returns only the result |
| Why use it? | Fewer round trips, real control flow, intermediate data kept out of the context |
| What is the main risk? | Running agent-written code that may be malicious, injected or resource-hungry |
| How does lisptc handle the risk? | A small Lisp with an allow-list. The interpreter is the isolation boundary |
| How are tools exposed in lisptc? | As global functions named server/tool, loaded from MCP servers |
| Is there evidence it is better? | Not yet. The article has no benchmarks |

## Sources and changes

- **From the article:** everything above unless marked. Read on 2026-12-19.
- **Added by me:** the diagram, the comparison table layout (points from the article's qualitative comparison), the "What this means for an FDE" section with the harness tax link, the interview line and the Q&A. Anthropic's own PTC feature is named in the article as the inspiration, but the article gives no detail on it, so neither does this note.

---

[Harness engineering](./README.md) · [Home](../../../README.md)
