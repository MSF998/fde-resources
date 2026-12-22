# One agent vs many: what Werk gained and lost going from nine agents to one

**Source:** [From nine agents to one: what we gained, lost and overlooked](https://blog.getwerk.ai/posts/from-nine-agents-to-one), Guillermo Baigorria (Head of Technology, Werk), 16 December 2026. Found via The Daily Diff (tdd.cat), 2026-12-16.

**Read first:** [Several agents: cost, handoffs and other failures](./01-multi-agent-systems.md#cost-handoffs-and-other-failures), [When to use an agent: single agent](../02-decide/01-when-to-use-an-agent.md#single-agent)

Werk is a project-management app you use by chatting from a phone. Every message went through nine agents: a router, six specialists (record work, project questions, reminders, app help, small talk, sensitive situations), an editor that cleaned dictated text, and a reply writer. About one message in ten took over 20 seconds. On 7 December the team replaced all nine with one agent that reads the message, acts and replies. Seven background agents (photos, documents, suggestions, summaries, translation) stayed. The honest result: faster, but the first version was **less** accurate, and the gains came from harness fixes, not from the merge itself.

## Where the time went

- Router, editor and reply agent: 16% of time in a typical message. In messages of 15 seconds or more, about 3 of nearly 20 seconds.
- Specialists made 2 to 5 model calls in sequence.
- In two of three messages the system rejected an action and the model had to be called again.
- About a third of slow messages had delays nobody could explain, and were excluded.

## The first prototype: all instructions in one prompt

| Metric | Nine agents | One-agent prototype |
| --- | --- | --- |
| Model calls per message | 4.4 | 2.3 |
| Median latency | 3.9 s | 3.3 s |
| 90th percentile latency | 7.5 s | 5.7 s |
| Model cost per message | baseline | 8% lower |
| Pass rate | 73.8% | 68.2% |

- On slow request types, median latency fell 28% but the pass rate fell from 90% to 77%.
- Of the outcomes that changed, 64% went from pass to fail. The most common regression (almost a third) was the missing dictation clean-up the editor used to do.
- About 6% of cases (a pending question in the conversation) could not run on the prototype and were excluded.
- Anthropic's guide on merging subagents reports quality gains at several companies. This prototype did not show one.

They went ahead anyway because slow messages were the biggest complaint and the product was not public yet.

## What they changed after measuring

1. **Reply after results.** The agent requests actions, sees their results, then replies. The prototype tried to do it all in one call, and managed that in fewer than 1 in 10 messages.
2. **Batch tools.** One call can create or change several cards.
3. **Dictation clean-up** moved into the single agent.
4. **The harness orders dependent actions.** The model can refer to "the first new card in this call", and the harness runs the reminder after the card exists (an idea from LLMCompiler, Kim et al. 2023). If the reference matches no new card, the harness rejects the reminder instead of attaching it to the wrong card. In early tests over half of all rejections were reminders arriving before their card.

```mermaid
flowchart LR
    M[User message] --> C[Context assembly:<br/>conversation, cards,<br/>members, workflow steps]
    C --> A[One conversation agent]
    A -->|batch of actions,<br/>with references| H[Harness:<br/>orders actions,<br/>checks permissions,<br/>records changes]
    H -->|results| A
    A --> R[Reply]
```

## A prompt optimizer that overfit

GEPA (an instruction optimizer) raised correct card choice from 40% to 93% on unseen cases. But on a checklist request where the right move was to **ask**, accuracy fell from 79% to 29%: the agent ticked items without asking. They dropped that version, narrowed the rule by hand, and kept only one optimizer suggestion about clarifying questions.

## Debug in three steps

Debugging felt easier with one agent, because each call holds what came before (observed, not measured). But mistakes can no longer be blamed on a specialist, so they trace the **first wrong decision** and ask what the agent could have known at that point.

| Step | Cause | Fix | Example |
| --- | --- | --- | --- |
| 1 | A fact was missing | The harness supplies it | A tool result gave only a photo count, so the agent re-attached a photo and wrongly told the user it predated their message. Results now name the file |
| 2 | A reasonable request was rejected | The harness interprets it | 83% of first attempts to ask about a workflow step were rejected because the model used board names and the tool wanted internal IDs. The server now maps names to IDs |
| 3 | Wrong choice despite correct facts | Fix the instructions, then test related decisions | The GEPA case above |

## Where it stands

Combined version in development tests: 87% pass against 75 to 79% for the current instructions, median 4.1 s against 3.4 s (measured at different times). It is still below the team's minimum pass rate, so it stays in the lab. Samples are small, and the test sets for the prototype and the current version differ, so they are not directly comparable.

**Their rule of thumb:** use several agents when work can run in parallel and merge at the end. Use one agent when one step needs another's result. Let the harness, not the model, enforce ordering and do lookups it can do deterministically.

## What this means for an FDE

1. **Measure before you merge or split.** Count model calls, p50 and p90 latency, cost and pass rate per message type. Werk's latency win came with a quality loss at first.
2. **Find the rejected-action loop.** If the system rejects the model's actions often, each rejection is another model call. Fix the cause in the harness.
3. **Make tool results name what they touched** (file names, record IDs), not just counts.
4. **Map human names to IDs on the server** instead of asking the model to know internal IDs.
5. **Let the harness order dependent actions** with references, and reject a dangling reference rather than guessing.
6. **Check optimizer output on neighbouring cases,** especially "should ask a clarifying question" cases.

**Interview line:** "When agents depend on each other's results I prefer one agent with batch tools, and let the harness order actions and resolve IDs. I measure latency and pass rate per message type before and after, because a merge can trade quality for speed."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Why merge nine agents into one? | Slow messages: 1 in 10 took over 20 seconds, with sequential calls and rejected actions |
| Did the first merge improve quality? | No. Pass rate fell from 73.8% to 68.2% |
| Main harness fix? | Reply after seeing action results, batch tools, harness-ordered dependent actions |
| How do you debug one agent? | Find the first wrong decision: missing fact, rejected reasonable request, or wrong choice |
| When keep several agents? | When work runs in parallel and merges at the end |
| What went wrong with GEPA? | It overfit: asking-first accuracy fell from 79% to 29% |

## Sources and changes

- **From the article:** everything above unless marked.
- **Added by me:** the diagram (drawn from the article's architecture list), the debug table layout, the "What this means for an FDE" section and the interview line.

---

[Agents](../README.md) · [Home](../../../README.md)
