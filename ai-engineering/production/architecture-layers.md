# Production architecture, built up layer by layer

**Source:** Cohort session (2026-10-15), the "what a production system looks like" part. Instructor Vinay Kumar, who also shared two interactive simulations of this flow (not copied here).

**Read first:** [How to approach AI system design](../ai-system-design.md).

*Question this note answers: starting from a user and a model, what do I add, in what order, and why?*

```mermaid
flowchart LR
    L1["1. LLM, knowledge, tools, memory"] --> L2["2. Many users:<br/>auth, load, limits"]
    L2 --> L3["3. Router and guardrails"]
    L3 --> L4["4. Knowledge and ingestion"]
    L4 --> L5["5. Tools and human control"]
    L5 --> L6["6. Memory"]
    L6 --> L7["7. Observability and evals"]
    L7 --> L8["8. What is still missing"]
```

## 1. The proof of concept

The base is the four parts the course keeps using (LKTM): **L**LM, **K**nowledge base, **T**ools, **M**emory. The user talks to the model. The model reaches knowledge and memory through **tools**:

- A **local function** is a Python function (a calculator).
- An **API** is that function served over the network.
- **MCP** is many APIs behind one standard interface. See [MCP](../tools-and-mcp/model-context-protocol/).
- **Knowledge** is exposed as a retrieval function bound as a tool (agentic RAG).
- **Memory** is also exposed through tools that read and write a store.

This is fine for a proof of concept with one user. It cannot decide who may ask, what, how much, or how fast.

## 2. Many users: authenticate, balance, limit

| Layer | Job | Examples named |
| --- | --- | --- |
| **Edge protection** | Block floods of requests (denial of service) | Cloudflare |
| **Authentication** | Is this a logged-in user, and internal or external? | OIDC, Auth0 |
| **Load balancer** | Send each request to a healthy server | A balancer in front of identical servers |
| **Rate limiter** | Cap requests and tokens per user | A token budget per user per day |

These are **non-functional requirements**: how many users, how many messages, how many tokens per user. The model can be any: a hosted LLM, a small model, a local model or a mix.

## 3. Router and guardrails

After the user is let in, the system **detects intent** before spending big-model tokens:

- Is it a jailbreak attempt? Block it early.
- Is it a simple classification? A small classifier model may be enough, and cheaper than an LLM.
- Does it carry personal data (PII or, in healthcare, PHI)? Sanitise it.

An **input guardrail** sits here and an **output guardrail** after the answer (for example to catch PII leaving). In the simulation a jailbreak was blocked in about 100 milliseconds, before any expensive call.

## 4. Knowledge and ingestion

Add an **ingestion pipeline** that keeps the knowledge base fresh. When a policy document changes, do not re-embed all 500 chunks. Detect what changed and re-embed only those chunks, so you do not pay for the rest. Knowledge base is for slow-changing material (a document store). Anything that changes quickly comes through tools. Add **context engineering** here, because retrieved text now has to be arranged for the model.

## 5. Tools and human control

Tools reach dynamic data and take actions. Because actions can be risky, add **human in the loop** (a person approves before it happens) and **human on the loop** (a person watches and can step in). An agent loop ends when the task is finished, or when it needs a human. See [agents](../agents/01-what-an-agent-is/01-what-is-an-agent.md).

## 6. Memory

Add the memory types from [the memory notes](../agents/05-memory/01-agent-memory.md). The model reads and writes them through tools. Memory is kept per user, so the token count and the stored facts are per user too.

## 7. Observability and evals

Without a view into the system, you cannot answer: did the input guardrail fire, did the model call the right tool, what did the tool return, did it use memory, did the output guardrail fire? So add **traces and eval tests**. Long-running agents (hours) need this most. See [observability](../observability/notes.md).

## 8. What is still missing

The instructor's list of what the teaching version lacks and production adds:

| Missing | Why |
| --- | --- |
| **AI gateway** | One place that routes to models, with logging and limits. Open options named: LiteLLM, and a Vercel offering |
| **Fallback provider** | A second model when the first is down or rate limited |
| **Scale and backup** | Replicas, queues, recovery |
| **Guardrail and eval depth** | Not yet taught at that point in the course |

His own north star for building agents: **scalable, secure, measurable, deployable, observable, affordable**.

## Quick Q&A

| Question | Answer |
| --- | --- |
| Why a router before the model? | Block abuse and send simple work to a cheap path before spending big-model tokens |
| What is a non-functional requirement? | A limit or quality target: users, tokens, speed, who may ask what |
| Knowledge base or tool? | Knowledge for slow-changing documents. Tools for live data and actions |
| Why an ingestion pipeline? | Keep knowledge fresh and re-embed only what changed |
| What does an AI gateway add? | Routing, fallback, logging and limits across model providers |

## Notes

- **Restructured** from a spoken build-up over a hand-drawn diagram into eight numbered layers.
- **Added by me:** the layer order diagram, the table of layers and the Quick Q&A. The "small classifier model" is my reading: the session named a model whose name the audio garbled, so I did not name it.
- **Not verified:** the tool names given for the gateway and the specific products (Cloudflare, Auth0, OIDC) are the instructor's examples, and I did not check them. Replace with your stack.
- **Left out:** the simulation walkthroughs, the story of the model-news from that day, and the folder-layout talk (see [subgraphs and project layout](../frameworks/langgraph/subgraphs-and-project-layout.md#5-notebook-to-project-files)).

---

[Production](./README.md) · [AI Engineering](../README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
