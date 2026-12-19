# LangGraph: building an agent step by step

**Source:** Office hours (2026-10-26) and cohort session 2 on building agents with LangGraph (2026-10-01)

**You are here:** stage 5 of 6 in the [LangGraph flow](./README.md#the-flow). Before this: [business workflows](./business-workflows.md). Next: [subgraphs and project layout](./subgraphs-and-project-layout.md).

**Read first:** [Graph, state and routing](./notes.md), [Tool calling](../langchain/tool-calling.md). See the [learning path](../../learning-tree.md#the-learning-path).

*Question this note answers: how do I add a model, memory, tools and knowledge to a graph so it becomes an agent?*

```mermaid
flowchart LR
    A["1. The four parts"] --> B["2. LLM"]
    B --> C["3. Memory"]
    C --> D["4. Tools and the agent loop"]
    D --> E["5. Knowledge (RAG)"]
    E --> F["6. Trace it and choose a framework"]
```

## 1. The four parts of an agent

The session built the agent in the order the problems appear, and each part fixes a problem of the one before.

| Part | Problem it fixes | Added in |
| --- | --- | --- |
| **LLM** | A scripted graph cannot understand language | Section 2 |
| **Memory** | The model forgets everything between calls ("amnesia") | Section 3 |
| **Tools** | It cannot reach live or outside data (weather, flights, news) | Section 4 |
| **Knowledge base** | It does not know your company's documents | Section 5 |

With these four it qualifies as an agent (the instructor's definition). Data comes in two kinds: **near-static** (HR policies, changed once a year) and **dynamic** (Slack, email, tickets, flight prices). Near-static goes to a knowledge base. Dynamic goes through tools.

## 2. Add the LLM

An LLM is just a call **inside a node**. The state holds the conversation, and the node sends it to the model.

Four message types flow through an agent:

| Message | Who it is from |
| --- | --- |
| **Human** | The user |
| **AI** | The model's reply |
| **System** | Your instructions, such as "you are a helpful assistant" |
| **Tool** | A tool's result going back to the model |

**Which model class.** `ChatOpenAI` from LangChain already knows its provider, so you pass only the model name and key. A generic loader needs the provider named too. Swapping OpenAI for Anthropic or OpenRouter changes only how you build the client, and the rest of the graph stays the same. That is the "no vendor lock" point from the session.

The first version has one node, `generate_response`, and a state with `messages: list[HumanMessage]`. It works, but each turn **replaces** the list, so the model only ever sees the last message. Ask "what is my favourite colour?" and it cannot answer.

**Why.** LLMs are **stateless**. A chat app feels like it remembers because every turn it re-sends the whole conversation, or a summary of it.

## 3. Add memory

Memory is the same idea, done by hand first. The session did it manually so the mechanism was clear, then replaced it with the built-in tool.

1. Keep the history as a list in the state.
2. Each turn, **append the user's message**, call the model with the **whole list**, and **append the AI's reply** wrapped as an AI message.
3. Save the list to a file or a database at the end if you want it to outlive the run.

| Version | How the list is kept |
| --- | --- |
| Manual | You append in your own code, or keep a chat-history list outside the graph |
| Built in | Declare the field as `Annotated[Sequence[BaseMessage], add_messages]`, and LangGraph appends for you (a reducer, see [state](./notes.md#2-state-overwrite-or-append)) |

**Type hints do not check anything.** The state used `list[Union[HumanMessage, AIMessage]]`. The instructor showed that Python still lets a float into a `list[Union[str, int]]`, so the hint documents intent only. To enforce it you need validation code or Pydantic.

For long conversations the history grows without limit. Ways to cut it are in [managing the context window](../../agents/agent-memory.md#managing-the-context-window).

## 4. Add tools and the agent loop

### Three kinds of tool

| Kind | Example in the session |
| --- | --- |
| **Local function** | `add`, `subtract`, `multiply`, marked with `@tool` |
| **API call** | A web-search tool (the transcript says "Tableau key", most likely a mis-hearing of Tavily) |
| **MCP tool** | Flight search from an MCP server |

For MCP, you copy the server's configuration (from a server directory), load it with the MCP adapter, and call `client.get_tools()`. You get a **list** of tools. This one had two: flight search and a feedback tool. The tool types all end up in the same list. See [MCP](../../tools-and-mcp/model-context-protocol/) for what MCP is.

**What MCP is, in the session's picture.** A set of different APIs (flights, hotels, buses) with a **natural-language layer** on top: you ask in plain words, the server works out the parameters, calls the APIs and answers in plain words. Build your own MCP server when you want users to reach your service in natural language. For using someone else's page, a browser-automation MCP such as Playwright exists. The instructor had not used it and promised to check.

### Make the model aware of the tools

`llm.bind_tools(tools)` tells the model what it can call.

**The model chooses a tool from its name and docstring only.** It never sees the code inside. A real system may have hundreds of functions, and their bodies would not fit in the context. So a wrong docstring means a wrong tool call. The instructor promised a demo with the `square` and `square_root` docstrings swapped, but ran out of time, so the claim was not shown.

### The loop

Three pieces, and one rule: after tools run, **always go back to the model**.

```mermaid
flowchart TD
    S([START]) --> A["agent node: call the LLM with tools bound"]
    A --> R{"router: does the last message have tool calls?"}
    R -->|yes| T["tool node: run every requested tool"]
    R -->|no| E([END])
    T --> A
```

| Piece | What it does |
| --- | --- |
| **Agent node** | Calls the model with a system message plus `state["messages"]`, returns the reply |
| **Router** (`should_continue`) | Reads the last message. If it holds tool calls, go to the tool node, else END |
| **Tool node** | LangGraph's prebuilt `ToolNode`. It runs every requested tool for you, so you do not write the loop yourself |

The edge from the tool node back to the agent is a **plain** edge, not conditional. The model must see the tool results before it answers. The router's return type is `Literal["tools", END]` for the same reason as in [routing](./notes.md#3-routing-branches-and-loops).

Run it **asynchronously** so several tool calls (a flight search plus a web search) can run together. The demo prompt was "add 40 plus 12, multiply by 6, search the latest AI news and suggest a flight". The model called add, multiply, web search and flight search, then wrote one answer.

### Quick path: the prebuilt agent

`create_agent(model, tools)` builds the same loop in one call. It also accepts a **checkpointer** (saved state), a **state schema**, **middleware** (for trimming and summarizing), and interrupts for human in the loop. The instructor's advice for projects: **build the explicit agent, router and tool node graph** yourself, because once you understand that one shape you understand every other agent architecture. Use the prebuilt agent for speed.

## 5. Add knowledge (agentic RAG)

Agentic RAG is not a new graph. It is a **retriever wrapped as a tool**.

1. Split and embed your documents, and store them in a vector store (the demo used a three-section HR policy PDF).
2. Wrap the vector store's similarity search in a function and mark it as a tool.
3. Bind that tool to the model. Everything else in section 4 is unchanged.

The model then decides on its own: a question about its name is answered directly, and "how many leave days do I get in the first year?" triggers the retriever, which returns the right chunk. See [RAG](../../rag/) for chunking and retrieval.

## 6. Trace it, then choose a framework

### Tracing

Turn on **LangSmith tracing** (a free key, set through environment settings and the project name). After that every call is logged without more code.

**A correct final answer does not mean correct internal calls.** In the demo the add tool returned 26 for 6 plus 7 (the instructor had written it to double), yet the agent answered 13, because the model noticed the result was wrong. From outside you would never know the tool misbehaved. Only the trace shows it. This worked in the demo, but the model correcting a bad tool is luck, not a feature, so never design around it.

For how to use traces, see [observability](../../observability/notes.md) and [LangSmith evals](../../evals/langsmith-evals.md).

### Which framework?

The questions asked after the session:

| Question | The instructor's answer |
| --- | --- |
| **LangChain or LangGraph?** | LangChain for a quick **chain** (a line of steps). LangGraph when you want to control the flow: how to greet, what to ask next, branches, parallel work, sub-graphs |
| **What about CrewAI?** | Not a competitor, a different way of thinking. You define each agent by role, goal and background, like staff with tickets. It also has a graph-like feature called **Flow** |
| **What about AutoGen?** | The picture is agents in a committee, talking to each other in a conversation |
| **Can agents from different frameworks talk?** | Yes, through the **A2A** protocol: one agent is the server and the other the client |
| **Self-host or use a cloud agent service?** | It depends on cost and volume. A job that runs once in two months does not justify building and hosting a container for scaling |

**Protocols versus patterns.** A student called MCP a "design pattern". The instructor's rule: a **design pattern** is an idea; a **framework** is the idea implemented in a language. MCP is more exactly a **protocol**, a published standard with libraries. See [agentic protocols](../../agents/what-is-an-agent.md#2-agentic-protocols).

**Interview line:** "I build the agent as an agent node, a router and a tool node. The router checks the last message for tool calls, the tool node runs them, and the edge always returns to the model. Memory is a reducer on the messages, and RAG is a retriever exposed as a tool."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Why does a bare LLM node forget? | LLMs are stateless. The state field was overwritten each turn, so only the last message was sent |
| How do you add memory? | Keep the message list in the state, append both human and AI messages, and send the whole list each turn. `add_messages` automates it |
| What are the four message types? | Human, AI, system and tool |
| How does the model pick a tool? | From the tool's name and docstring only, never its code |
| What are the three pieces of the tool loop? | The agent node, the router that checks for tool calls and the tool node, with a plain edge back to the agent |
| Why does the tool node return to the agent? | The model needs the results to write the answer |
| How do you add RAG to an agent? | Wrap the retriever as a tool and bind it to the model |
| Why trace an agent that gives the right answer? | The model can hide a wrong tool call or a wrong result. Only the trace shows the internal steps |
| LangChain vs LangGraph? | Chains for a simple fixed line, graphs for branching, loops, parallel work and controlled flow |
| How can agents from different frameworks cooperate? | Through A2A, where one is server and the other client |

## Notes

- **Merged** the 2026-10-26 office hour (the tool loop, built at the end and cut short by an authentication error) with the full 2026-10-01 session. Both build the same agent.
- **Corrected:** a participant and the framing called MCP a "design pattern". It is a protocol (see section 6).
- **Corrected:** "Tableau key" in the transcript is almost certainly Tavily, the search tool's key. I wrote the likely name and flagged it.
- **Not verified:** the instructor said CrewAI is built on LangChain. I believe newer versions of CrewAI no longer depend on it, so check before repeating that. The LangSmith setting names and the "uses OpenTelemetry" remark were also not verified.
- **Added by me:** the stage line, the four-parts table, the loop diagram, the quick-path versus explicit-agent comparison, the framework table's wording and the interview line.
- **Left out:** the Colab and MCP-server failures that happened live, the feedback-form talk, the long Yatra website walkthrough (kept as the one-paragraph MCP picture), and the extra "reference modules" the instructor gave out (Pydantic validators, the reducer logic, tool-call checking). Those were self-study material and not taught.
- **Gap:** the swapped-docstring demo was promised and not shown. The checkpointer and thread ID for real memory across sessions were not covered, only the manual file save.

---

[LangGraph](./README.md) · [Home](../../../README.md)
