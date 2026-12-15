# Worked designs: agentic code reviewer and self-updating API docs

**Source:** Applied AI cohort session 5

Two full system designs from the cohort. They share one architecture: a webhook, a queue, a database for task state, an enricher that gathers context, and an LLM executor. Both are practice for [AI system design](../ai-system-design.md): sizing, ordering, idempotency, context building and human review. For how such systems are tested see [evals](./evals.md).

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

## Notes

- Moved out of the cohort session 5 note.
- **Capacity numbers were corrected.** The session gave about 500 PRs per hour, then used 500 per minute, then a 1,800 per minute peak, and a 120 second review time against a 30 second target. I used the 1,800 per minute peak, since that is the stress case the session's math used, and treated 120 seconds as total work per PR, spread over parallel files. That gives 3,600 reviews in flight and 900 cores, where the session's 450 cores did not match its own inputs. Verify before reusing.
- Added by me: the two diagrams, the capacity table, expanded acronyms (DAG, HPA, EFS, GEO), the linter and line-number Q&A row, and the link to evals.
- The Razorpay setup is the session's example and is not verified.

---

[Evals](./README.md) · [Home](../../README.md)
