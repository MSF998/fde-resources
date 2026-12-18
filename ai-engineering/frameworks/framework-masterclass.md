# Framework masterclass: one pipeline built in LangGraph, CrewAI and AutoGen

**Source:** Framework masterclass, 2026-11-15 (about three hours, instructor Vinay Kumar). It extends [choosing a framework](./choosing-a-framework.md), which holds the short decision rules, with the build details.

*Question this note answers: what does the same task look like in each framework, and what do I gain or lose with each?*

**You are here:** a stand-alone deep dive. Before it: [subgraphs and project layout](./langgraph/subgraphs-and-project-layout.md). After it: [choosing a framework](./choosing-a-framework.md) for the interview version.
**Read first:** [LangGraph notes](./langgraph/README.md) and [agentic patterns](../agents/when-to-use-an-agent.md).

```mermaid
flowchart TD
    P[Same task: research, write, review, publish] --> L[LangGraph]
    P --> C[CrewAI]
    P --> A[AutoGen]
    L --> L1[Subgraphs in a fixed pipeline]
    L --> L2[Supervisor with dynamic routing]
    C --> C1[Process sequential]
    C --> C2[Process hierarchical, a manager agent]
    A --> A1[Group chat with a chat manager]
```

## 1. Design pattern vs framework

| | Design pattern | Framework |
| --- | --- | --- |
| What it is | A way of structuring a system. Diagrams and ideas | Code someone wrote that implements it, in some language |
| Example | "An agent has a planner, tools and memory" | LangGraph, CrewAI, AutoGen |

A framework is like an operating system for agents. It gives you state handling, multi-step reasoning, tool execution, error handling, memory, orchestration and logging, so you only write the business problem. Without one, state gets messy between agents, tool use becomes inconsistent, and you rebuild what the community keeps improving.

## 2. The shared task

A content pipeline: a researcher gathers facts, a writer drafts, a reviewer critiques and scores, a publisher publishes. The problem is kept simple on purpose, so the difference you see is the framework. The demo used a small, cheap model. The instructor's point: a small model can give good output when you break the job into steps, instead of one big prompt.

## 3. LangGraph: two ways

### 3.1 Subgraphs in a pipeline

Each role is its own small graph with its own state. A parent graph treats each compiled subgraph as one node: research, then write, then review.

| Subgraph | Nodes | Output |
| --- | --- | --- |
| Research | generate notes, extract five key facts | notes and a fact list |
| Writing | create outline, write draft | draft |
| Review | critique and score, finalize | final article |

**Why a string must become a list:** the fact extractor returns text that looks like a Python list. Turn it into a real list (the demo used `ast.literal_eval`) before the next agent uses it, or the writer gets one string. The stronger fix is a Pydantic schema bound to the model ([structured output](../frameworks/langchain/pydantic-and-structured-output.md)).

**Graph details:** `START` is required, `END` may be left out. `add_edge(START, "research")` and `set_entry_point("research")` do the same job.

Runtime in the demo: about 78 seconds, consistent run to run, because every step is forced.

### 3.2 Supervisor with dynamic routing

The same three workers, but a supervisor LLM decides who runs next. Each worker always returns control to the supervisor, which uses conditional edges to pick the researcher, writer, reviewer or finish. The supervisor prompt gives rules: research first, then write, then review, then finish.

| | Subgraph pipeline | Supervisor |
| --- | --- | --- |
| Routing | Fixed in code | Chosen by the model |
| Control | High | Lower (autonomy is higher) |
| In the demo | Slower, steadier, better article | Faster, shorter, weaker article |
| Risk | Rigid | Wrong routing, wrong tool, tool hallucination (calling a tool that does not exist), overlapping jobs |

The weaker supervisor result was partly because its prompt was less detailed. Students argued, fairly, that the same detail in prompts would give similar quality on a small graph. The instructor agreed, and said the risk grows with the number of steps.

**Rule:** if you have a strict, granular business process, use subgraphs. If you only care about the final output, a supervisor is fine.

**How is a subgraph pipeline different from a chain?** It is a graph. You get state saved after each step, conditional edges, loops and failure handling. A plain chain gives you none of that unless you store state yourself.

## 4. CrewAI

The picture is a team and a ticket board.

| Concept | Meaning |
| --- | --- |
| Agent | **Role** (the job title), **goal** (what it must achieve), **backstory** (past experience plus job description, works like a system prompt) |
| Task | Description plus **expected output** (the acceptance criteria, like a Jira definition of done), assigned to an agent, with optional **context** from other tasks |
| Crew | The agents and tasks together, plus a process |
| LLM | Set per agent or for the crew |
| Verbose | Prints everything the agent does |

The same pipeline took one agent definition per role, three tasks (the writing task gets the research task as context), and a crew run. The output was judged more complete than the LangGraph one by the instructor, and it took far less code.

### Process types

| Process | What happens |
| --- | --- |
| Sequential | Tasks run in order |
| Hierarchical | CrewAI creates a manager agent that assigns tasks to crew members. Equivalent to a LangGraph supervisor. You change only the process setting and give a manager LLM |
| Consensual | Agents agree among themselves. The instructor mentioned it but did not run it |

**Delegation:** `allow_delegation` lets an agent hand work on. You cannot say who may delegate to whom directly. You can only steer through the backstory text ("delegate writing to the writer, not to the reviewer"). Use the hierarchical process for real control. Delegation has no effect in a strictly sequential process.

**Loops:** in hierarchical mode the manager may call the reviewer and writer again if it dislikes the result. It is not guaranteed to help. The instructor saw loops that only wasted tokens.

**Tools:** an agent takes a list of tools (a plain function marked as a tool, a call to an API, or an MCP tool). Nothing else changes.

**Cost and business model:** the framework is open source, and the company sells hosted and enterprise features plus consulting. The instructor said CrewAI also runs on LangChain and LangGraph, which I could not confirm (see Notes).

### Wrong-tool trap (applies to all frameworks)

If you write a bad tool description, the model can call the wrong tool (square instead of square root), notice the answer looks odd, and correct it itself. The final answer looks right, so you only see the problem in the trace. This is why observability matters.

## 5. AutoGen

The picture is a group chat or a meeting.

| Piece | Role |
| --- | --- |
| Assistant agents | One per role (researcher, writer, reviewer), each with a name, a system message and an LLM |
| User proxy agent | Stands in for the user and starts the conversation. With human input mode set to never it is fully automated, and with the reply limit at zero it only sends the first message |
| Group chat | The agent list, the message history, the maximum rounds, the speaker selection method and whether a speaker may repeat |
| Group chat manager | A built-in supervisor that picks the next speaker. Selection can be automatic (the LLM chooses), round-robin, or random |

In the run, the coordinator posted the task, the manager chose researcher, writer, then reviewer (which gave a score and a polished version), and then ended when no one had a reply. Everyone sees every message.

**Strengths:** built-in code execution, human in the loop through the user proxy, readable conversation. **Weakness:** no typed state, less control than a graph. A student asked about richer conversation shapes (tagging a specific agent, breakout rooms, free discussion without a manager). The instructor did not know and promised to research it, so treat the answer as open.

## 6. Side by side

| | LangGraph | CrewAI | AutoGen |
| --- | --- | --- | --- |
| Mental model | State machine, graph | Team with tasks | Group chat |
| Control | Finest, like PyTorch | Medium | Medium |
| State | Explicit typed state | Implicit | Conversation history |
| Routing | Your code, or a supervisor | Sequential or hierarchical manager | Chat manager (LLM, round-robin, random) |
| Human in the loop | Supported, add it | Limited, instructor was unsure | Built in via user proxy |
| Logging | Silent unless you add tracing (LangSmith, Langfuse) | Verbose built-in logs | Verbose built-in logs |
| Learning curve | Steep ("an ocean") | Gentle | Moderate |
| Best for | Production, branching, loops, failure safety, subgraphs. Example: support bot with escalation, code pipeline, research agent | Prototypes, role-based business processes. Example: content pipeline, lead qualifier, onboarding | Exploration, debate, code execution, pair programming, data analysis with code |

**Rules of thumb:** prototype in CrewAI, go to LangGraph for production. Use AutoGen when conversation and code execution are the point. Do not benchmark outputs between them, since they are different ways of thinking (no cost benchmark was known). Several human reviewers (engineer, client, regulator) are just several reviewer agents, called in sequence or under a manager.

**Mixed teams:** use A2A so a LangGraph agent can call a CrewAI agent built by another team.

**Moving from notebook to project:** a CrewAI project splits into `main.py`, `roles.py`, `tasks.py`, a crew factory, and requirements and environment files.

**Human in the loop vs on the loop:** in the loop the agent waits for you before the next step (use it for costly tool calls). On the loop you watch, like being on copy in an email, without blocking.

## 7. Observability from this session

LangSmith showed a waterfall of every call: which agent ran, prompts, token use, latency and cost, and you can sort by latency, then add slow traces to a dataset or an annotation queue for a human to review. RAG metrics (context precision, recall, faithfulness) are not automatic. You build a gold set, define the metrics (for example a tool such as DeepEval), and run them separately from the workflow. See [LangSmith evals](../evals/langsmith-evals.md).

## 8. Side questions answered at the end

| Question | Answer from the session |
| --- | --- |
| In-memory vs hosted vector DB? | Chroma and FAISS in a notebook live in memory on that machine. Pinecone, Qdrant and Weaviate are hosted services. The instructor has no fixed favourite and picks per client. He splits one index into topic-based sub-indexes when similarity degrades |
| How to handle updated documents? | Compare versions and re-embed only what changed, test on a sandbox, switch production after the evals pass, keep old and new versions until then, and keep a version in the metadata so you can filter at query time |
| Is hybrid search a hybrid graph? | No. Hybrid means keyword plus vector search. RAG does not need embeddings; Claude Code searches files with grep |
| Intent detection | It can route to a direct API call, a small model or a large model, or avoid the LLM. A classifier prompt on a small model can do it |
| Production picture | The layers (auth, rate limit, router, guardrails, ingestion, tools, memory, cache, evals, queue) are covered in [production architecture layers](../production-architecture-layers.md) |

## Quick Q&A

| Question | Answer |
| --- | --- |
| Design pattern vs framework? | A pattern is an idea and a diagram. A framework is that idea implemented in code |
| Subgraph pipeline or supervisor? | Strict, granular steps: subgraphs. Only the end result matters: supervisor |
| CrewAI agent fields? | Role, goal, backstory. A task has a description and an expected output |
| CrewAI sequential vs hierarchical? | Fixed order vs a manager agent that assigns tasks |
| What is the AutoGen user proxy? | The agent that represents the user and starts the chat |
| Which first? | Prototype in CrewAI, productionise in LangGraph |
| Why tracing? | A wrong tool call can be corrected silently and only show in the trace |

## Notes

**Corrected:**
- The instructor said CrewAI is built on LangChain and LangGraph. Treat that as unconfirmed (same flag as in [choosing a framework](./choosing-a-framework.md)). Check the CrewAI docs.

**Added by me:**
- The process and delegation tables, the "pattern vs framework" table and the chooser rules are condensed from long discussion.
- I note that Microsoft's newer Microsoft Agent Framework (MAF, mentioned by the instructor) is the successor direction for AutoGen. I did not verify its current status, so check before choosing AutoGen for a new project.

**Not verified:** the cost behaviour of the three (no benchmark was shown), the claim that CrewAI HITL is limited, the claim about consensual process, and the vector DB opinions, which are the instructor's experience.

**Left out:** API keys and notebook links, the instructor's remarks on agent identity and taxes (opinion), and the contact details shared at the end.

**Gap:** the instructor's follow-up on richer AutoGen conversation patterns had not been answered by the end of the session.

---

[Frameworks](./README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
