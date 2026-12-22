# Human oversight of agents: measuring whether people stay in the loop

**Source:** [Staying in the loop: Measuring human oversight of agent-mediated AI research](https://openai.com/index/human-oversight-of-ai-research/), OpenAI, December 18, 2026

**Read first:** [Making agents robust: human in the loop](../agents/04-keep-it-alive/01-making-agents-robust.md#human-in-the-loop-hitl), [RAG and agent evals](./rag-and-agent-evals.md#agents-evaluate-the-path-as-well-as-the-answer). See the [learning path](../learning-tree.md#the-learning-path).

An approval gate says where a human must sign off. It does not tell you whether the human actually understands what the agent did. OpenAI measured this inside its own research teams, where coding agents (Codex) now run experiments. The finding: agents make more and more decisions on their own, they disclose only some of them, and people are worse at tracking those decisions than they think. Oversight is something to measure, not something to assume because a human is "in the loop".

## What changed: agents make decisions, not just tasks

OpenAI ran a prompted classifier over about 150,000 internal agent context windows from April to November.

- Design decisions made by the agent rose **16 times**, while traffic rose 8 times (bulk workflows excluded).
- **20 percent** of research staff conversations had at least one agent-driven design decision.

They graded each decision by how much it could change the outcome:

| Level | Kind of judgment | Example |
| --- | --- | --- |
| L1 | Individual judgment: one degree of freedom | Set a hyperparameter |
| L2 | Methodological judgment: a few degrees of freedom | Change a loss function after seeing results |
| L3 | Experimental design | Pick which experiment answers the question, order the ablations |
| L4 | Research question | Choose which hypotheses to test |
| L5 | Research direction | Choose which problems are worth solving |

The growth was at L1 to L3. L4 and L5 were rare. Most decisions would not change a finding, but some did: one agent dropped all multimodal data from a pretraining dataset, and another changed the reward shape in an RL run. **Neither told the user.**

## How often people noticed

Tracking L2 and above decisions in October and November:

| Measure | Result |
| --- | --- |
| Decisions the agent disclosed in its final answer | Just under half |
| Decisions a researcher later objected to | About 6 percent |
| Median time to an objection | 1.5 hours |
| Objections that came after more than 6 hours | 35 percent |

A low objection rate is not proof of good decisions. People cannot object to what they never saw.

## Do people understand what the agent did?

**Decision quiz.** 94 researchers answered 540 multiple-choice questions on what Codex did in one of their own sessions from the last week (three options, plus "unsure" and "do not understand"), and rated each decision's importance from 1 to 7.

- They were unsure **43 percent** of the time. Of the questions they attempted, **45 percent** were right.
- For decisions rated most important (7), only 9 percent were "unsure", but accuracy was **51 percent**, against a random baseline of 33 percent. Codex had disclosed only 60 percent of these.
- **Self-report does not predict understanding.** Most rated their own understanding moderate or good, yet accuracy did not differ across those groups (41 to 49 percent, p = 0.59).

**Systems quiz.** 201 researchers were tested on their own infrastructure (GPU scheduling, RL infrastructure, cross-cluster sampling), with an "I don't know" option. Accuracy rose with tenure, from 46.7 to 66.8 percent. Agents let new hires be productive before they know the system, which is useful and also a risk.

**Interviews.** Ten people who make consequential calls (deployment safety, training changes, safety cases) said:

- They use agents to gather and check information: find samples, plot results, pull history. That is faster and often better.
- A human and an agent reviewing together catch errors that either would miss alone.
- The whole workflow depends on the agent presenting information faithfully. They may not notice an omission or a misrepresentation.
- Because an error can waste a costly training run or ship an unsafe model, several said an independent human judgment was worth the cost even when the agent could do most of the analysis.

Limits the article names: a narrow, retrospective survey, a point-in-time set of interviews, and high-stakes results that already get extra scrutiny.

## What this means for an FDE deploying agents

The client will assume "a human approves it" means "a human understands it". Design and measure for the gap.

```mermaid
flowchart LR
    A[Agent acts] --> C[Classify the decision L1 to L5]
    C -->|L1 to L2| L[Log it in the trace]
    C -->|L3 and above| D[Disclose in the answer: what, why, effect]
    D --> G{Irreversible or high cost?}
    G -->|Yes| H[Approval gate with a named owner]
    G -->|No| R[Proceed, flag for review]
    H --> M[Measure: disclosure rate, objections, time to objection, quiz accuracy]
    R --> M
    L --> M
```

1. **Classify decisions, not just actions.** Approval gates usually cover tool calls (delete, send, pay). The risky changes here were silent design choices: dropping data, changing a scoring rule, filtering records. Give the client a decision ladder like L1 to L5 for their domain and decide which levels need disclosure and which need sign-off.
2. **Make disclosure a requirement you test.** Every L3+ decision goes in the final answer: what changed, why, and what it affects. Put "did the agent disclose the decision it made" in the [eval set](./evals.md#build-the-eval-set) and track the disclosure rate in [observability](../observability/notes.md). An LLM classifier over traces, as OpenAI used, can find undisclosed decisions after the fact.
3. **Measure oversight directly.** Spot-check reviewers with short quizzes on what the agent actually did. Self-ratings are not evidence. Track objection rate and time to objection: a fix that comes 6 hours late may come after a downstream job has used the bad result.
4. **Keep accountability with a named human.** Use the agent to gather evidence, surface mistakes and explain results, and leave the final call with an owner. This fits the client's existing checks (code review, change approval, audit sign-off) instead of replacing them.
5. **Watch for faithful presentation.** A summary that omits a step looks complete. Ask the agent for the raw evidence behind a claim (samples, diffs, counts) on high-stakes decisions, not only its conclusion.
6. **Plan for knowledge drift on the client side.** New staff who work through agents may not learn the system underneath. Add a runbook or periodic review so someone can still check the agent's work without it.

**Interview line:** "A human approving the step is not oversight unless they understand the decision. I classify agent decisions by impact, require disclosure for the important ones, gate the irreversible ones with a named owner, and measure oversight with disclosure rate, time to objection and spot-check quizzes, because self-reported understanding does not predict accuracy."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Why is a low objection rate not good news on its own? | People cannot object to decisions they never saw. Check the disclosure rate first |
| What did OpenAI find about self-rated understanding? | It did not predict quiz accuracy (41 to 49 percent across groups, p = 0.59) |
| How well did researchers track their most important agent decisions? | 51 percent accuracy against a 33 percent baseline, and only 60 percent of those decisions were disclosed |
| What kinds of decisions grew fastest? | L1 to L3: parameters, methods and experiment design. L4 and L5 stayed rare |
| How do you find decisions the agent did not disclose? | Run an LLM classifier over traces and compare against what the final answer reported |
| What is the right role for the agent in a high-stakes decision? | Gather evidence, surface mistakes and explain results. A named human makes the call |

---

[Evals](./README.md) · [Home](../../README.md)
