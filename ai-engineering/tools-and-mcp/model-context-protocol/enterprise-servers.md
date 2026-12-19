# MCP: an enterprise server with LLM, knowledge, tools and memory

**Source:** Cohort session "MCP in the enterprise" (2026-11-22), including two student walkthroughs

**You are here:** stage 5 of 5 in the [MCP flow](./README.md#the-flow). Before this: [building a server and client](./building-servers.md). Next: [Choosing a framework](../../frameworks/choosing-a-framework.md).

**Read first:** [Building a server and client](./building-servers.md), and the [four agent parts](../../frameworks/langgraph/agents-with-langgraph.md#1-the-four-parts-of-an-agent) (LLM, knowledge, tools, memory, the "LKTM" the instructor uses). See the [learning path](../../learning-tree.md#the-learning-path).

*Question this note answers: what does a server look like when it does real work, and where does the agent loop live, in the server or in the client?*

```mermaid
flowchart LR
    A["1. The build-up plan"] --> B["2. Server side: the HR assistant"]
    B --> C["3. Client side: a LangGraph agent"]
    C --> D["4. Choosing where logic lives"]
    D --> E["5. What was left open"]
```

## 1. The build-up plan

Day one's server had no LLM. The instructor's idea for day two: grow the **same** small server one capability at a time, so the final 287-line server is never a surprise. The four steps follow the four agent parts, in the order **L, K, T, M**.

| Step | Adds | The file name |
| --- | --- | --- |
| Base | Tool `add`, a plain client that picks the tool itself | server and client |
| **L** (LLM) | An LLM that **chooses the tool** from the user's question, with tools `add`, `multiply`, `leave_encashment`, `notice_pay` | L server, L client |
| **K** (knowledge) | A generated HR handbook PDF, chunked and indexed in a vector store, with a handbook search tool | LK server, LK client |
| **T** (tools) | A **web search** tool (Tavily) and a **world time** tool, to show the three tool kinds in one server | LKT server, LKT client |
| **M** (memory) | Remember and recall facts per employee, plus show and clear memory | LKTM server, LKTM client |

The instructor ran it in a **notebook that writes the Python files out**, so nobody fights port clashes like the day before. The generated files run locally the same way as the day-one project. In the breakout rooms students read the code and explained it back, rather than the instructor explaining it first.

## 2. Server side: the HR assistant

The HR use case: employee questions that mix **policy** (what the handbook allows) and **arithmetic** (what that means in money).

**The two tools with logic:**

| Tool | What it computes |
| --- | --- |
| `leave_encashment` | Monthly basic divided by 30 gives the pay per day, times the number of days, rounded to 2 digits |
| `notice_pay` | The shortfall when someone leaves before serving the full notice, for example a 60 day notice and 30 days served leaves 30 days short. The formula was not shown, so I assume shortfall days times pay per day |

**Two kinds of tool in the server:**

1. **Tools the LLM can call directly**: add, multiply, leave encashment, notice pay, handbook search, world time.
2. **An entry tool, `ask_hr_assistant`**, which the **client** calls. It runs an **agent loop on the server** (`run_agent`) that decides which of the tools in group 1 to call.

```mermaid
flowchart TD
    Q["Client: ask_hr_assistant(question)"] --> R["Recall memories for this employee"]
    R --> L["run_agent loop (max 6 turns)"]
    L -->|LLM picks a tool| T["handbook search, leave encashment, notice pay, web search, world time"]
    T -->|result back to LLM| L
    L -->|final answer| W["Save new facts to memory"]
    W --> A["Answer to the client"]
```

**Details worth knowing:**

- **The loop is capped at 6 turns** (`range(6)`). The LLM chooses tools on its own, and the cap stops it looping forever. In practice questions took 2 or 3 calls.
- **Retrieval is optional, memory is mandatory.** Handbook search is a tool the LLM calls only when it needs policy. Recalling memories before the loop and saving facts after it happen on **every** question.
- **Tool results feed the next tool call.** The students' example: a user asks to encash 15 leaves. The LLM first searches the handbook and learns the **cap is 10**. It then calls `leave_encashment` with 10, not 15, and the money answer is correct. This is the reason for letting the LLM order the tools rather than hard-coding the order.
- **Two vector collections** in ChromaDB: the **handbook** (PDF text split into chunks and embedded) and the **memories**. Both are searched by cosine similarity, using an HNSW index (a graph-based nearest-neighbour index).
- **Memories are indexed by employee, not by fact**, so recall pulls everything known about that person. The memory layer also exposes **show memory** and **clear memory** (forget) tools, which makes the memory visible and testable.
- Sample questions that worked: "can I work from another country?", "does the health insurance cover my spouse and children, and for how much?" (the answer matched the generated PDF), and the shortfall question with 30 days served on a 60 day notice.

**Interview line:** "In my MCP server the entry tool runs a capped agent loop. It recalls the employee's memories, lets the model pick among a handbook search tool and calculator tools, and writes new facts back. The business logic stays on the server."

## 3. Client side: a LangGraph agent

The second notebook moved the loop to the **client**.

**The problem it solved:** with the loop inside the server, the code grew bulky, and every workflow rule (such as "always search the handbook first") meant editing the server. On the client, a [LangGraph](../../frameworks/langgraph/) graph gives you control of the flow.

| Idea | How it was done |
| --- | --- |
| **The server keeps the business logic** | Each tool's real code stays on the MCP server |
| **The client holds thin copies** | For each server tool, a LangChain `@tool` with the **same name** whose body is just `await session.call_tool("get_weather", {...})`. The tool names found on the server are checked against these |
| **The graph** | A state that holds the messages, a system prompt, an **assistant node** (the LLM with the tools bound), a **tool node**, and a **conditional edge** from the assistant to the tool node or the end. That is the same [agent, router and tool node loop](../../frameworks/langgraph/agents-with-langgraph.md#4-add-tools-and-the-agent-loop) |
| **Threads** | A checkpointer with a `thread_id` keeps separate conversations on one agent object |
| **The tool** | A weather tool that calls the OpenWeatherMap API. "Compare Bangalore and Mumbai" made **two** tool calls, then the answer |

```mermaid
flowchart LR
    S([START]) --> A["assistant (LLM)"]
    A -->|tool call| T["tools (call the MCP server)"]
    T --> A
    A -->|no tool call| E([END])
```

What you gain: the loop and message handling disappear into the graph, and a rule like "retrieval must always run" becomes a **node you add**, not a prompt you hope the model follows. It matters more with tens, hundreds or thousands of tools, or several MCP servers.

## 4. Choosing where logic lives

| Question | Loop on the server | Loop on the client with LangGraph |
| --- | --- | --- |
| Who decides the order of tools? | The LLM, inside the server | The graph, so you can force steps |
| Where is the code that is hard to change? | Server, one big file | Client graph, small and visible |
| Good when | The server is a **product** others call with one question | You control the client and need a rule enforced |
| Watch out | Every workflow change is a server change | Thin tool copies must stay in step with server names |

This table is my summary of the two notebooks, not the instructor's wording. Memory placement has a design question too, below.

## 5. What the session left open

- **Authentication.** A student asked whether it happens inside MCP or outside, and through tools or another process. The first day deferred it to day two, and day two only **showed a failing and then a passing authenticated call** and promised a later session. I can say only that the authorisation is between the client and that server, as the instructor said.
- **Where memory should live.** A student asked whether an MCP server (a mail service, say) should store the user's memory, or whether the **host** owns memory. The instructor's answer: technically a server can store it (he gave the case of a chat app keeping memory on its servers so it follows you across devices); whether it **should** is a business decision. My view, flagged as mine: a server keyed by employee that stores personal facts needs a clear owner and a way to clear it, which is why the demo has a clear-memory tool.
- **Promised, not shown here:** remote transport over streamable HTTP, LangChain and LangGraph integration beyond this example, and observability, evaluation and guardrails (the next course topics).
- The instructor's claim that "anything in business maps to a local function, a retrieval, an LLM or memory" is a good first lens, not a complete list.

## Quick Q&A

| Question | Answer |
| --- | --- |
| What did the build-up add, in order? | An LLM, then knowledge (RAG), then more tools (web search, world time), then memory |
| Why a cap of 6 on the agent loop? | The LLM picks tools freely, so the cap stops infinite looping |
| Memory and retrieval, which is mandatory? | Memory recall and save happen every time. Retrieval is a tool the LLM calls when needed |
| Why search the handbook before computing? | The policy can change the number, such as a cap of 10 leaves when 15 were asked |
| What does the client's tool do in the LangGraph version? | Forwards the call to the server tool with the same name |
| Why move the loop to the client? | To control the workflow in a graph and avoid a bulky server |
| Is the client or the server responsible for the business logic? | The server |
| Is it ok for a server to store user memory? | Technically yes. Whether to is a business and privacy decision |

## Notes

- **Corrected:** the student summary said retrieval is "always invoked in production systems". It is common, but here it was deliberately a tool the LLM may skip, and I wrote it that way.
- **Added by me:** the build-up table, the loop diagram, section 4's comparison table, the assumed notice-pay formula (flagged), the memory-ownership view, the interview line and the Q&A.
- **Not verified:** the exact server and client code (generated by the instructor's notebook, not in the repo), the 287 line count, and how the student-described HNSW and cosine settings were configured.
- **Left out:** the Colab runtime steps, the link and file-sharing confusion at the start, breakout room logistics, the Thursday project presentation plan, and the course architecture diagram sharing.

**Next: [Choosing a framework](../../frameworks/choosing-a-framework.md)** MCP is done. You have built enough to compare frameworks.

---

[Model Context Protocol](./README.md) · [Home](../../../README.md)
