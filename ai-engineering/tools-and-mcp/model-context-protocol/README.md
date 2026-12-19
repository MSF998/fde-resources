# Model Context Protocol

MCP standardizes how an agent discovers and calls tools and data. The notes are one flow, so read them in this order.

**Start here: [Why, architecture and primitives](./notes.md)**. Every page ends with a **Next** link.

**Read first:** [Agents](../../agents/), [LangChain](../../frameworks/langchain/). See the [learning path](../../learning-tree.md#the-learning-path).

## The flow

```mermaid
flowchart LR
    S1["1. Why MCP, not raw APIs"] --> S2["2. Host, client, server"]
    S2 --> S3["3. Tools, resources, prompts"]
    S3 --> S4["4. Build a server and client"]
    S4 --> S5["5. Enterprise server"]
```

| Stage | Question it answers | Open | Done when you can |
| --- | --- | --- | --- |
| 1. Why MCP | Why not just call the API? | [Why MCP](./notes.md#1-why-mcp-not-raw-apis) | Explain M x N versus M + N and why tools are utilities |
| 2. Architecture | Who talks to whom, and how? | [Host, client, server](./notes.md#2-host-client-server) | Draw host, client and server, name the two transports and the lifecycle |
| 3. Primitives | What can a server expose? | [Tools, resources, prompts](./notes.md#3-tools-resources-prompts) | Choose tool, resource or prompt for a case |
| 4. Build | How do I make and test one? | [Building a server and client](./building-servers.md) | Run a server, inspect it, and call it from a client |
| 5. Enterprise | What does a real server do? | [Enterprise servers](./enterprise-servers.md) | Explain the LLM, knowledge, tools and memory build-up and where the loop lives |

## Jump to

**Stages 1 to 3: [Why, architecture and primitives](./notes.md)**
- [Why MCP, not raw APIs](./notes.md#1-why-mcp-not-raw-apis), [host, client, server](./notes.md#2-host-client-server), [tools, resources, prompts](./notes.md#3-tools-resources-prompts)

**Stage 4: [Building a server and client](./building-servers.md)**
- [Set up](./building-servers.md#1-set-up-the-project), [a server](./building-servers.md#2-a-server-with-tools-a-resource-and-a-prompt), [a weather tool](./building-servers.md#3-a-weather-tool-over-a-real-api)
- [The Inspector](./building-servers.md#4-inspect-it-with-the-mcp-inspector), [a client](./building-servers.md#5-write-a-client), [common problems](./building-servers.md#6-common-problems)
- The repo's own [example server and client](./example/)

**Stage 5: [Enterprise servers](./enterprise-servers.md)**
- [The build-up plan](./enterprise-servers.md#1-the-build-up-plan), [the HR assistant server](./enterprise-servers.md#2-server-side-the-hr-assistant), [a LangGraph client](./enterprise-servers.md#3-client-side-a-langgraph-agent)
- [Where logic lives](./enterprise-servers.md#4-choosing-where-logic-lives), [what was left open](./enterprise-servers.md#5-what-the-session-left-open)

**Quick Q&A:** [stages 1 to 3](./notes.md#quick-qa), [stage 4](./building-servers.md#quick-qa), [stage 5](./enterprise-servers.md#quick-qa)

## Check yourself

Answer from memory, then open the notes.

1. Why does MCP turn M x N integrations into M + N, and why is a tool a utility and not one API call?
2. What are the host, the client and the server, and how many servers does one client connect to?
3. Which transport do you use on one machine, and which for a remote server? What format are the messages?
4. Walk through the lifecycle of a connection. Who normally ends it?
5. What are the three components of a server, and how do a tool and a resource differ?
6. What does a tool definition contain, and why does the description matter?
7. Why does a STDIO server not use a port, and why must it not print to standard output?
8. In the HR server, why is memory mandatory but retrieval optional, and what stops the agent loop?
9. When would you keep the agent loop in the server, and when in a LangGraph client?

## Related

- [Agents](../../agents/) for what an agent and its protocols are
- [LangGraph](../../frameworks/langgraph/) for the client-side graph in stage 5
- [LangChain](../../frameworks/langchain/) for tool calling

---

[Up one level](../README.md) · [Home](../../../README.md)
