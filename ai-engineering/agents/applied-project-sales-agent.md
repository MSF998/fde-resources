# Applied project: a sales assistant agent (Aura)

**Source:** Applied AI build session, 2025-07-25 (discovery framing, then a hands-on build)

A worked project in two halves. First, how a forward deployed engineer (FDE) discovers what to build for a chief sales officer. Second, how to build it: test the tools, add Redis memory, wire a tool-calling chain. It is the practical follow-up to [tool calling](../frameworks/langchain/tool-calling.md) and [production failure modes](../frameworks/langchain/production-failure-modes.md).

**You are here:** stage 8 of 8 in the [agents flow](./README.md#the-flow), project 1 of 2. Before this: [the harness](./harness-engineering/). Next: [the travel recovery agent](./applied-project-recovery-agent.md).
**Read first:** [tool calling](../frameworks/langchain/tool-calling.md) and [agentic patterns](./when-to-use-an-agent.md#3-the-work-backwards-method).

```mermaid
flowchart LR
    A[1. Discover: which admin tasks hurt] --> B[2. Two-layer check: data and integration]
    B --> C[3. Pick one flow: discount to quote]
    C --> D[4. Test each tool alone]
    D --> E[5. Memory in Redis, one thread per lead]
    E --> F[6. Chain: LLM, prompt, tool loop]
```

## 1. Discovery: finding the problem

The client is a chief sales officer. The opening fact: an account executive spends only about 28 to 30 percent of the time selling, and about 70 percent on administration (the instructor cited a Salesforce study; the figure was not verified here).

| Technique | What you do | Why |
| --- | --- | --- |
| Ask "what" first | List the admin tasks: CRM updates, internal meetings, research, email follow-ups, quotes, forecasting | You need the task list before you ask why |
| Then layered "why" | For each painful task ask why it is slow, then why again | Reaches the real cause, not the symptom |
| Hypothesis first | Form a candidate solution, then work backwards to the questions that would prove or kill it | Saves interview time |
| Success metric | Ask what success looks like at day 90, and how adoption and job impact are measured | Gives you a target and an adoption plan |
| Never automate the whole process | Always leave a middle ground with a human step | Ethics (minimal impact on human labor) and risk |

**What the business said is off limits:** customer meetings and the selling itself. Everything else is a candidate.

Ideas students proposed: fill meeting-transcript templates with an LLM, auto minutes of meeting, summary for managers, lead qualification, lookup of pre-approved discounts, fact check against policy.

**Interview line:** "I start with what the work is, then ask why in layers, and I propose a hypothesis early so my questions test it. I always keep a human step."

## 2. The two-layer check before you build

Before designing, ask what you can actually reach.

| Layer | Question | If the answer is no |
| --- | --- | --- |
| Database layer | What proprietary data can you read? | You are only a thin wrapper over a model |
| Application integration layer | Can you call the CRM directly? | Usually not. Go through the backend database instead |

If you own neither the data nor the tools, a platform vendor (for example Copilot) can replace your tool in days. The instructor's example was an HR tool made obsolete this way.

## 3. The flow that was built

A customer asks for a discount (say 20 percent).

1. The agent reads the policy to find who must approve (the sample policy: up to 5 percent sales manager, above 5 up to 10 director, above 10 up to 15 VP of sales, above 15 not allowed in the standard process).
2. It finds the approver, drafts and sends an approval email.
3. After approval it offers to generate a quote.
4. It sends the quote email to the customer (use a test address you control, not a real customer).

The approver tool only returns who the approver is. It does not return an approved or not-approved status, so the approval itself is a separate human step. Student question, instructor confirmed.

## 4. Test every tool alone first

Task 1 was only to copy the functions into a notebook, wrap each as a tool, and call it with sample inputs. The point is to understand the data before writing any prompt.

| Tool | Input | Returns |
| --- | --- | --- |
| Get lead | lead ID | company, contact, expected users, budget, timeline, billing preference, account ID |
| Get lead notes | lead ID, note type | notes of one type (discovery, requirement, risk, commercial) |
| Get contacts | account ID (taken from the lead result) | contacts, used to send the email |
| Get products | product codes | price per product |
| Read policy | topic | policy text (a stand-in for a RAG tool in a real system) |
| Calculate quote | users, products, discount | final price per product |
| Get approver | discount | who must approve |
| Send email | recipient, subject, body | sends mail |

Each tool gets a Pydantic input schema (see [Pydantic and structured output](../frameworks/langchain/pydantic-and-structured-output.md)). Tools chain: the lead result gives the account ID, which the contacts tool needs.

**Safety:** the email tool was pointed at the instructor's own address, not the customer's. Do the same, and do not give an agent mailbox access with your real account.

## 5. Memory: one thread per lead

The design is a dashboard where each lead has its own chat. So the thread ID is the lead ID. The same lead ID is the key for Redis and, ideally, the idempotency key.

- Key pattern: `<prefix>:<lead_id>:messages`.
- Save with `RPUSH` (appends on the right, so no reversing on load), load with `LRANGE`, and a clear function.
- Convert messages to JSON and back with the LangChain helpers (`messages_to_dict`, `messages_from_dict`), so human, AI and tool messages survive.
- Summarization was skipped as homework.

## 6. The chain: three parts

| Part | What it is |
| --- | --- |
| LLM | The chat model, bound to the tools |
| Chat prompt template | System prompt (what to do, built from your understanding of the tools), a history placeholder, the human input |
| Tool loop | While the response has tool calls: run each tool, append a `ToolMessage`, call the model again |

The saved history showed the model calling get lead, then get contacts, and so on, one tool at a time, then writing a final answer. You only see the last answer unless you load the thread back from Redis.

## 7. Bugs hit in class, and what they teach

| Bug | Cause | Fix |
| --- | --- | --- |
| Missing variable error for history | The prompt template had no messages placeholder for history | Add a messages placeholder named history |
| History was the wrong type | Needs a list of messages, not a string | Load from Redis as message objects |
| Provider error: an assistant message with tool calls must be followed by tool messages | A previous crashed run left a half-saved turn in Redis | Clear the thread, then save only whole turns |
| Table missing in one notebook | Database not created or path differed | Re-upload the data and policy folders and check the paths |

**Design note from the instructor:** putting the lead ID into the prompt is not ideal. It was done for the demo.

## Quick Q&A

| Question | Answer |
| --- | --- |
| Why ask "what" before "why"? | You need the list of tasks first, then you can find the real cause of each |
| Why not automate the whole sales process? | Risk and ethics. Keep a human step and design for minimal job impact |
| What are the two layers you check first? | Database layer (data you can access) and application integration layer (often through the backend database) |
| Why test tools before the agent? | You learn the data and catch bad inputs before the model adds noise |
| Why is the thread ID the lead ID? | One chat per lead, and it makes saves repeatable |
| What stops two tools from clashing? | One tool per job, a clear schema, and a prompt that says when to use each |

## Notes

**Added by me:**
- The two interview lines and the discovery table are my condensation of what was said.
- The bug table groups errors that appeared in class. The tool-message error cause is my reading of the message.

**Not verified:** the Salesforce statistic, and the Copilot HR-tool example.

**Left out:** credentials, mailbox settings, and personal contact details from the session. A homework note about deploying this as an API was left to the later deployment notes.

**Gap:** the transcript has no final tested output, only part of a run.

---

[Agents](./README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
