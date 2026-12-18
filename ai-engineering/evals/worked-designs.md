# Worked designs: code reviewer, API docs, fact checker, paper to code and incident remediation

**Source:** Applied AI cohort sessions 1, 3, 4 and 5

Five full system designs from the cohort. The first two share one architecture: a webhook, a queue, a database for task state, an enricher that gathers context, and an LLM executor. The other three each teach a different pattern: the fact-checking agent uses a job queue and a majority vote, paper to code uses a single ReAct loop with sandboxed execution, and incident remediation uses multi-agent triage under a strict SLA. All five are practice for [AI system design](../ai-system-design.md): sizing, ordering, idempotency, context building and human review. For how such systems are tested see [evals](./evals.md).

## System design: agentic code reviewer

**Scale:** triggered on every PR (diff up to 10,000 lines), p95 under 30 seconds, 200 or more repos, and a load of several hundred PRs an hour on average. The sizing below uses a peak of 1,800 PRs per minute as a stress case.

```mermaid
flowchart LR
    GH[GitHub webhook] --> ING[Ingester: dedupe by repo, PR and commit]
    ING --> PG[(Postgres: task state)]
    ING --> K[Kafka, partitioned by repo and PR]
    K --> EN[Enricher: diff, code graph, Jira ticket]
    EN --> S3[(S3)]
    EN --> Q[Review queue]
    Q --> EX[Executors: dependency order, files in parallel]
    EX --> GW[LLM gateway]
    EX --> LINT[Lint check on suggested fixes]
    EX --> OUT[Comments on the PR]
```

**Pipeline:**

1. **GitHub webhook ingester:** respond instantly, insert into Postgres, publish to Kafka. Webhooks guarantee at least once delivery, so deduplicate with a unique key of repo, PR and commit (idempotency key).
2. **Ordering matters per PR:** later commits must be reviewed after earlier ones (so you see earlier comments and do not repeat them). Kafka partition key is repo and PR. Different PRs can run in parallel.
3. **Task state in Postgres** (received, enriched, ready, in review, done), which also drives the UI. Do not put big payloads in Kafka, store an ID.
4. **Enricher:** fetch the diff, use a code graph (a tool such as Graphify, or AST parsing) to add the functions that call the changed code and that it calls, plus whole files if needed. Upload to S3 (or a checked out repo on local disk or a shared file system such as AWS EFS with git as a tool). Then queue it for review. Reviewers also need the Jira ticket (tool) to check the business intent.
5. **Executor (reviewer):** reviews files in topological order of dependency (GitHub's file order is also topological), so earlier comments become context. Independent files (a forest of directed acyclic graphs, DAGs) can be reviewed in parallel to meet the SLA.
6. **Depth rule:** if a function's inputs and outputs (types, parameters, exceptions) are unchanged, review it in isolation. If a signature changes, bring in the direct callers, one level only, to surface what a human may miss. Strong typing catches the rest at build time. Dynamic code (macros, runtime injection) defeats static graphs.

**Comment design:** severity is noisy, so prefer human readable comments: what the issue is and a possible fix. Risks: line number hallucination (a wrong number breaks the GitHub API call), wrong or non-compiling fixes. Mitigate by applying the fix to a temp file and running the linter in a small loop. The reviewer did not run tests (CI does that), only the linter, for speed.

**Prompt practices:**

- Give language, framework and test framework (from repository metadata) and the README. This stops guessing and improves review.
- Use XML boundaries such as chunk to review and chunk as reference. Without them the model mixed up chunks (a diff line starting with # looked like a Python comment).
- Guidelines per language live as a file in each repo (convention over configuration), and teams can override or suppress rules.
- Prompts needed rework when moving between model versions (Gemini 2.0 to 2.5), so re-run your [evals](./evals.md) on every model change.

**Failure mode (real):** a C++ developer wrote snake\_case in a camelCase Kotlin codebase. By about the 13th file the reviewer treated snake\_case as the standard and suggested changing existing camelCase code. The guideline was far back in a long context. Lesson: long agent runs drift from their instructions, so keep contexts short and re-state the rules.

**Capacity (worked through):**

| Step | Calculation | Result |
| --- | --- | --- |
| Peak load | 1,800 PRs per minute | 30 PRs per second |
| LLM calls | 30 PRs × 6 chunks × 3 calls per chunk | 540 calls per second. This drives your provisioned LLM rate limit |
| Concurrent reviews | 30 PRs per second × 120 seconds of review work per PR | 3,600 reviews in flight |
| Cores | The work is I/O bound, so assume 4 reviews per core: 3,600 ÷ 4 | 900 cores, or 450 pods of 2 cores |

The 120 seconds is the total work for one PR, spread over files that run in parallel, so the wall-clock time stays near the 30 second target. Watch network bandwidth as well.

- An orchestrator scales the enricher and executors by queue length, like a Kubernetes horizontal pod autoscaler (HPA).
- Example setup (at Razorpay): the LiteLLM enterprise proxy as the gateway (fallbacks, routing, one place for observability), traffic routed to the Kimi 2.5 model for cost, and logs sent to Langfuse and analysed asynchronously.
- Temporal or Airflow can replace Kafka polling for checkpoint and resume.

**Extras:** feed human replies to comments back as learnings (as CodeRabbit does). A custom reviewer beats GitHub's when you need Jira context, house guidelines or cross-repo dependencies.

**Skills at scale:** agent skills can grow to thousands of lines and get slow. Once adoption grows, split them into deterministic workflow steps (for example in Temporal) and agent steps.

**Interview line:** "I dedupe webhooks with an idempotency key, order commits per PR, enrich with a code graph, review in dependency order, validate fixes with a linter, and size the system from LLM calls per second."

## System design: self-updating API documentation

Same architecture (webhook, Kafka, Postgres, enricher with a code graph, S3). Only the executor changes. Goal: when API code changes, open a PR in the docs repo. Serving the docs is out of scope.

```mermaid
flowchart LR
    CH[Code change] --> AFF[Walk callers up to the API endpoint]
    AFF -->|no endpoint| IGN[Ignore the change]
    AFF --> SPEC[Per-endpoint YAML: the source of truth]
    SPEC --> LLM[LLM writes a minimal delta]
    LLM --> CHK[Deterministic checks, then optional critic]
    CHK --> PR[PR to the docs repo, assigned to the endpoint owner]
    SPEC --> GEN[Generated: OpenAPI, SDKs, CLI, MCP server]
```

- **Find affected endpoints:** walk callers up from the changed function until you reach an API endpoint. If none, ignore the change. One PR per endpoint, assigned to that endpoint's owner, and endpoints can run in parallel (more tokens, simpler and isolated).
- **Source of truth is one YAML per endpoint**, a superset of OpenAPI: request, response, headers, auth, error codes with explanations and fixes, supported languages, extra team comments. It is merged into the public OpenAPI spec and also drives the CLI, SDKs (Stainless), an MCP server and the docs, all generated deterministically.
- **Getting the content:** typed request and response from method decorators or protos, resolved data models by AST parsing. Error codes from decorators and the error handler, plus integration tests, fuzzing and fake data. The LLM must not guess error codes in public docs. Unhandled runtime errors surface as a generic 500.
- **Additional comments:** a team convention (for example a block after a delimiter in the code comment, or a UI field) for gotchas such as deprecation, a cheaper alternative, XML output from a proxied bank API, currency decimals. It is passed verbatim to the doc prompt.
- **Update, do not regenerate:** pass the current doc and ask for the minimal delta. Full regeneration is lossy, makes reviewers read everything, and frequent churn hurts search ranking (SEO) and how AI search engines cite the docs (GEO, generative engine optimisation).
- **Checks:** deterministic ones where possible (the number of error codes in the spec equals the number in the doc table), then an optional critic and refiner loop, because the docs are public.
- **Human in the loop** is just the PR. A human reviews and merges, no extra state machine.
- **No bi-directional sync** (edits in the docs flow back into code), which vendors like Mintlify sell. One way flow only. Versioning is handled as v1 and v2 folders, which are separate endpoints.
- Keep API reference in its own docs folder so getting started or pricing pages are unaffected. Stripe uses a similar spec first approach.

**Interview line:** "I make a rich per-endpoint spec the source of truth, generate docs and SDKs from it, ask the LLM only for minimal diffs, and use deterministic checks before a human merges the PR."

## System design: fact-checking agent

Given an article, the system extracts atomic factual claims and checks each against the model's own knowledge by majority vote. Web search is a later extension.

This one differs from the two designs above. It has no webhook or code graph. Its pattern is a queue of jobs, parallel LLM calls and a majority vote. It was taught with [prompting](../prompting/applied-ai-01-prompting-llms-reliably.md#part-2-make-it-reliable-stage-3) (see self-consistency), cohort session 1.

```mermaid
flowchart LR
    API[REST API: store article] --> Q[Queue: SQS or Kafka]
    Q --> W[Worker: extract claims in one call]
    W --> DB[(Save claims)]
    DB --> V["Verify each claim: 3 parallel calls"]
    V --> M[Majority verdict]
    M --> S[One synthesis call writes the report]
    S --> UI[UI polls for results]
```

**Requirements**

- Correctness matters more than latency.
- Each article has up to about 30 claims (20 on average). Load is 1 article per minute, peaking at 20.
- Output per claim: supported, refuted or unverifiable, plus a 0 to 1 confidence and a short justification. Confidence scores are not reliable.
- A factual claim is a non-opinion, atomic, self-contained statement with pronouns resolved (coreference resolution).

**Flow**

1. A REST API stores the article and puts a job on a queue (Kafka or SQS).
2. A worker extracts claims in one LLM call and saves them for observability and resumption.
3. Each claim is verified in 3 parallel calls and the majority verdict is taken.
4. One synthesis call writes the report. Results are saved and the UI polls for them.

**Numbers**

- About 62 LLM calls per article (1 extract, 20 claims × 3 votes, 1 synthesis), roughly 20 to 40 seconds.
- Storage is trivial (about 140 MB per day at 1,000 articles), so it can share an existing cluster.

**Design decisions**

- **Async over sync:** A spike of 10,000 articles would overload synchronous processing. Async smooths the load.
- **One article per node:** Memory and network contention make multiple articles per node harder. Bound the worker count by LLM rate limits.
- **Retries:** Back off exponentially with jitter on 429s.
- **Idempotency and partial failure:** Save progress per claim and don't reprocess claims that already succeeded.
- **Queue choice:** SQS has a visibility timeout and supports partial batch failure. Kafka allows long processing but caps parallelism at the partition count.
- **Consistency:** Use a transactional outbox or CDC so the database write and the queue message both succeed.
- **Batching:** Use parallel calls with a thread pool, not many claims in one prompt (lost-in-the-middle). Provider batch APIs (about 24 hour SLA) only suit offline work.
- **Deduplication:** Exact-match dedupe helps little unless the domain is homogeneous. Don't add it prematurely.
- **Temperature:** 0 to 0.1 for synthesis, higher is fine for extraction.
- **Over-optimizing:** Removing the synthesis call saves a few cents and may not be worth the effort.

**Prompt essentials**

- Extraction: include only checkable facts (names, dates, numbers, attributions), exclude opinions, predictions, rhetorical questions and tautologies, resolve pronouns, and return only a JSON array with the text and span start and end.
- Verification: pick a single verdict (no hedging), prefer unverifiable when uncertain, and return JSON only.
- Synthesis: write a short summary of how many claims were checked, supported and refuted, and treat the verdicts as final.

**Interview line:** "I'd run it asynchronously with a queue, persist claims for idempotent resumption, vote three times per claim, and bound concurrency by the LLM's rate limits."

## System design: paper to code

From the Applied AI cohort, session 3. It applies the single-agent loops in [building agents](../agents/applied-ai-03-building-agents.md#part-1-how-one-agent-runs-stage-2).

```mermaid
flowchart LR
    PDF[Paper PDF] --> ING["Ingest: split into sections in a vector DB"]
    ING --> AG["ReAct agent loop, at most K steps"]
    AG --> GS[get_section]
    AG --> FILE[File read and write]
    AG --> EX["Python executor in a Docker sandbox"]
    AG --> WEB["Web search, only for unknown terms"]
    AG --> FIN["finish: save to S3, notify"]
```

**Goal:** given a research paper, produce working code. The agent reasons, writes code, runs it, and loops for at most K steps.

**Non-functional requirements:**

- A step budget, and observability on cost per run, so you can justify the ROI against a human or deterministic code.
- Isolated execution (a subprocess at minimum, ideally Docker), because generated code can call os.exit or shut the server down.
- Correctness: the code must run and reproduce the paper's trend (not necessarily the exact numbers, and a smaller dataset is fine). This goes in the prompt, not a tool.

**Tools:**

| Tool | Notes |
| --- | --- |
| PDF extraction | An existing library, called as a tool. LLMs read images and LaTeX directly. |
| File read and write | Source of the code the agent produces. |
| Python file executor | A restricted tool, not full bash. Run main.py in a Docker sandbox. |
| get\_section | Semantic lookup over sections (approach, results) so you do not load all 20 to 30 pages. |
| Web search | Constrained: use only for terms it does not know. Otherwise it may find a GitHub repo and copy it. |
| finish | Deterministic exit: save to S3, send Slack, Telegram or email. |

- **Token saving:** a deterministic ingest step splits the paper into sections in a vector DB, and the agent fetches only the approach and results. Use a fallback ladder: sections first, the whole paper if stuck after about five iterations, and web search as the last resort.
- Tools are also a way to structure your flow, not only to reach external systems. Atomic tools let the LLM decide how many calls to make.
- HITL is not needed here, because nothing is high stakes.

**Demo (Isolation Forest paper, ReAct loop):**

- The first run cost more than 5 dollars because the whole paper sat in the system prompt. Better: send the paper as the first user message, or fetch sections by tool.
- The agent picked the anomaly detection section, wrote the code (twice before running, for no controllable reason), hit a missing numpy error, and rewrote the algorithm in plain Python.
- With a bash tool added, it ran pip install numpy and succeeded. It also fixed a random seed to get repeatable output.
- Extensions: reproduce the paper's results, give it AWS infrastructure for a systems paper, add formal verification.
- Know your code's root causes. The instructor's point is that understanding why it behaves a certain way is the skill, since the LLM only does the typing.

**Interview line:** "I would build paper to code as a ReAct loop with a step cap, sandboxed execution, section-level retrieval to save tokens, and a finish tool for deterministic delivery."

## System design: incident auto-remediation

From the Applied AI cohort, session 4. It applies the [multi-agent patterns](../agents/applied-ai-04-memory-and-multi-agent.md#part-2-several-agents-stage-5) and [memory](../agents/applied-ai-04-memory-and-multi-agent.md#part-1-memory-stage-4).

```mermaid
flowchart LR
    AL[Alert webhook] --> DD["Dedup and group by service and condition"]
    DD --> KF["Kafka: a topic per priority"]
    KF --> EXE["Executors: metrics, logs and code agents in parallel"]
    EXE --> PG[("Postgres: incident state and memory")]
    EXE --> OUT["Triage in Jira, Slack or PagerDuty"]
    OUT --> HUM["On-call approves a run"]
    HUM --> MCP["MCP command executor"]
```

**Goal:** when an alert fires, produce a triage for the on-call engineer before they open their laptop, then help them fix it. It augments the existing workflow (PagerDuty, Slack, Jira) instead of replacing it.

**Requirements:**

- 5,000 alerts per day, time to first action (P99): 90 seconds for P1, 5 minutes for P2, 15 minutes for P3.
- Functional: receive alerts (with priority), an incident lifecycle state machine (for example AI triage, needs human approval, out of outage), triage, remediation actions, verification.

**Capacity math:**

- 5,000 per day is about 0.06 per second on average (the class first said 0.006, which is a slip). Cascading failures make peaks spike, so the raw peak is about 50, which groups down to about 3 unique incidents, times 10 for safety gives about 30 worst case. For sizing they used 10 concurrent incidents.
- Latency: 90 seconds for P1 means about 30 seconds per run, so at most about 5 sequential LLM calls per agent. With 3 agents in parallel that is 15 calls per incident, and 10 incidents give about 150 LLM calls at peak. This is your LLM rate limit.
- Servers: 90 s × 10 per second is 900 incidents in the window. One incident per core and 4 cores per machine gives 225 servers, which dedupe and short-circuiting reduce to about 80 to 100. The work is I/O bound (LLM calls), but keep dedicated CPU, memory and context headroom, because it must not fail during a crisis. Storage is negligible.

**Architecture:**

1. Alerts arrive by webhook (PagerDuty, ZenDuty, incident.io) and a ticket is created.
2. **Dedup and grouping** by service plus condition within a time window, so related alerts do not each run an agent. Same-service grouping is safe. Do not suppress across services, because a wrong suppression is worse than extra work.
3. Kafka, with topics per priority. Executors consume per priority, and an autoscaler scales them on queue length.
4. **Executors** run multi-agent reasoning in parallel with max steps and a time limit. Tools: metrics (Grafana), logs, deployment history, **feature-flag audit history** (a flag flipped today can cause an old deployment's bug), code, runbook index (a RAG vector DB, because runbooks are many and may not match), and similar past incidents (memory).
5. Postgres holds incident state and memory, including a reasoning trail for debugging.
6. Output goes where the on-call already works (Jira comment, Slack thread, PagerDuty note).

**Triage quality:** short and scannable, with the same format each time (what happened, likely cause, commands to run, links as citations). Link runbooks and sources, which also create a feedback loop for stale docs. Use past incidents as guidance with some weight, not a script. Do not dump the full agent reasoning on a tired on-call engineer.

**Phase 2 (after the first triage):**

- A chat interface backed by the same state, so the on-call can ask follow-ups (a standard RAG app).
- A background critic keeps analyzing code, subsystems and dependencies, critiques the on-call's actions and can help create or edit a PR. Run it only if it adds value, and stop it when it hits diminishing returns or breaches the SLA twice.
- **Actions:** the AI does not act on its own during an outage. A "run" button calls an MCP command executor (Kubernetes, AWS, feature flags) after human approval. Tool arguments such as instance count can be edited before running (the human fixes the LLM's mistake). Flag each tool as reversible or irreversible and roll out autonomy gradually. Log every command centrally, which also feeds post-mortems.
- **Post-mortem generation** from the correspondence, memory and command log. For long threads, summarize incrementally (10 comments at a time into a growing document).

**Resilience:** the incident system must not go down with the thing it monitors. Use at least two LLM providers (or one model through two clouds, like Bedrock), separate accounts or keys with reserved rate limits, and different prompts per model from a prompt registry. A very large provider dependency is acceptable only if a human can fix the incident anyway. Monitor your own queue depth, since a backlog breaches the SLA.

**Interview line:** "I size from alerts per second down to LLM calls per second, dedupe before agents run, put priority queues in front of autoscaled executors, keep humans on irreversible actions, and design for LLM provider failure."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| How do you handle duplicate webhooks? | Idempotency key (repo, PR, commit) with a unique constraint in Postgres |
| Why order PR events? | Later commits need earlier review comments, so partition Kafka by repo and PR |
| How do you review many files well? | Topological dependency order, one level of callers when a signature changes, parallelize independent files |
| How do you size an LLM code reviewer? | PRs per second times chunks times calls per chunk gives LLM calls per second, then concurrent reviews and cores from I/O concurrency |
| Why drift in long reviews? | The guideline is far back in a long context and local patterns dominate. Keep contexts short and restate rules |
| How do you stop wrong fixes and bad line numbers? | Apply the fix to a temp file and run the linter in a loop, and check line numbers before calling the GitHub API |
| Why not regenerate docs fully? | Lossy, noisy diffs, harms search ranking. Ask for a minimal delta and check deterministically |
| What is the source of truth for the docs? | One YAML per endpoint that generates the OpenAPI spec, docs, SDKs and MCP server |
| Why must the LLM not guess error codes? | They are public. Take them from code, handlers and tests, and check the count deterministically |
| Why async for the fact checker? | LLM calls are slow and rate limited, so a queue absorbs spikes and workers are capped by the rate limit |
| SQS vs Kafka for LLM jobs? | SQS has a visibility timeout and supports partial batch failure. Kafka allows long processing but caps parallelism at the partition count |
| Why not pack many claims into one call? | Lost-in-the-middle and missed items. Use parallel calls instead |
| How do you control tokens in a paper-to-code agent? | Section-level retrieval, a fallback ladder, and the paper as a message, not in the system prompt |
| How do you size an LLM-based incident system? | Alerts per second, grouped peaks, sequential calls per agent within the SLA, parallel agents, giving calls per second and server count |
| How do you keep an incident system safe during an outage? | Human approval for actions, reversible vs irreversible flags, a central command log, a multi-provider fallback |

## Notes

- Moved out of the cohort session 5 note. The fact-checking agent design moved here from the prompting note (cohort session 1), because it is a system design, not a prompting topic. Its Q&A rows moved with it, and I added the flow diagram. The paper-to-code design (cohort session 3) and the incident auto-remediation design (cohort session 4) moved here from the agents notes for the same reason, with a flow diagram for each added by me.
- **Capacity numbers were corrected.** The session gave about 500 PRs per hour, then used 500 per minute, then a 1,800 per minute peak, and a 120 second review time against a 30 second target. I used the 1,800 per minute peak, since that is the stress case the session's math used, and treated 120 seconds as total work per PR, spread over parallel files. That gives 3,600 reviews in flight and 900 cores, where the session's 450 cores did not match its own inputs. Verify before reusing.
- Added by me: the two diagrams, the capacity table, expanded acronyms (DAG, HPA, EFS, GEO), the linter and line-number Q&A row, and the link to evals.
- The Razorpay setup is the session's example and is not verified.

---

[Evals](./README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
