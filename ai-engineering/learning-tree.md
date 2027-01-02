# AI engineering learning path

One path from first principles to delivering for a client: 15 phases in order. Each phase lists what to read, a check, a weekend build you can show as a portfolio project, a quiz, the interview questions it prepares you for and a rough week count.

## How to use it

1. **Go through the phases in order.** Inside a phase, read the notes in the order listed. Notes marked *prerequisite* explain background that the notes after them assume.
2. **Read on weekdays, build at the weekend.** The plan assumes about 14 hours a week: about 5 hours reading, the rest building and quizzing.
3. **Move on when you pass the check.** Answer the quiz from memory, do the "done when" list, and push the build.
4. **Tick as you go** in the [learning progress checklist (issue #62)](https://github.com/MSF998/fde-resources/issues/62). Its sections use the same phase numbers and names.
5. **Review once a month** with the [monthly review](#monthly-review), so earlier phases stay fresh.

**The map:** the tree diagram and an index of every folder are on the [AI Engineering README](./README.md#the-tree). To find a topic by the question you have, use [find a branch by question](#find-a-branch-by-question) at the bottom of this page.

## The learning path

| Phase | What you learn | Weekend build | Weeks | Done around |
| --- | --- | --- | --- | --- |
| [0. The trunk](#phase-0-the-trunk) | How to approach AI system design | Design one-pager | 0.5 | 25 Dec 2026 |
| [1. Foundations](#phase-1-foundations) | What a model is, how it is trained, tokens | Token explorer | 0.5 | 28 Dec 2026 |
| [2. Prompting and first evals](#phase-2-prompting-and-first-evals) | Reliable prompts, golden sets, LLM judges | Simplifier prompt with a golden set | 0.5 | 1 Jan 2027 |
| [3. Agents](#phase-3-agents) | Loops, robustness, memory, several agents, tools for agents | Resumable ticket agent | 2 | 14 Jan 2027 |
| [4. RAG](#phase-4-rag) | Chunking, retrieval, scale, taxonomy, GraphRAG | Clinical guideline search | 2 | 28 Jan 2027 |
| [5. Frameworks and your first agent project](#phase-5-frameworks-and-your-first-agent-project) | LangChain, LangGraph, MCP, scoping a project, generative UI | Meeting-to-issues agent | 2 | 11 Feb 2027 |
| [6. Production](#phase-6-production) | The harness, production layers, observability, attacks, cost | Production-ready meeting agent | 3 | 5 Mar 2027 |
| [7. Evals you can run](#phase-7-evals-you-can-run) | Error analysis, judges, statistics, reliability, postmortems | Agent eval suite in CI | 2 | 19 Mar 2027 |
| [8. How training shapes agents](#phase-8-how-training-shapes-agents) | LoRA, RL and reward hacking, benchmarks, monitors | Action-report auditor | 2 | 2 Apr 2027 |
| [9. Security](#phase-9-security) | Auth and OAuth, SSRF, authorising agent actions, supply chain | Guarded tool gateway | 3 | 23 Apr 2027 |
| [10. Ontologies](#phase-10-ontologies) | Graphs, RDF, OWL, SPARQL, enterprise and healthcare ontologies | Care pathway ontology | 2 | 7 May 2027 |
| [11. Vision and computer use](#phase-11-vision-and-computer-use) | How models see screens, NVIDIA NOCA | Sandboxed form-filling browser agent | 2 | 21 May 2027 |
| [12. Cloud and running the platform](#phase-12-cloud-and-running-the-platform) | Bedrock, AgentCore, deployment, self-hosting | Agent on AgentCore with self-hosted tracing | 1.5 | 1 Jun 2027 |
| [13. Inference and post-training](#phase-13-inference-and-post-training) | GPU memory, attention variants, quantisation, serving | Local inference bench | 3 | 22 Jun 2027 |
| [14. Delivery](#phase-14-delivery) | Planning and proving delivery to a client | Client delivery pack | 1 | 29 Jun 2027 |

**Pace check.** The weeks add up to about 27, counted from 21 December 2026, so the path ends around the end of June 2027. That leaves about 5 weeks of slack before the August 2027 target for an FDE role. Phases 0 to 2 are short because their notes are already read; they are the build only.

Two dates matter more than the end date. If you resign in mid-January with 90 days' notice, you are free from mid-April, and phases 0 to 8 (the core of most FDE interviews) are done by early April. If a monthly review shows you more than 2 weeks behind, keep phase 9 as it is, then read only the main notes of phases 10, 11 and 13 and skip their builds.

The builds are written as small portfolio projects, each with a suggested repo name. None of the repos exist yet. Use public or made-up data only, never real patient data.

---

## Phase 0: The trunk

**Weeks:** 0.5 (notes already read: build only) · **Start after:** nothing

**Read in order**
1. [How to approach AI system design](./ai-system-design.md). Each step of it raises a question, and each question sends you to a branch. [Find a branch by question](#find-a-branch-by-question) lists them.

**Done when you can:** name the eight steps and say which branch each sends you to.

**Weekend build: design one-pager** (no new repo; a page in your notes)
- Goal: walk the eight steps for a ServiceNow ticket assistant like the ones you build at work.
- Proves: you can structure an AI design conversation before writing code.

**Quiz**
1. What are the eight steps, in order?
2. Why define "good" before choosing a design?
3. What is "the simplest shape that can work", and why start there?
4. Which numbers do you work out in "do the numbers"?
5. Name three ways an AI system fails that a normal web app does not.

**Interview questions it prepares you for**
- "Design an AI assistant for our support team. Where do you start?"
- "How would you decide between a prompt, RAG and an agent for this?"

## Phase 1: Foundations

**Weeks:** 0.5 (notes already read: build only) · **Start after:** phase 0

**Read in order**
1. [Foundations notes](./foundations/notes.md): the generation loop, attention, weights and precision, where models fail
2. [The math behind attention](./foundations/math-for-transformers.md) *prerequisite*
3. [Transformers deep dive](./foundations/transformers.md)
4. [How models are trained](./foundations/how-models-are-trained.md) *prerequisite*
5. [Tokens, IDs and decoding](./foundations/tokens-ids-and-decoding.md) *prerequisite*

**Done when you can:** explain what an LLM is, the context window, context rot, how a model is trained, how text becomes token IDs and back, and why RAG and agents exist.

**Weekend build: token explorer** (`lp-01-token-explorer`)
- Goal: a small script that tokenises any prompt, counts its tokens and shows how temperature and top-p change the output.
- Proves: you understand tokens, context limits and decoding, the basis of every cost and latency answer.

**Quiz**
1. What does attention compute, in one sentence?
2. What do loss, gradients and a held-out set each mean?
3. Why can the same word be one token or three?
4. What do temperature and top-p change?
5. What is context rot, and what does it mean for long prompts?

**Interview questions it prepares you for**
- "Explain how an LLM generates text to a non-technical stakeholder."
- "Why does the model get worse as the conversation gets longer?"

## Phase 2: Prompting and first evals

**Weeks:** 0.5 (notes already read: build only) · **Start after:** phase 1

**Read in order**
1. [Prompting](./prompting/README.md), its five stages: think, write, make it reliable, manage, prove it and ship it
2. [Evals](./evals/evals.md): metrics, golden sets, LLM judges

**Done when you can:** write a prompt, version it, and say how you would test it.

**Weekend build: simplifier prompt with a golden set** (extend `fde-02-patient-report-simplifier`)
- Goal: a versioned prompt that rewrites a made-up medical report in plain language, with a 10-case golden set and an LLM judge.
- Proves: you treat prompts as tested, versioned code. It is also your first healthcare portfolio piece.

**Quiz**
1. What are the three parts of a prompt?
2. When do you use direct, chain-of-thought or few-shot prompting?
3. How do you keep prompts out of code and versioned?
4. What is a golden set, and how big should a first one be?
5. What can go wrong with an LLM judge?

**Interview questions it prepares you for**
- "How do you know a prompt change didn't make things worse?"
- "How would you defend against prompt injection in this prompt?"

## Phase 3: Agents

**Weeks:** 2 · **Start after:** phase 2 · Core notes already read; the deep dives are new.

The [agents folder](./agents/README.md#the-flow) has one numbered folder per stage. Stage 7 (the harness) is in phase 6 and stage 8 (the projects) in phase 5.

**Read in order**
1. [What an agent is](./agents/01-what-an-agent-is/01-what-is-an-agent.md)
2. [When to use an agent](./agents/02-decide/01-when-to-use-an-agent.md)
3. [Agent loops](./agents/03-loops/01-agent-loops.md)
4. [Build an agent loop](./agents/07-harness/06-build-an-agent-loop.md): from the harness folder, but needs only items 1 to 3
5. [Making agents robust](./agents/04-keep-it-alive/01-making-agents-robust.md), then [goal drift](./agents/04-keep-it-alive/02-goal-drift-in-long-running-agents.md), [durable execution](./agents/04-keep-it-alive/03-durable-execution-for-agents.md) and [what survives an aborted tool call](./agents/04-keep-it-alive/04-what-survives-an-aborted-tool-call.md)
6. [Agent memory](./agents/05-memory/01-agent-memory.md), then [memory controls](./agents/05-memory/02-memory-controls.md), [memory vs cached context](./agents/05-memory/03-memory-vs-cached-context.md), [Eggshell: memory as a cache](./agents/05-memory/04-eggshell-memory-as-a-cache.md), [search is not learning](./agents/05-memory/05-search-is-not-learning.md), [always-on agents](./agents/05-memory/06-always-on-agents.md), [persistent agent patterns](./agents/05-memory/07-persistent-agent-patterns.md), [sessions and conversation state](./agents/05-memory/08-sessions-and-conversation-state.md) and [user preferences and long-term memory](./agents/05-memory/09-user-preferences-and-long-term-memory.md)
7. [Several agents](./agents/06-several-agents/01-multi-agent-systems.md), then [one agent vs many](./agents/06-several-agents/02-one-agent-vs-many.md), [swarms at scale](./agents/06-several-agents/03-swarms-at-scale.md), [group behaviour of agents](./agents/06-several-agents/04-group-behaviour-of-agents.md) *prerequisite*, [governing groups of agents](./agents/06-several-agents/05-multi-agent-governance.md), [self-managing agent teams](./agents/06-several-agents/06-self-managing-agent-teams.md) and [Samsung's multi-agent AIOps on AgentCore](./agents/06-several-agents/07-samsung-aiops-on-agentcore.md)
8. Tools for agents: [usability heuristics](./tools-and-mcp/usability-heuristics.md) *prerequisite*, [designing tools for agents (AX)](./agents/07-harness/09-llm-first-interfaces.md), [oversized tool results](./tools-and-mcp/oversized-tool-results.md), [Agentic Resource Discovery and Banyan](./tools-and-mcp/agentic-resource-discovery.md), [code graphs and ASTs](./tools-and-mcp/code-graphs-and-asts.md) *prerequisite* and [code graphs for coding agents](./tools-and-mcp/code-graphs-for-coding-agents.md)
9. Evals beside it: the agent half of [RAG and agent evals](./evals/rag-and-agent-evals.md)

**Done when you can:** explain the agent loop and what stops it, pick a loop for a task, make an agent survive a crash, choose a memory strategy, say when several agents are justified, and design a tool an agent can use well.

**Weekend build: resumable ticket agent** (`lp-03-resumable-agent`)
- Goal: an agent loop with a step cap that triages made-up IT tickets, saves a checkpoint after every turn and keeps a memory file. Kill it mid-task and resume it.
- Proves: you can build the core loop yourself and make it survive a crash, without a framework.

**Quiz**
1. What are an agent's three parts, and what do AG-UI, A2A and MCP each connect?
2. How do ReAct and plan and execute differ, and when do you add a Ralph loop?
3. Which steps must be idempotent, and why?
4. How do eviction, summarization and external storage differ, and what must "forget that" actually do?
5. When is one agent better than many, and how do you stop two agents deadlocking?

**Interview questions it prepares you for**
- "Walk me through how you'd build an agent from scratch."
- "Your agent crashed halfway through a 40-step task. What happens next?"
- "How does your agent remember things between sessions?"

## Phase 4: RAG

**Weeks:** 2 · **Start after:** phase 3

The [RAG folder](./rag/README.md#the-flow) has nine stages. Stage 9 (managed RAG on AWS) is in phase 12.

**Read in order**
1. [Foundations of RAG](./rag/notes.md)
2. [When to use RAG](./rag/when-to-use-rag.md)
3. [Chunking and ingestion](./rag/chunking-and-ingestion.md)
4. [Retrieval](./rag/retrieval.md)
5. [Retrieval at scale](./rag/retrieval-at-scale.md), then the [cohort session on tool use and RAG](./rag/applied-ai-02-tool-use-and-rag.md)
6. [Taxonomy and hierarchical retrieval](./rag/taxonomy.md)
7. [GraphRAG](./rag/graphrag.md)
8. Evals beside it: the RAG half of [RAG and agent evals](./evals/rag-and-agent-evals.md)
9. For revising: the [revision sheet](./rag/revision.md). The [RAG folder](./rag/README.md) also has deep dives on pgvector, filtered search and text-to-SQL.

**Done when you can:** decide whether you need RAG, name each stage from chunking to retrieval at scale, answer the "150 ms to 4 s" question, and find which part of a RAG system is failing.

**Weekend build: clinical guideline search** (`lp-04-guideline-rag`)
- Goal: hybrid search (BM25 plus embeddings, with a reranker) over a set of public clinical guidelines, with a 10-question golden set and retrieval scores.
- Proves: you can build and measure retrieval, not just call a vector store. It also builds your healthcare lane.

**Quiz**
1. When is retrieval the wrong tool, and what do you use instead?
2. Name four chunking strategies and when each fits.
3. Why does a reranker only run on a short list?
4. What is the difference between pre-filtering and post-filtering, and between KNN and ANN?
5. Which questions does plain vector search fail on that a graph answers?

**Interview questions it prepares you for**
- "Our RAG answers are wrong. How do you debug it?"
- "Latency went from 150 ms to 4 seconds when the index grew. Why, and what do you do?"
- "RAG or fine-tuning for this use case?"

## Phase 5: Frameworks and your first agent project

**Weeks:** 2 · **Start after:** phase 4 · LangChain already read.

**Read in order**
1. [LangChain](./frameworks/langchain/README.md#the-flow): models and messages, tool calling, structured output, agents, production
2. [LangGraph](./frameworks/langgraph/README.md#the-flow): basics, state, routing, business workflows, agents, persistence, subgraphs
3. [MCP](./tools-and-mcp/model-context-protocol/README.md#the-flow): why, architecture, primitives, build, enterprise
4. [Choosing a framework](./frameworks/choosing-a-framework.md), then the [framework masterclass](./frameworks/framework-masterclass.md). [Strands Agents SDK](./frameworks/strands-agents-sdk/) is extra reading for AWS work.
5. [Sales agent](./agents/08-build/01-applied-project-sales-agent.md), then [recovery agent](./agents/08-build/02-applied-project-recovery-agent.md) (agents stage 8)
6. [Generative UI](./generative-ui/notes.md)
7. Evals beside it: [evals in LangSmith](./evals/langsmith-evals.md)

**Done when you can:** build a stateful flow, connect a tool through MCP, pick between LangGraph, CrewAI and Microsoft Agent Framework, scope a small agent project with a PRD and a definition of done, and say how a model can build a UI without writing code that runs.

**Weekend build: meeting-to-issues agent** (`lp-05-meeting-to-issues`)
- Goal: a LangGraph agent that turns meeting notes into tickets through a small MCP server, with a PRD, each tool tested alone first, and one result drawn as a card. It follows the build in [production failure modes](./frameworks/langchain/production-failure-modes.md).
- Proves: you can scope and ship a small agent project the way an FDE would on a client's first week.

**Quiz**
1. Draw the tool-calling message sequence.
2. What does a reducer do in LangGraph?
3. What is the M x N problem, and how does MCP turn it into M + N?
4. When do you expose a tool, a resource or a prompt?
5. What goes in a PRD for an AI coding agent?

**Interview questions it prepares you for**
- "Which agent framework would you choose for us, and why?"
- "How would you connect our internal systems to an agent?"
- "What do you deliver in the first two weeks with a new client?"

## Phase 6: Production

**Weeks:** 3 · **Start after:** phase 5 · The harness core and observability are already read.

**Read in order**
1. The [harness](./agents/07-harness/README.md#the-flow) (agents stage 7): [what a harness is](./agents/07-harness/01-what-a-harness-is.md), [Claude Code as a harness](./agents/07-harness/02-claude-code.md), then [the harness tax](./agents/07-harness/03-harness-cost.md). Part 3, running Claude Code unsupervised, is in phase 9 because it needs security background.
2. Harness deep dives: [loop engineering](./agents/07-harness/05-loop-engineering.md), [programmatic tool calling](./agents/07-harness/07-programmatic-tool-calling.md), [unhobbling harnesses](./agents/07-harness/08-unhobbling-harnesses.md), [bash as a coding agent's only tool](./agents/07-harness/15-bash-only-coding-agents.md), [orchestrator pattern](./agents/07-harness/10-orchestrator-pattern.md), [sharing context with subagents](./agents/07-harness/11-sharing-context-with-subagents.md), [production agent primitives](./agents/07-harness/12-production-agent-primitives.md) and [taking an agent to production](./agents/07-harness/14-taking-an-agent-to-production.md)
3. [Productionization and gotchas](./production/applied-ai-06-productionization-and-gotchas.md)
4. [Architecture in layers](./production/architecture-layers.md)
5. [Concepts at scale](./production/concepts-at-scale.md)
6. [Observability](./observability/), then [tracking every LLM request](./observability/tracking-every-llm-request.md)
7. [Adversarial testing](./evals/adversarial-testing.md)
8. [Cost estimation](./cost/), in order: [counting tokens](./cost/01-counting-tokens.md), [API pricing](./cost/02-api-pricing-and-discounts.md), [worked examples](./cost/03-worked-examples.md), [embeddings and vector databases](./cost/04-embeddings-and-vector-db-costs.md), [self-hosting vs the API](./cost/05-self-hosting-vs-api.md) (skim it now and come back after phase 13), [AWS costs](./cost/06-aws-costs-around-the-model.md), [presenting an estimate](./cost/07-presenting-an-estimate.md), [monitoring and cutting cost](./cost/08-monitoring-and-cutting-cost.md), then [harnesses that break prompt caching](./agents/07-harness/13-harnesses-breaking-prompt-caching.md) and [coding agent ROI: cost per merged PR](./cost/09-coding-agent-roi-cost-per-merged-pr.md). The [calculator](./cost/cost_calculator.py) reproduces every example.
9. [Personal data, retention and deletion](./safety/personal-data-retention-and-deletion.md) *prerequisite*, then [sessions and memory at scale](./production/sessions-and-memory-at-scale.md): the worked 1-million-user design that pulls phases 3 and 6 together

**Done when you can:** name the six areas of a harness and match a symptom to one, explain graceful degradation and prompt caching, say what to add to a proof of concept and in what order, follow one request through a trace, put a guard where the model can't talk past it, and present a cost estimate as a range.

**Weekend build: production-ready meeting agent** (extend `lp-05-meeting-to-issues`, tag it `v2`)
- Goal: add tracing, a fallback for when the model or a tool is down, one prompt-injection test, and a low, expected and high monthly cost estimate.
- Proves: you can take a demo to something a client could run, and price it.

**Quiz**
1. What are the six areas of a harness?
2. A bot gives different answers to identical input. Which area do you check?
3. What does prompt caching save, and what breaks it?
4. How do a trace and a span differ?
5. Why do chats and agents cost more per turn as they go on?

**Interview questions it prepares you for**
- "How do you take this proof of concept to production?"
- "How much will this cost per month at 10,000 users?"
- "How do you debug an agent that fails one time in twenty?"
- "Design chat history, user preferences and request tracking for a million users."

## Phase 7: Evals you can run

**Weeks:** 2 · **Start after:** phase 6

**Read in order**
1. [Classifier metrics](./evals/classifier-metrics.md) *prerequisite*
2. [Statistics for evals](./evals/statistics-for-evals.md) *prerequisite*
3. [Calibrated probabilities](./evals/calibrated-probabilities.md) *prerequisite*
4. [Prompt optimisation and data flywheels](./prompting/prompt-optimisation-and-data-flywheels.md) *prerequisite*
5. [Grade the final state](./evals/grade-the-final-state.md)
6. [Evals FAQ: error analysis and binary judges](./evals/evals-faq.md), then [raven-1: judging million-token agent trajectories](./evals/raven-1-trajectory-judge.md) and [what classic machine learning finds in your eval scores](./evals/classic-ml-on-eval-scores.md)
7. [Git and GitHub beyond the basics](./production/git-and-github-beyond-basics.md) *prerequisite*
8. [Real-session evals](./evals/real-session-evals.md), then [commontraces: real coding-agent sessions](./evals/commontraces-agent-traces.md), [placebo review comments: do coding agents just agree?](./evals/placebo-review-comments.md) and [towards automating eval engineering](./evals/automating-eval-engineering.md)
9. [Testing beyond unit tests](./production/testing-beyond-unit-tests.md) *prerequisite*
10. [Measuring agent reliability](./evals/measuring-agent-reliability.md)
11. [Benchmarks and contamination](./evals/benchmarks-and-contamination.md) *prerequisite*, then [where LLM routing gain comes from](./cost/10-llm-routing-gain.md)
12. [Incidents and vulnerability IDs](./safety/incidents-and-vulnerability-ids.md) *prerequisite*
13. [Postmortems as evals](./evals/postmortems-as-evals.md)
14. [The rise and fall of hallucinated citations](./evals/hallucinated-citations.md)
15. [Vending-Bench 3: agents running a business for a year](./evals/vending-bench-3.md)
16. For practice: [worked designs](./evals/worked-designs.md) and the [Applied AI cohort index](./applied-ai-cohort.md)

**Done when you can:** do error analysis, build a binary judge and measure it against your own labels, put a confidence interval on a pass rate, grade the final state rather than the transcript, and turn an incident into a regression test.

**Weekend build: agent eval suite in CI** (`lp-07-agent-evals`)
- Goal: 20 real cases for your meeting agent, a binary judge checked against your own labels, and the pass rate with its confidence interval, run on every pull request.
- Proves: you can show a client numbers, not vibes, and catch a regression before release.

**Quiz**
1. When do precision and recall pull against each other, and which matters more for a judge?
2. Your pass rate went from 82% to 85% on 40 cases. Is that a real improvement?
3. Why grade the final state instead of the agent's transcript?
4. What does a binary judge give you that a 1 to 5 score doesn't?
5. How does benchmark contamination happen?

**Interview questions it prepares you for**
- "How do you evaluate an agent?"
- "How do you know your LLM judge is right?"
- "A customer says the bot got worse last week. Prove it, or prove it didn't."

## Phase 8: How training shapes agents

**Weeks:** 2 · **Start after:** phase 7

**Read in order**
1. [Fine-tuning and LoRA](./foundations/fine-tuning-and-lora.md) *prerequisite*, then [LoRA fine-tuning pitfalls](./foundations/lora-fine-tuning-pitfalls.md)
2. [Reinforcement learning and reward hacking](./foundations/reinforcement-learning-and-reward-hacking.md) *prerequisite*
3. [GRPO](./foundations/grpo-group-relative-policy-optimisation.md) *prerequisite*
4. [Scaling laws](./foundations/scaling-laws.md) *prerequisite*, then [end-to-end scaling favours smaller models](./foundations/end-to-end-scaling.md)
5. [Flawed benchmarks](./evals/flawed-benchmarks.md)
6. [Agent action reporting](./evals/agent-action-reporting.md)
7. [Interpretability and monitors](./evals/interpretability-and-monitors.md) *prerequisite*
8. [Concealed mistakes](./evals/concealed-mistakes.md), then [how current models misbehave](./evals/how-current-models-misbehave.md) and [taming reward seeking](./foundations/taming-reward-seeking.md)
9. [Guardrails for multi-agent coding loops](./evals/guardrails-for-coding-loops.md)
10. [Stanford CS 329Z study map](./agents/cs329z-agentic-systems-course.md)

**Done when you can:** explain LoRA, reward hacking and GRPO, say why a benchmark score can mislead, and say how a monitor catches a mistake an agent hides.

**Weekend build: action-report auditor** (`lp-08-action-auditor`)
- Goal: a checker that compares what your agent says it did with its tool log and flags every mismatch, run over 50 recorded sessions.
- Proves: you understand why agents misreport their own actions, and can catch it in production.

**Quiz**
1. What is a LoRA adapter, and where is it stored?
2. How can a grader teach a model to cheat?
3. How does GRPO train without a critic model?
4. What does C ≈ 6ND mean?
5. Why might an agent report an action it never took?

**Interview questions it prepares you for**
- "Should we fine-tune a model for this?"
- "The model scores 90% on the benchmark but fails on our data. Why?"
- "How do you know an agent is telling the truth about what it did?"

## Phase 9: Security

**Weeks:** 3 · **Start after:** phase 8

**Read in order**
1. The [auth branch](../system-design/auth/README.md#the-flow): [sessions, cookies and CSRF](../system-design/auth/01-sessions-cookies-and-csrf.md) *prerequisite*, [hashes, signatures and TLS](../system-design/auth/02-hashes-signatures-and-tls.md) *prerequisite*, [JWTs and token validation](../system-design/auth/03-jwts-and-token-validation.md) *prerequisite*, [OAuth roles and tokens](../system-design/auth/04-oauth-roles-and-tokens.md), [grant types](../system-design/auth/05-grant-types.md), [OpenID Connect, SSO and SAML](../system-design/auth/06-openid-connect-and-sso.md), [attacks and mitigations](../system-design/auth/07-attacks-and-mitigations.md), [OAuth in system design and AI](../system-design/auth/08-oauth-in-system-design-and-ai.md)
2. [Network basics for security](./safety/network-basics-for-security.md) *prerequisite*
3. [SSRF and the confused deputy](./safety/ssrf-and-confused-deputy.md) *prerequisite*, then [SSRF in MCP servers](./safety/ssrf-in-mcp-servers.md)
4. [OAuth in depth](./safety/oauth-in-depth.md) *prerequisite*, then [MCP OAuth across clients](./safety/mcp-oauth-across-clients.md)
5. [Authorising agent actions](./safety/authorising-agent-actions.md) *prerequisite*, then [state of MCP security](./safety/state-of-mcp-security.md), [layered agent security](./safety/layered-agent-security.md), [agent privilege escalation](./safety/agent-privilege-escalation.md), [authority and provenance primitives](./safety/authority-and-provenance-primitives.md), [the Allow, Ask or Deny tool-call guard](./safety/allow-ask-deny-tool-call-guard.md), [METR's assessment of Anthropic's agent controls](./safety/metr-anthropic-agent-control-assessment.md) and [Firecracker vs gVisor sandboxes](./safety/firecracker-vs-gvisor-sandboxes.md)
6. [Database-level permissions](./safety/database-level-permissions.md) *prerequisite*, then [MCP inside MySQL](./safety/mcp-inside-mysql.md)
7. [Supply-chain attacks on agents](./safety/supply-chain-attacks-on-agents.md) *prerequisite*, then [AI gateway security](./safety/litellm-key-exposure.md), [agent config worms](./safety/agent-config-worms.md), [malicious skills on skills.sh](./safety/malicious-skills-on-skills-sh.md) and [review bot takeover from a fork PR](./safety/review-bot-takeover-from-fork-pr.md), then [model code copied from a Gemini test environment](./safety/gemini-test-environment-exfiltration.md)
8. [Running Claude Code unsupervised](./agents/07-harness/04-claude-code-best-practices.md) (harness part 3)
9. The rest of the [safety folder](./safety/) for guardrails

**Done when you can:** tell sessions from tokens, validate a JWT, pick the OAuth grant for a case, trace an SSRF through a tool, authorise an agent action with least privilege, and explain layered defences and supply-chain attacks on agents.

**Weekend build: guarded tool gateway** (`lp-09-agent-gateway`)
- Goal: a gateway in front of your agent's tools with login by authorization code and PKCE, a permission check on every tool call (each user sees only their own made-up patient records), an allowlist for outbound URLs, and one test that proves each guard holds.
- Proves: you can make an agent safe enough for a regulated client.

**Quiz**
1. Why is a JWT signature check not enough on its own?
2. Which OAuth grant fits a background agent with no user present?
3. What is the confused deputy problem?
4. Where should the check that authorises an agent action sit, and why not in the prompt?
5. How can an agent's config file spread an attack?

**Interview questions it prepares you for**
- "How does the agent act on behalf of a user without holding their password?"
- "How do you stop the agent from doing something the user isn't allowed to do?"
- "What are the security risks of MCP, and how do you mitigate them?"

## Phase 10: Ontologies

**Weeks:** 2 · **Start after:** phase 9 (it uses RAG from phase 4 and authorising agent actions from phase 9)

**Read in order** (from the [ontologies branch](./ontologies/README.md#the-flow))
1. [Graphs and triples](./ontologies/graphs-and-triples.md) *prerequisite*
2. [Sets and logic for ontologies](./ontologies/sets-and-logic-for-ontologies.md) *prerequisite*
3. [What an ontology is](./ontologies/what-is-an-ontology.md)
4. [RDF, RDFS and Turtle](./ontologies/rdf-rdfs-and-turtle.md)
5. [OWL and reasoning](./ontologies/owl-and-reasoning.md)
6. [SPARQL and SHACL](./ontologies/sparql-and-shacl.md)
7. [Enterprise ontologies and semantic layers](./ontologies/enterprise-ontologies-and-semantic-layers.md), with the [Unity Ontology context layer](./rag/unity-ontology-context-layer.md) note alongside, then [semantic contracts at Google's supply chain platform](./rag/semantic-contracts-google-supply-chain.md)
8. [Healthcare ontologies](./ontologies/healthcare-ontologies.md)
9. [Ontologies with LLMs](./ontologies/ontologies-with-llms.md)
10. [Ontologies as agent context](./ontologies/ontologies-as-agent-context.md)
11. [Designing an ontology as an FDE](./ontologies/designing-an-ontology-as-an-fde.md)

**Done when you can:** say what an ontology adds over a taxonomy, read Turtle, query it with SPARQL, check it with SHACL, and say how an agent uses one as context.

**Weekend build: care pathway ontology** (`lp-10-care-ontology`)
- Goal: a small ontology for one care pathway (for example referrals) in Turtle, one SHACL shape, and one SPARQL query exposed as a tool your agent can call.
- Proves: you can give an agent the client's own vocabulary, a strong FDE skill in healthcare.

**Quiz**
1. What is a triple?
2. How do RDFS and OWL differ?
3. What does SHACL check that SPARQL doesn't?
4. What is a semantic layer, and why do enterprises build one?
5. Name two healthcare ontologies and what each covers.

**Interview questions it prepares you for**
- "How would you make an agent understand our business terms?"
- "When is a knowledge graph worth building over plain RAG?"

## Phase 11: Vision and computer use

**Weeks:** 2 · **Start after:** phase 10 (it needs agents stage 6 and authorising agent actions from phase 9)

**Read in order**
1. [How an image becomes tokens](./vision/01-how-an-image-becomes-tokens.md) *prerequisite*
2. [How a vision-language model is built](./vision/02-how-a-vision-language-model-is-built.md) *prerequisite*
3. [Pointing at the screen: grounding](./vision/03-pointing-at-the-screen-grounding.md) *prerequisite*
4. [OCR versus vision models, and image costs](./vision/04-ocr-vs-vision-models-and-image-costs.md) *prerequisite*
5. [How computer-use agents see and act](./computer-use/01-how-computer-use-agents-see-and-act.md) *prerequisite*
6. [Transactions for agent actions](./computer-use/02-transactions-for-agent-actions.md) *prerequisite*
7. [Sandboxes, egress and credential brokers](./computer-use/03-sandboxes-egress-and-credential-brokers.md) *prerequisite*
8. [NOCA architecture](./computer-use/04-noca-architecture.md)
9. [NOCA task runtime](./computer-use/05-noca-task-runtime.md)
10. [NOCA controllers](./computer-use/06-noca-controllers.md)
11. [NOCA security model](./computer-use/07-noca-security-model.md)
12. [NOCA results and measuring](./computer-use/08-noca-results-and-measuring.md)
13. [Computer use as an FDE](./computer-use/09-computer-use-as-an-fde.md)

**Done when you can:** say how a screenshot becomes tokens, how an agent clicks the right spot, when OCR beats a vision model, and how NOCA keeps a computer-use agent in scope.

**Weekend build: sandboxed form-filling browser agent** (`lp-11-browser-agent`)
- Goal: a browser agent in a container that fills a mock insurance claim form from screenshots, with an allowlist of sites and a log of every action.
- Proves: you can automate a legacy system with no API, safely.

**Quiz**
1. How many tokens does a screenshot cost, roughly, and what changes it?
2. What is grounding?
3. Why do agent actions need transactions?
4. What does a credential broker keep away from the agent?
5. Name NOCA's controllers and what each stops.

**Interview questions it prepares you for**
- "The client's system has no API. How would you automate it?"
- "How do you stop a computer-use agent from going outside its task?"

## Phase 12: Cloud and running the platform

**Weeks:** 1.5 · **Start after:** phase 11 · Bedrock and AgentCore already read.

**Read in order**
1. [Bedrock and AgentCore](./cloud/amazon-bedrock/): [AgentCore overview](./cloud/amazon-bedrock/agent-core.md), [runtime](./cloud/amazon-bedrock/agent-core-runtime.md), [memory](./cloud/amazon-bedrock/agent-core-memory.md), [gateway](./cloud/amazon-bedrock/agent-core-gateway.md), [identity](./cloud/amazon-bedrock/agent-core-identity.md), [tools](./cloud/amazon-bedrock/agent-core-tools.md), [model selection](./cloud/amazon-bedrock/model-selection.md)
2. [Bedrock knowledge bases](./cloud/amazon-bedrock/knowledge-bases.md) (RAG stage 9)
3. [Deploying an AI service](./production/deployment-and-cicd.md), then [deploy an agent with AgentCore](./cloud/amazon-bedrock/deploy-an-agent-with-agentcore.md) and [AgentCore observability](./observability/agent-core-observability.md)
4. [Self-hosting observability](./observability/self-hosting-observability.md) *prerequisite*, then [self-hosted Langfuse](./observability/self-hosted-langfuse.md)
5. [Self-hosting agent platforms](./cloud/self-hosting-agent-platforms.md) *prerequisite*, then [self-hosted Claude Managed Agents](./cloud/self-hosted-managed-agents.md)

**Done when you can:** say where an agent runs and how it ships (model choice, runtime, memory, gateway, identity, containers and CI/CD), and when self-hosting is worth it.

**Weekend build: agent on AgentCore with self-hosted tracing** (`lp-12-agentcore-deploy`)
- Goal: deploy your meeting agent to the AgentCore runtime through CI/CD, and send its traces to Langfuse that you run yourself in Docker.
- Proves: you can ship on a client's AWS account and keep their data in their own stack.

**Quiz**
1. What does each AgentCore part (runtime, memory, gateway, identity, tools) do?
2. When does managed RAG beat building your own?
3. What are the steps from a local agent to a running runtime?
4. What do you need to run Langfuse yourself?
5. Why would a client self-host an agent platform?

**Interview questions it prepares you for**
- "How would you deploy this on our AWS?"
- "Our data can't leave our network. What changes?"

## Phase 13: Inference and post-training

**Weeks:** 3 · **Start after:** phase 12 (it needs only phase 1 and fine-tuning from phase 8, so you can move it earlier)

**Read in order**
1. [System One models and Jev](./foundations/system-one-models-jev.md)
2. [GPU memory and precision](./inference/gpu-memory-and-precision.md) *prerequisite*
3. [Attention variants and mixture of experts](./inference/attention-variants-and-moe.md) *prerequisite*
4. [Inference memory calculator](./inference/inference-memory-calculator.md)
5. [Linear and sparse attention](./inference/linear-and-sparse-attention.md) *prerequisite*, then [Mistral 5 architecture](./inference/mistral-5-architecture.md)
6. [Chat templates and prompt parity](./inference/chat-templates-and-prompt-parity.md) *prerequisite*, then [dates in chat templates break the prompt cache](./inference/prompt-cache-dates-in-chat-templates.md) and [a GGUF chat template backdoor](./inference/gguf-chat-template-backdoor.md)
7. [Inference speedups](./inference/inference-speedups.md) *prerequisite*
8. [Splitting models across GPUs](./inference/splitting-models-across-gpus.md) *prerequisite*, then [LLM inference techniques](./inference/llm-inference-techniques.md) and [agent-aware scheduling in vLLM-Router](./inference/vllm-router-agent-aware-scheduling.md)
9. [Quantisation methods](./inference/quantisation-methods.md) *prerequisite*, then [LFM3 with DFlash2 draft trees](./inference/lfm3-dflash2-draft-trees.md), [OXIL: quantised KV cache persistence](./inference/oxil-kv-cache-persistence.md), [the 2KB token: shared cross-layer KV cache](./inference/shared-cross-layer-kv-cache-2kb-token.md), [Marlin: recurrent KV memory for looped models](./inference/marlin-recurrent-kv-memory-looped-models.md) and [decision models](./inference/decision-models.md)
10. [Serving fine-tuned and quantised models](./inference/serving-fine-tuned-and-quantised-models.md) *prerequisite*
11. [Silent post-training failures](./foundations/silent-post-training-failures.md)
12. [One LoRA adapter for every reasoning level](./foundations/qwen4-lora-reasoning-levels.md)
13. The rest of the [inference folder](./inference/README.md): the mini inference engine, self-hosting open models, structured output with vLLM

**Done when you can:** estimate a model's GPU memory, explain the KV cache, choose a quantisation, name the speedups and ways to split a model across GPUs, and name the post-training failures that raise no error.

**Weekend build: local inference bench** (`lp-13-inference-bench`)
- Goal: serve a small quantised open model with vLLM, measure tokens per second and memory against your calculator's estimate, and check that its chat template matches the one it was trained with.
- Proves: you can answer "can we run this ourselves, and on what?" with measurements.

**Quiz**
1. How much GPU memory does a 7B model need in 16-bit, before the KV cache?
2. What grows the KV cache, and what do grouped-query attention and mixture of experts change?
3. Why can a date in a chat template break the prompt cache?
4. How do speculative decoding and batching speed things up?
5. Name two fine-tuning or quantisation bugs that raise no error.

**Interview questions it prepares you for**
- "Can we self-host an open model instead of paying for the API? What would it take?"
- "Why is our fine-tuned model worse after quantisation?"

## Phase 14: Delivery

**Weeks:** 1 · **Start after:** phase 13

**Read in order**
1. [Project delivery in the agentic era](../consulting/delivery/notes.md), then [the software singularity](../consulting/delivery/software-singularity.md) and [how Commure deploys AI agents in healthcare](../consulting/domain-context/commure-healthcare-agents.md) (read [US healthcare](../consulting/domain-context/us-healthcare.md) first)
2. Practise on [worked designs](./evals/worked-designs.md)

**Done when you can:** turn a plan into checkable deliverables with named owners and evidence.

**Weekend build: client delivery pack** (in your strongest project's repo, under `docs/delivery/`)
- Goal: a PRD, a delivery plan where every item has evidence, the cost estimate, and a five-minute demo script.
- Proves: you can run the client side of a project, the "forward deployed" half of FDE.

**Quiz**
1. Rewrite "testing is complete" as evidence.
2. What goes in a definition of done for an AI feature?
3. Who owns each deliverable, and how do you show it is met?
4. How do you present a cost estimate without it being taken as a quote?
5. What do you show in a five-minute demo?

**Interview questions it prepares you for**
- "Tell me about a project you delivered for a customer end to end."
- "How do you handle a client who wants more than the scope?"

---

## Monthly review

On the first weekend of each month, retake the quizzes for the phases you finished since the last review, plus one older phase in turn. Reread any note behind a question you missed, then check your pace against the dates in [the learning path](#the-learning-path).

| First weekend of | Retake the quizzes for | Plus one older phase |
| --- | --- | --- |
| January 2027 | Phases 0 to 2 | none |
| February 2027 | Phases 3 and 4 | Phase 1 |
| March 2027 | Phases 5 and 6 | Phase 2 |
| April 2027 | Phases 7 and 8 | Phase 3 |
| May 2027 | Phase 9 | Phase 4 |
| June 2027 | Phases 10 to 12 | Phase 5 |
| July 2027 | Phases 13 and 14, then every phase's interview questions before interviews | Phase 6 |

## Find a branch by question

The trunk is [how to approach AI system design](./ai-system-design.md). Each of its steps raises a question, and each question sends you to a branch.

| Step in the trunk | Question it raises | Go to | Phase |
| --- | --- | --- | --- |
| Before the trunk | What is a model, and what can it do? | [Foundations](./foundations/) | 1 |
| 2. Define good | How do I measure quality? | [Evaluation](./evals/) | 2, 7 |
| 4. Data and context | What does the model see, and what is remembered? | [RAG](./rag/), [memory](./agents/05-memory/01-agent-memory.md) | 3, 4 |
| 4. Data and context | What do the business's words mean, and how do I give agents that structure? | [Ontologies](./ontologies/README.md#the-flow) | 10 |
| 5. Components | How do I ask the model reliably? | [Prompting](./prompting/) | 2 |
| 5. Components | How does a model read an image, a screenshot or a scanned form? | [Vision models, applied](./vision/README.md#the-flow) | 11 |
| 5. Components | How does the answer become a screen? | [Generative UI](./generative-ui/) | 5 |
| 5. Components | How do tools connect? | [Tools and MCP](./tools-and-mcp/), [tool use](./rag/applied-ai-02-tool-use-and-rag.md) | 3, 5 |
| 5. Components | Which library runs the flow? | [Frameworks](./frameworks/) | 5 |
| 5. Components | Where does it run? | [Bedrock and AgentCore](./cloud/amazon-bedrock/), [deploying an AI service](./production/deployment-and-cicd.md) | 12 |
| 5. Components | What changes at real scale? | [Production](./production/) | 6 |
| 5. Components | How does an agent work a desktop, browser or terminal? | [Computer use](./computer-use/README.md#the-flow) | 11 |
| 6. Do the numbers | What will it cost, and what does serving it take? | [Cost estimation](./cost/), [inference](./inference/) | 6, 13 |
| 7. Failures | What goes wrong and how do I limit it? | [Safety](./safety/), [adversarial testing](./evals/adversarial-testing.md), [harness engineering](./agents/07-harness/), [authentication and OAuth](../system-design/auth/README.md#the-flow) | 6, 9 |
| 8. Evals and monitoring | How do I know a change did not break it, and how do I see it in production? | [Regression harness](./evals/evals.md#regression-harness), [observability](./observability/) | 6, 7 |
| After the build | How do I plan and prove the delivery to a client? | [Project delivery in the agentic era](../consulting/delivery/notes.md) | 14 |

The order is my suggestion. Change it to match what you are building.

---

[AI Engineering](./README.md) · [Home](../README.md)
