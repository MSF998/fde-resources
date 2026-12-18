# Choosing an agent framework: LangGraph, CrewAI, AutoGen

**Source:** Cohort session on subgraphs and multi-framework agents (2026-10-13). Instructor Vinay Kumar. Short version also in [agents with LangGraph](./langgraph/agents-with-langgraph.md#which-framework).

**Deeper:** [framework masterclass](./framework-masterclass.md) builds the same pipeline in all three.

**Read first:** [LangGraph](./langgraph/), [Agents](../agents/).

*Question this note answers: which framework should I pick, and can agents built in different frameworks work together?*

## 1. Different schools of thought, not rivals

The instructor's rule: do not ask "what can X do that Y cannot". Ask which way of thinking fits your team. All three can express the same workflow.

| Framework | The picture | You define | Pick it when |
| --- | --- | --- | --- |
| **LangGraph** | A state machine. Fine control, like writing C++ | Nodes, edges, state, routers | You need control of every step: branches, loops, parallel work, subgraphs, checkpoints |
| **CrewAI** | A team with a manager. Higher level, more opinionated | Agents by **role, goal, backstory**, and tasks with a description and expected output | Your team thinks in jobs and tickets, or the builders are not deep programmers |
| **AutoGen** | A group chat or round table | Agents that talk, with a chat manager choosing the next speaker | You want to see who said what to whom in a conversation between agents |

The same research, write and review problem was built in all three. Solving one problem three ways is the clearest comparison.

**Flow.** CrewAI now has a workflow feature, **Flow**, which is its parallel to a graph. So they overlap more over time.

**No super framework.** A student asked for an all-in-one framework. The answer was that none exists, and that LangGraph is not easy: it has fan-out and fan-in, subgraphs, edgeless execution and middleware, and the course is only starting on it.

## 2. Mixed teams: A2A

If another team wrote an agent in CrewAI and yours is in LangGraph, they can still work together. The **agent to agent (A2A) protocol** lets one agent act as a server and another as a client, whatever the framework behind each. That is the point of the protocol. See [agentic protocols](../agents/what-is-an-agent.md#2-agentic-protocols).

## 3. What to say in an interview

"I pick by team and control, not by feature lists. LangGraph when I need explicit control and checkpoints, CrewAI when the team thinks in roles and tasks, AutoGen when I need to watch the conversation. A2A lets them interoperate."

## Quick Q&A

| Question | Answer |
| --- | --- |
| LangGraph or CrewAI? | Control and explicit state, or roles and tasks. Both can do either, so choose by how your team thinks |
| What is the CrewAI role, goal, backstory? | The way you describe each agent: what job, what it aims for, and its background |
| When AutoGen? | When the visible agent conversation is the point |
| Can they interoperate? | Yes, through A2A |

## Notes

- **Corrected:** the instructor said CrewAI uses LangGraph and LangChain inside, so it is not a competing technology. I could not confirm that, and I believe CrewAI describes itself as its own framework independent of LangChain. The comparison above does not depend on it. Check the current CrewAI documentation.
- **Added by me:** the chooser table and the interview line.
- **Not verified:** that CrewAI's Flow is analogous to LangGraph in features. It is the instructor's comparison, and I did not read the CrewAI docs.
- **Left out:** the line-by-line notebook code for CrewAI and AutoGen.

---

[Up one level](./README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
