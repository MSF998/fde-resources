# LangGraph: graph, state and routing

**Source:** Self-study, plus office hours (2026-10-12 and 2026-10-26) and cohort session 1 on LangGraph with business schemas (2026-09-29)

**You are here:** stages 1 to 3 of 6 in the [LangGraph flow](./README.md#the-flow). Next: [business workflows](./business-workflows.md), then [agents with LangGraph](./agents-with-langgraph.md).

**Read first:** [LangChain](../langchain/), [Agentic AI](../../agents/what-is-an-agent.md). See the [learning path](../../learning-tree.md#the-learning-path).

*Question this note answers: how do I model a workflow as a graph that LangGraph can run?*

```mermaid
flowchart LR
    A["1. The idea: nodes, edges, state"] --> B["2. State: overwrite or append"]
    B --> C["3. Routing: branches and loops"]
```

## 1. The idea: nodes, edges and state

**LangChain** runs a **chain**: a fixed line of steps (prompt, model, parser). The path cannot change at run time, and the best you can do is run two chains side by side. **LangGraph** is for workflows where the next step depends on what just happened. You declare every step and every allowed path up front, and LangGraph walks the graph at run time.

| Term | What it is |
| --- | --- |
| **Node** | A plain Python function. It can do anything: print, call an API, call an LLM, query a database |
| **Edge** | The allowed path from one node to the next. It carries **control flow only**, not data |
| **State** | The shared notebook (a typed dictionary or Pydantic model) that every node reads and writes |
| **START / END** | Built-in markers for where the run begins and ends |
| **Compile** | Turns the builder into a runnable graph. Recompile after every change, or it will not run |

### The two jobs

The nodes never call each other and never pass data to each other. After every node finishes, **LangGraph** does two things:

| Question | Who answers it |
| --- | --- |
| **What do I update?** | LangGraph takes what the node **returned** and writes it into the state |
| **Where do I go next?** | LangGraph follows the edge you drew, or calls your router function |

The node's own job is small: read the state it was given, do its work, and **return a dictionary of what it wants to change**. It does not write to the state itself.

```mermaid
flowchart LR
    S([START]) --> G["say_hello node"] --> E([END])
    ST[("State: name, reply")] -.read.-> G
    G -.return reply.-> ST
```

### A first graph

```python
from typing import TypedDict
from langgraph.graph import StateGraph, START, END

class HelloState(TypedDict):      # the notebook: only these two fields exist
    name: str
    reply: str

def say_hello(state: HelloState):
    return {"reply": f"Hello, {state['name']}"}   # return what to write, do not write

builder = StateGraph(HelloState)          # tell the graph what the notebook looks like
builder.add_node("say_hello", say_hello)  # register the function under a name
builder.add_edge(START, "say_hello")
builder.add_edge("say_hello", END)
graph = builder.compile()                 # recompile after any change

print(graph.invoke({"name": "Sameer", "reply": ""}))
```

The sessions built this one in steps. Three details worth keeping:

- **Define the state first, then the nodes, then the graph.** Sketch it on paper before you write code (the instructor's advice).
- **The returned key must match a state field exactly.** Returning `message` when the field is `reply` is silently dropped, and the field never gets set.
- **You can start with an empty state.** `invoke` does not require any fields, but a node that reads a missing field will raise a `KeyError`.

### What is yours and what is LangGraph's

| Yours (rename freely) | LangGraph's (do not rename) |
| --- | --- |
| The state class and its field names | `StateGraph`, `START`, `END`, `add_node`, `add_edge`, `compile`, `invoke` |
| Node names and node functions | The rule that nodes receive the state and return updates |
| What happens inside a node | Running nodes in order and writing returned values |

LangGraph does not define or check your **business schema**. It only reads and writes the fields you declared.

### Why a returned value is not visible yet

The instructor ran a three-node graph (greet, get email, display) with `print(state)` before and after each step. The lesson: inside a node, the state you hold is the one **LangGraph gave you at the start**. Your own return value only reaches the state **after the function returns**. So a node that collects an email and prints the state still shows no email, and the next node sees it.

### Setup recipes (self-study)

An OpenRouter-backed model, then the smallest chat graph:

```python
from langchain_openai import ChatOpenAI
llm = ChatOpenAI(
    model="openai/gpt-4o-mini",  # any OpenRouter model id
    api_key=os.environ["OPENROUTER_API_KEY"],
    base_url="https://openrouter.ai/api/v1",
)

from langgraph.graph import StateGraph, MessagesState, START, END

def call_llm(state: MessagesState):
    response = llm.invoke(state["messages"])
    return {"messages": [response]}

graph = StateGraph(MessagesState)
graph.add_node("call_llm", call_llm)
graph.add_edge(START, "call_llm")
graph.add_edge("call_llm", END)
graph = graph.compile()

result = graph.invoke({"messages": [{"role": "user", "content": "hi!"}]})
print(result["messages"][-1].content)
```

`MessagesState` is a ready-made state with one `messages` field that appends (see section 2). The state can also be a Pydantic `BaseModel`, as in the examples below.

**Interview line:** "A node is a function that reads the state and returns updates. Edges only decide order. After each node, LangGraph writes the returned values into the shared state and picks the next node."

## 2. State: overwrite or append

Every field in the state follows one of two rules when a node returns a value for it.

| Field type | What happens on return | Use for |
| --- | --- | --- |
| **Plain field** (`int`, `str`) | The new value **replaces** the old one | A single current value, such as a number or a consent flag |
| **Annotated field with a reducer** | A **function** merges the new value into the old one | A growing list, such as a chat history |

```python
from typing import Annotated
from langgraph.graph.message import add_messages

class ChatState(TypedDict):
    number: int                                  # overwritten by each return
    messages: Annotated[list, add_messages]      # appended by add_messages
```

If node A returns `{"number": 5}` and node B returns `{"number": 7}`, the state ends with 7. If A returns `{"messages": ["Hi there"]}` and B returns `{"messages": ["hello"]}`, the list holds both.

**Why the append is done by LangGraph and not by your node.** If each node did `state["messages"].append(...)` itself, every node would be editing the shared notebook directly. The instructor's school-attendance picture: the teacher updates the register, the students do not. Nodes ask, the orchestrator writes. The reducer is the function that does the writing.

`add_messages` is the built-in reducer. The instructor called it "a fancy `.append`". You can write your own, for example one that takes `(existing, incoming)` and returns `existing + incoming`, or one that removes items.

> **Added by me, not said in the sessions:** `add_messages` also merges by message ID, so a returned message with an existing ID **replaces** that message and does not add a copy. That is what lets a human-in-the-loop flow edit a message. The sessions showed only the append behaviour.

### Fields that are not in the state

If a node returns a key that is not a state field, it is **ignored**. The sessions showed this with a `result` key. Add the field to the state if you want to keep it.

### Nesting and privacy

Real business schemas are nested: a claim holds a claimant, a policy and a list of bill items. You build the big state out of smaller typed classes (a `UserState`, a `CourseState`, and a `FinalState` that contains both). Inner values can be dictionaries or lists, so the **inner shape can be decided at run time** while the outer fields stay fixed.

**Privacy.** Asked how to stop a function seeing every variable, the instructor showed passing only the **policy part** of the state into the policy helper. That limits what your helper function touches, but the node still receives the whole state. For per-node views of the state, LangGraph has input and output schemas for nodes. I know of that feature but the sessions did not cover it, so check the docs.

**Interview line:** "Plain state fields are overwritten and annotated fields use a reducer to merge. Nodes only return updates, and LangGraph applies them, so the shared state never has two writers fighting."

## 3. Routing: branches and loops

A normal edge always goes to the same next node. A **conditional edge** lets a **router function** choose at run time. A dotted line in the graph picture means conditional.

### Who decides where to go

| Not the node | The router function |
| --- | --- |
| A node only does its work and returns updates | A separate function reads the state and returns where to go |

The office hours said it twice: it is **not the node's job** to decide the next step. (The first session also said "the LLM tells LangGraph where to go", which is only true if your router function reads an LLM's output. See Notes.)

```python
from typing import Literal

# NumberState is any state with a `number` field. The graph has a
# "check_number" node and an "even_node" node.
def route(state: NumberState) -> Literal["even_node", "__end__"]:
    return "even_node" if state["number"] % 2 == 0 else "__end__"

builder.add_conditional_edges("check_number", route)
```

**Why the `Literal` return type.** Without it, LangGraph cannot know which nodes the router may choose, so the drawn graph shows no branch and assumes the path goes straight to END. The `Literal` is a hint that lists the possible destinations.

Two styles do the same job. The self-study notes use a **label map**, where the router returns a short label and a dictionary translates it:

```python
graph.add_conditional_edges(
    "act", route_after_act,
    {"retry": "add", "done": END},   # label -> node
)
```

### Loops are a conditional edge that points back

LangGraph has no loop node. A loop is a conditional edge where one branch goes **back to an earlier node**. Always add a counter or limit so it cannot run forever.

```mermaid
flowchart LR
    G["get_phone"] --> C["check_phone"]
    C -->|"router: retry"| G
    C -->|"router: valid"| N["next step"]
```

### Counting functions

For a graph with several conditional edges, the instructor's counting rule: you write **one function per node, plus one router function per conditional edge**. The router is a function, not a node, so it does not appear as a box in the picture.

### A runnable loop (self-study)

A state with a counter and a threshold, a node `act` that changes an input, and a router that decides whether to retry:

```python
import asyncio
from pydantic import BaseModel
from langgraph.graph import StateGraph, START, END

class MathState(BaseModel):
    num1: float
    num2: float
    sum_result: float = 0
    product_result: float = 0
    final_result: float = 0
    attempts: int = 0          # how many times we went around
    max_attempts: int = 3      # safety valve
    threshold: float = 10.0    # target for final_result

async def add_numbers(state: MathState) -> MathState:
    state.sum_result = state.num1 + state.num2
    return state

async def divide(state: MathState) -> MathState:
    state.product_result = state.sum_result / state.num2
    return state

async def multiply_result(state: MathState) -> MathState:
    state.final_result = state.product_result * 2
    return state

async def act(state: MathState) -> MathState:
    """A node can also change the state for the NEXT loop iteration."""
    state.attempts += 1
    state.num1 += 5
    return state

def route_after_act(state: MathState) -> str:
    """A router: reads the state, returns a label, does NOT return the state."""
    keep_going = state.final_result < state.threshold and state.attempts < state.max_attempts
    return "retry" if keep_going else "done"

graph = StateGraph(MathState)
graph.add_node("add", add_numbers)
graph.add_node("divide", divide)
graph.add_node("multiply", multiply_result)
graph.add_node("act", act)

graph.add_edge(START, "add")
graph.add_edge("add", "divide")
graph.add_edge("divide", "multiply")
graph.add_edge("multiply", "act")
graph.add_conditional_edges("act", route_after_act, {"retry": "add", "done": END})

app = graph.compile()

async def main():
    final_state = await app.ainvoke(MathState(num1=5, num2=3))
    print(final_state["final_result"], final_state["attempts"])

asyncio.run(main())
```

### Beyond one path (named, not taught)

Asked what to do when the flow is more dynamic, the instructor named three features. The sessions did not demonstrate them, so treat these as pointers to read up on.

| Need | Feature named |
| --- | --- |
| Choose the next node from inside a node, with no fixed edge | `Command` (the instructor also called this "edgeless execution") |
| Run branches in parallel and merge their results | Fan-out and fan-in, with a **reducer** on the shared field |
| A manager graph that calls sub-graphs | **Subgraphs** |

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What does an edge carry? | Control flow only. Data moves through the shared state |
| What two questions does LangGraph ask after every node? | What to update in the state, and where to go next |
| Who writes to the state? | LangGraph, using the values the node returned |
| What if a node returns a key that is not in the state? | It is ignored, so add the field to the state |
| Plain field vs annotated field? | Plain is overwritten. Annotated uses a reducer function to merge, for example `add_messages` to append |
| Why use a reducer instead of `list.append` inside a node? | So only the orchestrator writes the shared state, and parallel branches can be merged safely |
| What is a router function? | A function that reads the state and returns the next node (or a label), used by a conditional edge |
| Why add a `Literal` return type to a router? | So LangGraph knows the possible destinations and draws and validates the branches |
| How do you build a loop? | A conditional edge with a branch pointing back to an earlier node, plus a counter or limit |
| Do you need an LLM in LangGraph? | No. The sessions built full workflows with none. LangGraph is built for LLM apps, but it also runs plain functions |

## Notes

- **Merged** the self-study note with the three cohort sessions and reordered it into a learning order (idea, then state, then routing).
- **Corrected:** the first office hour said "the LLM tells LangGraph which parser to go to". LangGraph does not ask a model. A **router function you write** reads the state and returns the destination, and that function may read an LLM's output. The same session later said it is "not the node's job to decide", which matches.
- **Corrected:** the cohort session said "whenever you add a conditional, a fifth node is added". It is a router function, not a node. The instructor's own counting (one function per node plus one per condition) is right.
- **Added by me:** the section 1 comparison table and state diagram, the `HelloState` code, the `add_messages` merge-by-ID note, the `Literal` explanation wording, the loop diagram and the interview lines. The `Command` and subgraph pointers are the instructor's names, with no code taught.
- **Left out:** the first office hour of 2026-10-23, which was cut off after a recap. The instructor's teaching-style remarks and the class-logistics talk are also left out.
- **Not verified:** the instructor's name "edgeless execution". I know `Command` and `Send` as the documented tools, so check the docs before quoting that term.

---

[LangGraph](./README.md) · [Home](../../../README.md)
