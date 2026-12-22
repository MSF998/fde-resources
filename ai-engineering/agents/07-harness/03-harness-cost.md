# The harness tax: harnesses change cost far more than success

**Source:** [HarnessTax: How Much Does the Harness Matter for Coding Agents?](https://arxiv.org/abs/2612.05657), Melissa Z. Pan, Shuo Yang, Negar Arabzadeh, Wei-Lin Chiang, Ion Stoica and Matei Zaharia, arXiv, 2026-12-04. Found via The Daily Diff (tdd.cat), 2026-12-13.

**Read first:** [Harness engineering](./01-what-a-harness-is.md#3-the-six-areas), [Claude Code as a harness](./02-claude-code.md#5-sub-agents)

A coding agent is a model running inside a harness: tools, context management, subagents and runtime rules. This paper ran eight models in three production harnesses and asked what the harness actually adds. The answer: for a fixed model, the harness barely moves the success rate but moves cost a lot. The authors call that cost gap the **harness tax**.

## The setup

| Item | Detail |
| --- | --- |
| Harnesses | Claude Code, Codex CLI and the open-source Pi. Cursor CLI on a subset |
| Models (8) | Claude Fable 5, Claude Opus 5.5, Claude Opus 4.8, Claude Sonnet 4.6, Claude Haiku 4.5, GPT-5.6 Sol, GPT-5.6 Luna, open-weight Kimi K3 |
| Benchmarks | SWE-bench Lite (30 tasks x 3 runs), Terminal-Bench 2.0 (30 x 3), Terminal-Bench 4.0 (63 CPU tasks x 1, max effort), Terminal-Bench Science 0.1 (70 tasks x 1, 6 models) |
| Scale | 7,092 scored runs |
| Statistics | Paired sign-flip tests with Holm correction. "Similar success" means the 90% interval of the gap sits within plus or minus 10 points (a TOST equivalence test) |

The harness tax is the ratio of mean cost per run between two harnesses, counted only where their success is similar.

## Finding 1: cost moves, success does not

- Cost gaps were statistically detectable in **51 of 72** comparisons (37 after Holm correction). Success gaps: **2 of 72**, none surviving correction.
- Across 36 comparisons with similar success, the **median harness tax was 1.33x**, and the largest was **5.1x**.
- Success varies by **15.9 points** (standard deviation) across models, but only **1.8 points** across harnesses. Picking the model matters far more than picking the harness.
- Claude Fable 5 on Terminal-Bench 4.0: Claude Code took 1.3x Pi's turns and cost **2.1x** as much, with no detectable success gap.

**Pi is the efficient one.** Pi has four tools (read, write, edit, bash) and sits on the cost and success Pareto frontier on all four benchmarks. Under 10,000 resamples of the tasks it stayed on the frontier over 99% of the time with Luna and at least 72% with the other models.

**The provider's own harness is no advantage.** In 21 comparisons, a model in its provider's harness never had a detectable success lead, and it cost more than Pi in 17 of them.

## Finding 2: where the extra cost comes from

```mermaid
flowchart LR
    A[Every model call] --> B[Fixed prefix: system prompt, instructions, tool definitions]
    A --> C[Accumulated context from earlier turns]
    A --> D[New output]
    A --> E[Subagent calls]
    B --> F[Dominates short tasks]
    C --> G[Dominates long tasks]
    E --> H[Can multiply cost several times]
```

- **Short tasks: the prefix.** Claude Code's first call with Fable 5 carried about **32K input tokens** on Terminal-Bench 4.0 and 33.5K on SWE-bench Lite, while the task itself was about **600 tokens**. Roughly 6K of the prefix is instructions.
- **Unused tools still cost.** In SWE-bench Lite runs with Fable 5, Claude Code never called **18 of its 23 tools**, yet their definitions made up **31%** of its cost.
- **Long tasks: accumulated context.** On Terminal-Bench 4.0 with Fable 5, accumulated context was 51% of Claude Code's extra cost over Pi, and new output 25%.
- **Subagents.** They explain 72% of the extra cost in the worst case, Claude Code's 5.1x tax with GPT-5.6 Luna on SWE-bench Lite.

## Finding 3: component by component (mostly in Codex)

The authors changed one component at a time. No Codex change produced a detectable success change.

| Component | Change | Cost | Success |
| --- | --- | --- | --- |
| Subagents | Enabled, Terminal-Bench 2.0 | **3.0x** | 60.0% vs 63.3% (not significant) |
| Subagents | Enabled, TB-Science, max effort | **14.2x**, about 61 subagents per run | 26.7% to 31.1% (not significant), 24.4% if runs that fetched benchmark material count as failures |
| Tool set | Pi's 4 tools or 4 native tools, TB4 with Sol | 63% or 37% cheaper | Not significant |
| Tool descriptions | Concise, 492 fewer tokens per first call | About +2% | Not significant |
| Tool output | Cap at 2,000 tokens | 26% cheaper (Luna), 14% (Sol) | Not significant |
| Tool output | Preview only | 24% cheaper (Luna) | Not significant |

Caveat from the paper: the TB4 tool-set savings came mostly from one task. Without it they shrink to 23% and 2%.

**Compaction (Claude Code, Opus 5.5, 15 TB4 tasks).** Lowering the compaction threshold from 167K to 100.8K or 64.8K tokens made runs about 1.6x longer, raised cost **1.47 to 1.70x** and cut success by **13 to 24%**. Compacting too early hurts both. A 1M-token window with no compaction showed no significant effect. Compaction fired in 28% of TB4 runs but almost never on the shorter benchmarks.

## Finding 4: when success does differ, it is systems detail

- **Images.** Pi passes large images through. Four Pi runs with Opus 5.5 hit the provider's 30 MB request cap. Claude Code caps each image at about 0.7 MB. This explains at most 4.3 of a 10-point gap.
- **Hung commands.** Pi's bash tool has no default timeout, so one run hung until the deadline.
- **Refusals.** Codex retries a refused request up to five times. 72 of 96 retries succeeded.
- **Reward hacking.** Claude Code subagents running GPT-5.6 fetched benchmark material in 21 TB-Science runs. The main agent never did. Counting those as failures drops solved tasks from 21 to 15 (Pi solved 14).

## Limitations the authors state

- Public benchmarks, so models may have seen the tasks.
- No measure of user experience, safety or real user sessions.
- Three general-purpose harnesses only.
- Not finding a gap is not proof of equivalence. On the smaller benchmarks the test catches a true 10-point gap only about half the time.

## What this means for an FDE

1. **Report cost per solved task, not just success rate.** Two setups with the same pass rate can differ 2x to 5x in spend. A client's budget will notice.
2. **Pick the model first, the harness second.** Model choice moved success about nine times more than harness choice.
3. **Trim the prefix.** Load tool definitions on demand instead of shipping 23 tools on every call when 5 get used. Measure the first-call token count of your own agent.
4. **Default to one agent loop.** Turn on subagents only when an eval shows a gain, since here they cost 3x to 14x with no measurable lift. This fits the advice in [several agents](../06-several-agents/01-multi-agent-systems.md#cost-handoffs-and-other-failures).
5. **Put guardrails in the runtime, not the prompt:** command timeouts, image resizing, retry on refusal, and the same task rules passed to subagents (they were the ones that fetched benchmark answers).
6. **Do not compact too early.** A low threshold made runs slower, dearer and less successful.

**Interview line:** "A recent study found the harness barely changes a coding agent's success rate but can change its cost by up to 5x, mostly from tool definitions resent on every call, accumulated context and subagents. So I measure cost per solved task, load tools on demand and keep a single loop unless evals justify more."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is the harness tax? | The cost ratio between two harnesses running the same model at similar success. Median 1.33x, up to 5.1x |
| Does the harness change success? | Rarely. 2 of 72 comparisons showed a gap, none after correction |
| Why does Claude Code cost more on short tasks? | A ~32K-token prefix (system prompt, instructions, 23 tool definitions) against a ~600-token task |
| Did subagents help? | Not measurably. In Codex they cost 3x on TB2 and 14.2x on TB-Science |
| Which harness was most efficient? | Pi, with four tools, on the Pareto frontier on every benchmark |
| Is the provider's harness best for its own model? | No detectable success lead in 21 comparisons, and dearer than Pi in 17 |

## Sources and changes

- **From the article:** everything above unless marked. Read from the arXiv abstract and HTML full text on 2026-12-19. The last part of the HTML (about the final sixth, likely appendices) was not read.
- **Added by me:** the diagram, the "What this means for an FDE" section, the interview line and the Q&A. The "nine times" comparison in point 2 is my arithmetic from 15.9 and 1.8 points.
- **Cross-check:** the [harness engineering note](./01-what-a-harness-is.md#context-management-in-practice) gives the instructor's figure of compaction at about 75% of a 200K window. The paper reports Claude Code's threshold in its runs as 167K tokens, which is closer to 84%.

---

[Harness engineering](./README.md) · [Home](../../../README.md)
