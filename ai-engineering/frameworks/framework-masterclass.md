# One pipeline, three frameworks

The same research and write job in LangGraph, CrewAI and Microsoft Agent Framework. Page 2 of 2.

**You are here:** page 2 of 2. Before: [Choosing a framework](./choosing-a-framework.md). Next: [Sales agent project](../agents/08-build/01-applied-project-sales-agent.md).

```mermaid
flowchart TD
    P["Task: research, then write"] --> L["LangGraph: nodes and edges"]
    P --> C["CrewAI: agents and tasks"]
    P --> M["Agent Framework: agents and a builder"]
```

A **design pattern** is an idea about structure. A **framework** is code that implements it. The pattern here is a fixed sequence, so only the framework changes.

## 1. LangGraph

You wire the order yourself.

```python
from typing import TypedDict
from langchain.chat_models import init_chat_model
from langgraph.graph import StateGraph, START, END

model = init_chat_model("openai:gpt-5.4-mini")

class State(TypedDict):
    topic: str
    notes: str
    article: str

def research(state: State):
    return {"notes": model.invoke(f"List five facts about {state['topic']}").text}

def write(state: State):
    return {"article": model.invoke(f"Write a short article from these notes:\n{state['notes']}").text}

builder = StateGraph(State)
builder.add_node("research", research)
builder.add_node("write", write)
builder.add_edge(START, "research")
builder.add_edge("research", "write")
builder.add_edge("write", END)
pipeline = builder.compile()
```

## 2. CrewAI

You describe people and their tasks.

```python
from crewai import Agent, Crew, Process, Task

researcher = Agent(role="Researcher", goal="Collect facts about {topic}",
                   backstory="You find and summarize facts.")
writer = Agent(role="Writer", goal="Write about {topic}",
               backstory="You turn notes into clear prose.")

research_task = Task(description="Research {topic}.", expected_output="Five facts.",
                     agent=researcher)
write_task = Task(description="Write a short article about {topic}.",
                  expected_output="Three paragraphs.", agent=writer,
                  context=[research_task])

crew = Crew(agents=[researcher, writer], tasks=[research_task, write_task],
            process=Process.sequential)
result = crew.kickoff(inputs={"topic": "AI agents"})
```

- **Expected output** works like a definition of done.
- `Process.hierarchical` adds a manager agent that hands out tasks. It needs a manager model, and can spend many tokens going back and forth.

## 3. Microsoft Agent Framework

You create agents and join them with a builder.

```python
import os
from agent_framework.foundry import FoundryChatClient
from agent_framework.orchestrations import SequentialBuilder
from azure.identity import AzureCliCredential

client = FoundryChatClient(
    project_endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
    model=os.environ["FOUNDRY_MODEL"],
    credential=AzureCliCredential(),
)
researcher = client.as_agent(name="researcher", instructions="List five facts.")
writer = client.as_agent(name="writer", instructions="Write a short article from the facts.")

workflow = SequentialBuilder(participants=[researcher, writer]).build()

async def main():
    events = await workflow.run("AI agents")
    print(events.get_outputs())
```

This example uses Azure's model service. Other providers have their own clients.

## 4. Side by side

| | LangGraph | CrewAI | Agent Framework |
| --- | --- | --- | --- |
| You think in | State and steps | Roles and tasks | Agents and patterns |
| Control | Finest | Medium, more with Flows | Medium to fine |
| State | Explicit | Task context, or Flow state | Passed by the workflow |
| Effort to start | Most | Least | Medium |

## 5. What carries across all three

- **Fixed order or manager?** A fixed order for a strict process. A manager only when the next step depends on the content.
- **A small model can do well** when the job is broken into steps.
- **Trace it.** A model can hide a wrong tool call behind a correct-looking answer.
- **Human in the loop** waits for approval before acting. **On the loop** watches without blocking.

**Interview line:** "The pattern comes first. The framework decides how much of the wiring I write and how much control I keep."

## Quick Q&A

| Question | Answer |
| --- | --- |
| Pattern or framework? | An idea, or code that implements it |
| CrewAI sequential or hierarchical? | A fixed order, or a manager that assigns work |
| Which gives the most control? | LangGraph |

## Check yourself

1. Which of the three would you use for a refund process with approval, and why?
2. What goes in a CrewAI task besides its description?

## Notes

- **Source:** framework masterclass (2026-11-15), instructor Vinay Kumar.
- **Updated 2026-12-19:** AutoGen was replaced by Microsoft Agent Framework, which the instructor mentioned. The session's run-time and quality comparisons were cut, since one run with different prompts proves little. The vector database side questions were cut as off topic.
- **Added by me:** the short code for each framework, taken from current docs rather than the class notebooks.
- **Not verified:** none of this code was run, and package names and imports change often.
- **Docs:** [CrewAI processes](https://docs.crewai.com/en/concepts/processes), [Agent Framework orchestrations](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/).

**Next: [Sales agent project](../agents/08-build/01-applied-project-sales-agent.md)** Put the pieces together on a real project.

---

[Frameworks](./README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
