# commontraces: an open dataset of real coding-agent sessions

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

Every eval set I build for EricaAgent or a client agent starts with the same problem: I need real sessions, and the real ones are full of secrets and personal data. commontraces is a public, CC0 collection of real Claude Code and Codex sessions that contributors redact on their own machines before uploading. It is useful twice over. First, as material: real multi-hundred-step agent traces I can study for failure modes and use to practise error analysis for the phase 7 eval suite. Second, as a design pattern for clients, especially in healthcare: redact on the device before anything leaves, then let a person review before publishing. That is the shape I want for collecting traces from a hospital's agents.

**Source:** [commontraces](https://commontraces.org/), home page. Read from a stored copy dated 22 December 2026. Picked for the daily AI engineering reading list, 23 December 2026.

**Read first:** [Real-session evals](./real-session-evals.md), [Evals FAQ: error analysis and binary judges](./evals-faq.md), [Agents: evaluate the path as well as the answer](./rag-and-agent-evals.md#agents-evaluate-the-path-as-well-as-the-answer)

*Question this note answers: where can I get real agent traces to study and evaluate on, and how do you collect traces without leaking secrets?*

## The idea in one paragraph

Closed AI labs learn from the sessions people run in their products; open-source researchers and open-weight labs mostly cannot. commontraces is a crowdsourced attempt to close that gap. People who use coding agents (mainly Claude Code and Codex, with some others such as Antigravity) pick sessions they ran, a command-line tool strips keys and personal details on their own machine, they review the result, and then publish it into the public domain under CC0. Anyone can download the traces and train or evaluate on them.

## How contributing works

| Step | What happens |
| --- | --- |
| **Account** | Create one; no email needed. Publishing can be anonymous |
| **Pick sessions** | Either ask your own coding agent to suggest which sessions to share (it waits for approval), or pick them by hand in a terminal interface |
| **Redact locally** | The upload tool removes keys and personal details on the contributor's machine, before upload |
| **Exclude** | Your agent can flag sessions that should not be shared at all |
| **Review and publish** | You read the cleaned session, then publish. Once public it is CC0 and cannot be pulled back into private use |

The listing on the home page shows sessions of roughly 100 to almost 1,000 steps, each labelled with the tool and model used. The home page does not give the total size, file format or fields; those are on the project's download and FAQ pages, which I did not read.

## Local redaction, the pattern to reuse

The important design choice is where the cleaning happens:

| Approach | Risk |
| --- | --- |
| Upload raw, redact on the server | Secrets reach the server even if they are deleted later |
| Redact on the device, then human review | Secrets never leave, if the redactor and the reviewer both do their jobs |

The second is what I would propose to a regulated client. The home page does not say how thorough the redaction is or what it misses, so the human review step is the real safeguard, not an optional extra.

## What I could use it for

- **Error-analysis practice.** Read 20 real traces end to end and label where the agent went wrong, the first step of the [evals FAQ](./evals-faq.md) method.
- **Working-style metrics.** Count scope creep, unasked edits and how often the agent checks in, the kind of measures in [real-session evals](./real-session-evals.md).
- **Test inputs for an action-report auditor.** Real traces make better test cases for the phase 8 build than invented ones.
- **Comparing tools.** Traces are labelled by tool and model, so I can compare how different agents approach similar tasks.

## Limits of the evidence

- The home page does not name its operators (it links an open-source GitHub project and a contact address).
- No published dataset size, format or redaction accuracy on the home page.
- Contributors choose what to share, so the sessions are not a random sample of agent use and likely skew towards successes.
- CC0 means anyone can use a published trace for anything, so a redaction miss is permanent.
- Before using it for anything client-facing, check the licence and data notes on the project's own pages.

## What this means for an FDE

- When a client asks how to build an eval set from production, propose the commontraces shape: redact on the device or inside their network, have a person review, and only then move traces to the eval store.
- Keep a redaction miss rate as a metric: sample cleaned traces and count anything that should have been removed.
- Use public traces to practise and to seed test cases, never as a stand-in for the client's own data.

**Interview line:** "For agent evals I want real sessions, not invented ones. Datasets like commontraces show how to get them safely: redact on the device before anything is uploaded, have a person review each session, then publish. I'd use the same pattern inside a client's network to turn production traces into an eval set."

## Interview question

*A hospital wants you to evaluate its clinical documentation agent on real sessions, but the sessions contain patient data. How do you build the eval set?*

Answer outline: never move raw sessions out of their environment; redact identifiers and secrets inside their network with a tested redactor; have a person review a sample (or all, at first) before traces enter the eval store; measure the redactor's miss rate; keep an audit log of who saw what; label the cleaned traces for error analysis and build binary judges from them.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is commontraces? | A crowdsourced, public collection of real coding-agent sessions |
| Which agents? | Mainly Claude Code and Codex, plus some others |
| Licence? | CC0, public domain |
| How are secrets removed? | A command-line tool redacts keys and personal details on the contributor's machine, then the contributor reviews |
| Biggest caution? | Redaction accuracy isn't stated, and a published trace can't be taken back |
| Pattern to reuse for clients? | Redact locally, review by a person, then store |

## Sources

- [commontraces](https://commontraces.org/), home page, stored copy retrieved 22 December 2026.
