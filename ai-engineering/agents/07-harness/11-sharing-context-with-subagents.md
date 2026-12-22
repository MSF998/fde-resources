# Sharing context with subagents: give the worker the original request

**Source:** [How should agents share context?](https://ringlochid.me/posts/how-should-agents-share-context/), Leo (personal blog, ringlochid.me), date not shown on the page. Found via The Daily Diff (tdd.cat), 2026-12-16.

**Read first:** [Several agents: cost, handoffs and other failures](../06-several-agents/01-multi-agent-systems.md#cost-handoffs-and-other-failures), [Harness engineering: sub-agents and who talks to whom](./01-what-a-harness-is.md#sub-agents-and-who-talks-to-whom)

A parent coding agent squeezed a 2,800-character user request into one line, "Implement PR task t2...", and handed it to a subagent. The subagent answered that it could not tell what "PR task t2" meant, which the author calls "a perfectly reasonable answer". The request was visible to the parent and never reached the worker. The post tests a fix: a scheduler with no shell or file tools that routes work to threads, reviews their answers, and keeps everything (including the user's own messages) in a shared log that new threads can read.

## Three setups compared

All three used the same model and coding tools in the pi agent harness, with each task in its own container.

| Setup | How it works |
| --- | --- |
| **Single** | One context. Older material is summarised as the window fills |
| **+Subagent** | Single plus a subagent tool (adapted from pi's example extension) |
| **PolyAct** | A scheduler with its own context decides when to open threads, what to ask, and whether to accept answers. All of it goes into a shared log |

```mermaid
flowchart TD
    U[User messages] --> L[(Shared log:<br/>questions, replies, answers,<br/>user messages verbatim)]
    S[Scheduler<br/>no shell or file tools] -->|question + original request| T1[Thread A]
    S -->|question + original request| T2[Thread B]
    T1 -->|answer| S
    T2 -->|answer| S
    S <-->|fresh context each wake| L
    T2 -.->|look up earlier output by reference| L
```

## How PolyAct handles context

- **Four levels per node.** Each node records a question, the work and the answer. Levels run from the full record with tool outputs down to one line in a state table.
- **Fresh context on every wake.** The scheduler rebuilds its context each time from shared state and the events that woke it. Threads keep their own work in full until near the window limit.
- **User messages are protected.** When the log is summarised, recent user messages get up to a fifth of the window verbatim. Earlier instructions can still fall out.
- **Answer review.** The scheduler can inspect the work behind an answer before accepting it. Abandoned results are logged with a reason.
- **Lookup by reference.** A new thread can read earlier output, so a near-complete answer still lets the next thread find the missing detail.

## The worked example: task t2

| Setup | Tests passed on t2 | Tasks solved in the session | Time |
| --- | --- | --- | --- |
| Single | 2/6 | 2/5 | 148 s |
| +Subagent | 2/6 | 3/5 | 264 s |
| PolyAct | 6/6 | 4/5 | 507 s |

Single changed a function signature and checked it compiled but never ran it, and spent one of its ten tool calls searching for a function from another task. In +Subagent, the parent took over after the subagent reported missing requirements, and nobody ran the function. PolyAct's thread got a question naming the requirements **plus** the original user message. All 13 of its tool calls were about t2, and it ran the function on three inputs. The author notes the scheduler also wrote a much better assignment, so the log's own effect cannot be isolated, and that this session was picked as an illustration. Across the SWE-bench Pro sessions, at least 82 of 756 subagent contexts reported missing instructions.

## Benchmark results

Most runs used a 60k-token window. SWE-bench Pro used GPT-6 Luna, and the QnA benchmark (SWE-Atlas Codebase QnA) used GPT-6.1 Sol.

| Setting (tasks sent together) | Tasks | Single | +Subagent | PolyAct |
| --- | --- | --- | --- | --- |
| QnA, 7 sessions | 66 | 13 | 29 | 34 |
| SWE-bench Pro, 5 per session | 240 | 119 | 121 | 207 |
| SWE-bench Pro, 10 per session | 240 | 78 | 89 | 206 |
| QnA, 272k window | 66 | 33 | not run | 35 |

- **Cost:** at ten tasks per session PolyAct cost 6.57 times Single and took 2.38 times as long. Against +Subagent (pooled five- and ten-task sessions) it cost 1.13 times.
- **Big window:** at 272k tokens Single no longer compacted, and PolyAct's 35 against 33 came at 3.13 times the cost, with a confidence interval that included zero.
- **One task at a time:** 40 tasks per session, PolyAct 206 against Single 196, at 2.07 times the cost and 21% of the time (concurrency not controlled). About 60% of a PolyAct thread's task-related input tokens were about the current task, against about 21% for Single.
- **Instruction drift:** three format rules given once per session. Single included the required `Files:` line in 21 of 35 answers in the first half of sessions and 8 of 32 in the second. PolyAct followed all three every time. The scheduler restated the rules in 66 of 73 questions.
- **Mid-session correction:** the user corrected a task's permissions at 3:20. Single got that answer wrong. PolyAct passed the correction on in all seven sessions, ordered work correctly for 41 of 42 dependencies, and solved 49 of 70 tasks against 38 (+Subagent) and 22 (Single), at 1.30 times Single's cost.
- **A negative result:** on Terminal-Bench-Science, PolyAct 18, Single 21, +Subagent 23. Follow-up work was 66% of PolyAct's cost. The author calls it inconclusive.

## Limits the author states

Two models from one provider, one harness, coding tasks only, one run per task. Whole systems were compared, so the log, answer review and thread choice are not separated. The seven dependency sessions were written by the author. The scheduler sent all 72 QnA questions to new threads, which plain code could have done.

## What this means for an FDE

1. **Pass the user's original words to every worker**, not only the parent's paraphrase. A one-line task summary is where requirements get lost.
2. **Restate standing rules in each handoff.** Format and policy rules given once at the start drift in long sessions.
3. **Keep a shared, append-only log** of questions, answers and user messages that workers can read by reference, so a correction made mid-run reaches the thread that needs it.
4. **Review an answer before accepting it**, and log why a result was dropped.
5. **Budget for it.** Better results came at 1.1 to 6.6 times the cost. Use the cheapest structure that passes your evals.
6. **Test the handoff question alone:** could a fresh worker do the job from that question? (The author's closing question.)

**Interview line:** "Most subagent failures I'd expect are context failures, not model failures. I give each worker the original request plus findings so far, restate the rules in every handoff, and keep a shared log so corrections reach the right thread."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Why did the t2 subagent fail? | The parent sent a one-line summary. The full request never reached it |
| What is PolyAct? | A scheduler with no shell or file tools that routes work to threads and keeps a shared log |
| What does the shared log keep verbatim? | Questions, replies, answers and user messages |
| Best gain? | SWE-bench Pro, 10 tasks per session: 206 of 240 against 78 for Single |
| What did it cost? | 6.57 times Single at ten tasks per session. About 1.13 times a plain subagent setup |
| Where did it not help? | Terminal-Bench-Science (18 against 21 for Single), and the 272k-window QnA run was within noise |

## Sources and changes

- **From the article:** everything above unless marked.
- **Added by me:** the diagram, the "What this means for an FDE" section and the interview line. The article ends with steps to install and try the author's CLI. I left those out.

---

[Agents](../README.md) · [Home](../../../README.md)
