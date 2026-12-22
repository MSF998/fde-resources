# Stanford CS 329Z: a study map for engineering AI agents

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Learn these first:** [Prompt optimisation and data flywheels](../prompting/prompt-optimisation-and-data-flywheels.md), [Benchmarks and contamination](../evals/benchmarks-and-contamination.md). The full order is in the [prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note).

**Source:** [CS 329Z: Engineering AI Agents](https://cs329z.stanford.edu/), Stanford University, Fall 2026, taught by Diyi Yang, Michael Ryan and John Yang. Found via The Daily Diff (tdd.cat), 2026-12-16.

**Read first:** [When to use an agent](./02-decide/01-when-to-use-an-agent.md), [Agent loops](./03-loops/01-agent-loops.md)

CS 329Z goes from simple LLM pipelines to compound AI systems to autonomous agents. Students learn to choose and decompose problems, pick components, curate data, build evaluations and weigh design trade-offs. They first build RAG, tool use and agent loops **from scratch**, then study how frameworks like DSPy abstract those patterns. The course page is public and lists every lecture's readings, which makes it a free, well-ordered reading list. This note summarises the syllabus and maps it onto this repo so you can see what is covered and what to study next.

## Course shape

| Item | Detail |
| --- | --- |
| Term | Fall 2026, Mondays and Wednesdays, 10 teaching weeks plus finals (schedule marked tentative) |
| Work | Two applied homeworks (HW1, HW2, starter repos on GitHub) and a quarter-long project with a proposal, midpoint demo, a 10 to 15 minute paper video, peer reviews, a final demo day and a final report |
| Tools named | DSPy, LangGraph, Temporal, mini-SWE-agent, OpenHands, Pi, MCP, observability tooling |
| Guests | Terminal-Bench (Ryan Marten, Alex Shaw, Laude Institute), Andrew Ng (fireside chat), SWE-bench (Carlos Jimenez, Alexander Wettig, Anthropic) |
| Not on the page | Prerequisites and grading weights (they point to a separate logistics page) |

## The syllabus, mapped to this repo

The page lists two or three core readings per lecture. "In the repo" points to the closest existing note. "None" means the repo has no note on it yet.

| Week | Lecture | Core readings | In the repo |
| --- | --- | --- | --- |
| 1 | Foundations: what are agentic systems? | Zaharia et al., The Shift from Models to Compound AI Systems (BAIR, 2024); Weng, LLM Powered Autonomous Agents (2023); Kapoor et al., AI Agents That Matter (2025) | [What an agent is](./01-what-an-agent-is/01-what-is-an-agent.md) |
| 2 | LLMs for builders | Attention Is All You Need (2017); Transformers are RNNs (2020); Anthropic, Effective Context Engineering for AI Agents (2025) | [Transformers](../foundations/transformers.md) |
| 2 | RAG | Lewis et al., RAG (2020); Dense Passage Retrieval (2020); ColBERT (2020) | [RAG notes](../rag/notes.md), [retrieval](../rag/retrieval.md) |
| 3 | Tool use and function calling | Toolformer (2023); Gorilla (2024); MCP specification 2025-06-18 | [MCP notes](../tools-and-mcp/model-context-protocol/notes.md) |
| 3 | Frameworks and orchestration | DSPy (2024); LangGraph overview; HarnessTax (2026) | [Choosing a framework](../frameworks/choosing-a-framework.md). DSPy: none |
| 4 | Design patterns and scaffolds | ReAct (2023); Anthropic, Building Effective AI Agents (2024); LangChain, Context Engineering (2025). Extra: Reflexion, Executable Code Actions | [Agent loops](./03-loops/01-agent-loops.md), [when to use an agent](./02-decide/01-when-to-use-an-agent.md) |
| 4 | Memory | Cognitive Architectures for Language Agents (2024); MemGPT (2023); Generative Agents (2023) | [Agent memory](./05-memory/01-agent-memory.md) |
| 5 | Multi-agent systems | AutoGen (2024); Why Do Multi-Agent LLM Systems Fail? (MAST, 2025); Towards a Science of Scaling Agent Systems (2025) | [Several agents](./06-several-agents/01-multi-agent-systems.md) |
| 5 | Optimization | GEPA (2026); optimizing instructions and demonstrations for multi-stage LM programs (2024); DeepSeekMath (2024) | None |
| 6 | Guest: Terminal-Bench | Terminal-Bench paper (2026) and project site | None |
| 6 | Data for agentic systems | Shankar, Data Flywheels for LLM Applications (2024) | None |
| 7 | Data selection and quality | SWE-smith (2025); Who Validates the Validators? (2024). Extra: LIMA | [Evals](../evals/evals.md) (in part) |
| 7 | Evaluation and benchmark design | Best Practices for Building Rigorous Agentic Benchmarks (2025). Extra: tinyBenchmarks | [RAG and agent evals](../evals/rag-and-agent-evals.md) |
| 8 | LLM-as-judge and eval infrastructure | Anthropic, Demystifying Evals for AI Agents (2026); Judging LLM-as-a-Judge (2023); AutoMetrics (2026) | [Evals](../evals/evals.md), [LangSmith evals](../evals/langsmith-evals.md) |
| 9 | Guest: SWE-bench | SWE-bench (2024) | None |
| 9 | Safety and guardrails | PrivacyLens (2024); privacy risks in agents via simulation (2025); agentic LLMs as deanonymizers (2026). Extra: OpenAI on prompt injection | [Adversarial testing](../evals/adversarial-testing.md) |
| 11 | Coding and software agents | SWE-agent (2024); OpenHands (2025). Extra: Claude Code best practices; Effective Harnesses for Long-Running Agents | [Claude Code as a harness](./07-harness/02-claude-code.md) |
| 11 | Proactive agents | Creating General User Models from Computer Use (2025). Extra: next-action predictors, OpenClaw | None |
| Finals | Open problems and final demos | | |

Week 10 has no class (Thanksgiving). Week 8 also has the Andrew Ng fireside chat, with no readings.

```mermaid
flowchart LR
    A[Foundations and LLMs] --> B[Build blocks from scratch: RAG, tools, loops]
    B --> C[Frameworks: DSPy, LangGraph]
    C --> D[Patterns, memory, multi-agent]
    D --> E[Optimization and data]
    E --> F[Evaluation and benchmarks]
    F --> G[Safety]
    G --> H[Coding and proactive agents]
```

## What to study from it

The repo already covers the build blocks (RAG, tools, loops, memory, several agents) and the basics of evals. The course adds four areas the repo is thin on. In order of value for an FDE:

1. **Evaluation and benchmark design (weeks 7 and 8).** Start with Anthropic's Demystifying Evals for AI Agents and Who Validates the Validators?. Client work lives or dies on a trustworthy eval set and a judge you have checked against humans.
2. **Data flywheels (week 6).** Shankar's post on turning production traces into better data. This is how a deployed agent improves after go-live.
3. **Prompt and program optimization with DSPy and GEPA (weeks 3 and 5).** The repo has no DSPy note. Optimizing prompts against an eval instead of by hand is a strong interview topic.
4. **Agent privacy and safety (week 9).** PrivacyLens and the prompt-injection reading. Clients in regulated domains will ask how the agent avoids leaking data.

Second tier: the Terminal-Bench and SWE-bench papers (how coding benchmarks are built), SWE-agent's agent-computer interface idea, and HarnessTax (a separate note in this batch covers it).

**A practical plan:** read one core paper per weekday in the table order, skipping rows marked with a repo note you already know well, and write a short note for each "None" row. The course's own structure (build it from scratch, then use a framework) also suits a portfolio project.

## What this means for an FDE

1. **Use the course as a checklist for interviews.** Each lecture title is a question you could be asked. Be able to say one thing from one paper per row.
2. **Build from scratch once, then use a framework,** as the course does. Being able to explain what LangGraph or DSPy does for you is worth more than knowing its API.
3. **Lead with evaluation.** Three of the course's lectures and both guest talks are about measuring agents. Client trust comes from numbers.
4. **Treat data as part of the system,** not something that comes later. Plan how production traces feed back into eval and training data.

**Interview line:** "I follow a structure like Stanford's CS 329Z: build RAG, tools and the agent loop from scratch, then use frameworks like LangGraph or DSPy, and put most of the effort into evaluation, data and safety, because that is what makes an agent trustworthy at a client."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is CS 329Z about? | Engineering AI agents, from simple LLM pipelines to compound systems to autonomous agents |
| How is it taught? | Build core components from scratch first, then see how frameworks like DSPy abstract them |
| What is the assessed work? | Two applied homeworks and a quarter-long project with demos, a paper video and peer reviews |
| Which areas does the repo lack? | DSPy and prompt optimization, data flywheels, benchmark design, agent privacy, proactive agents |
| Which readings first? | Demystifying Evals for AI Agents, Who Validates the Validators?, Data Flywheels, then DSPy and GEPA |

## Sources and changes

- **From the course page:** the course description, schedule, readings, guests, tools and deadlines. Read on 2026-12-19. Paper titles are shortened in places.
- **Added by me:** the "In the repo" column, the "What to study from it" priorities and plan, the diagram, the "What this means for an FDE" section, the interview line and the Q&A. The ranking is my judgement for FDE work, not the course's.

---

[Agents](./README.md) · [Home](../../README.md)
