# Distributed AI system on AWS: architecture and code layout

**Status: unreviewed.** Research note, Dec 20, 2026, from AWS reference architectures and guidance (sources at the end).

**Read first:** [How to approach AI system design](../ai-system-design.md) and [Architecture in layers](./architecture-layers.md). Classic background: [caching](../../system-design/06-caching.md), [queues and streams](../../system-design/07-queues-and-streams.md), [availability and resilience](../../system-design/09-availability-and-resilience.md).

*Question this note answers: how is an AI system that runs distributed on AWS laid out, as services and as a repo, and where does classic system design meet AI system design?*

## Why it matters to me

FDE interviews ask both "design a scalable service" and "design a RAG / agent system", and the strong answer joins the two. This note gives one picture I can draw on a whiteboard and one repo layout I can explain line by line, built from the AWS services I already use (FastAPI, LangGraph, Bedrock, AgentCore).

---

## 1. The one idea

**An AI system is an ordinary distributed system with one unusual dependency in the middle: the model.** That dependency is slow (seconds), expensive (per token), rate-limited (quotas), non-deterministic (same input, different output) and can be talked into misbehaving (prompt injection).

So the design splits cleanly:

- **Classic system design** owns the *request path*: edge, auth, APIs, queues, databases, caching, scaling, deploys, monitoring.
- **AI system design** owns the *model path*: what context goes in (RAG, memory, tools), which model answers (routing, fallback), what is allowed out (guardrails), and whether it was any good (evals, feedback).
- **Where they meet** is a small set of seams: the LLM gateway, the async job queue, the cache, the trace, and the CI/CD pipeline (which now also runs evals).

---

## 2. Architecture in planes

```
                         ┌───────────────────────── EDGE ─────────────────────────┐
 Users / apps ──HTTPS──► │ CloudFront + WAF ─► API Gateway (REST + WebSocket)      │
                         │ Cognito (users)  ·  Lambda authorizer (tenant, scopes)  │
                         └───────────────┬────────────────────────────────────────┘
                                         │ sync (short)          │ async (long)
                                         ▼                       ▼
                  ┌──────────── APP / API PLANE ─────────┐   SQS / EventBridge
                  │ FastAPI services on ECS Fargate/Lambda│        │
                  │ chat-api · ingest-api · admin-api     │        ▼
                  └───────────────┬──────────────────────┘   workers (ECS / Lambda)
                                  ▼
             ┌──────────── ORCHESTRATION (AGENT) PLANE ───────────────────┐
             │ LangGraph / Strands agent on AgentCore Runtime              │
             │  ├─ Memory: AgentCore Memory (short + long term)            │
             │  ├─ Tools: AgentCore Gateway (APIs/Lambdas as MCP tools)    │
             │  ├─ Policy: deterministic checks on every tool call         │
             │  └─ Guardrails: Bedrock Guardrails / ApplyGuardrail (in+out)│
             └───────┬─────────────────────────┬──────────────────────────┘
                     ▼                         ▼
     ┌──── MODEL ACCESS PLANE ────┐   ┌──────── KNOWLEDGE PLANE ─────────────┐
     │ LLM gateway (LiteLLM on    │   │ Retrieval: Bedrock Knowledge Bases or │
     │ ECS) → Bedrock (cross-     │   │ own retriever → OpenSearch / pgvector │
     │ region inference), Sage-   │   │ / S3 Vectors; reranker                │
     │ Maker endpoints, external  │   │ Ingestion: S3 → EventBridge → SQS →   │
     │ APIs. Routing, fallback,   │   │ parse → chunk → embed → index (Step   │
     │ per-tenant quotas, keys    │   │ Functions for multi-step pipelines)   │
     └────────────────────────────┘   └───────────────────────────────────────┘

 DATA: DynamoDB (sessions, config, jobs) · Aurora (business data) · S3 (docs, logs, eval sets)
 CACHE: ElastiCache Valkey (exact + semantic cache, rate limits) · Bedrock prompt caching
 OBSERVE: CloudWatch + X-Ray/OTel (system) · AgentCore Observability + Langfuse (LLM traces, cost, quality)
 CONTROL: prompt registry · model/route config · eval datasets · feature flags
 SECURITY (everywhere): IAM least privilege · KMS · Secrets Manager · VPC endpoints · AgentCore Identity
 DELIVERY: CDK stacks per plane · CodePipeline/GitHub Actions with an eval gate
```

### What each plane does

| Plane | Job | Main AWS pieces |
|---|---|---|
| Edge | Terminate TLS, block bad traffic, authenticate, rate limit | CloudFront, WAF, API Gateway, Cognito |
| App / API | Business endpoints, validation, streaming responses, job submission | FastAPI on ECS Fargate or Lambda |
| Orchestration | Plan → retrieve → call tools → call model → check → answer | AgentCore Runtime, LangGraph/Strands, AgentCore Memory, Gateway, Policy |
| Model access | One door to every model: routing, fallback, quotas, cost tracking, keys | LiteLLM-style gateway on ECS, Bedrock, SageMaker AI |
| Knowledge | Turn documents into searchable chunks; retrieve the right ones | S3, EventBridge, SQS, Step Functions, Bedrock KB, OpenSearch/pgvector/S3 Vectors |
| Data | System-of-record and session state | DynamoDB, Aurora, S3 |
| Observability + evals | Is it up? Is it fast? Is it *right*? What does it cost? | CloudWatch, X-Ray/OTel, AgentCore Observability/Evaluations, Langfuse |
| Control | Versioned prompts, model routes, eval sets, flags | DynamoDB/AppConfig, Bedrock Prompt Management, S3 |

This is very close to AWS's own **Agentic AI Operational Foundations** guidance (Cognito → AgentCore Runtime + Identity → Guardrails → LangGraph agent → AgentCore Memory and Gateway → Knowledge Bases/OpenSearch → models through a LiteLLM gateway on ECS → AgentCore Observability, CloudWatch and Langfuse).

---

## 3. Two flows to know by heart

### a) Chat request (sync, streamed)

1. Client opens a WebSocket via API Gateway; Lambda authorizer checks the Cognito token and attaches `tenant_id` and scopes.
2. Request goes onto **SQS**, not straight to the model. AWS's Generative AI Application Builder does exactly this so long inference calls don't hit API timeouts; the worker posts tokens back to the WebSocket connection.
3. Worker loads session + config (DynamoDB), checks the **cache** (exact, then semantic).
4. **Input guardrail** (ApplyGuardrail: PII, denied topics, prompt attack).
5. Agent graph runs: retrieve (KB / vector store) → maybe call tools through AgentCore Gateway (Policy checks each call) → call the model **through the LLM gateway**.
6. **Output guardrail** (toxicity, grounding check against retrieved chunks).
7. Stream tokens back; write trace (OTel spans `invoke_agent`, `execute_tool`, `chat` with token counts), save memory, write cache.
8. Optional thumbs up/down → feedback API → S3 → feeds the eval set.

### b) Document ingestion (async, event-driven)

1. File lands in S3 → **EventBridge** event → **SQS** (buffer + retries + DLQ).
2. **Step Functions** runs: parse (Textract for scans) → clean → chunk → embed (Bedrock embeddings, batched) → upsert into the vector index with metadata (tenant, source, ACL, version).
3. Idempotency key = document hash + chunker version, so re-runs don't duplicate.
4. Ingestion metrics (docs/min, failures, embedding cost) to CloudWatch.

Classic lesson inside the AI flow: **anything slow or bursty goes behind a queue**; the model call is the slowest, burstiest thing in the system.

---

## 4. Classic concept → AI counterpart

| Classic system design | AI system design version | On AWS |
|---|---|---|
| API gateway | **LLM gateway** (one API for all models, keys, quotas, fallback) | API Gateway + LiteLLM on ECS |
| Load balancing | Routing across models / regions / accounts; weighted traffic to a new model | Bedrock cross-region inference, gateway weighted routing |
| Rate limiting | Token-per-minute budgets per tenant | Gateway quotas, Valkey counters |
| Retries + circuit breaker | Backoff on throttling, **fallback model** when primary is rate-limited | Gateway fallback config |
| Read-through cache | **Exact cache, semantic cache, prompt (prefix) cache** | Valkey (with vector search), Bedrock prompt caching |
| Database index | **Vector index** + keyword index (hybrid search) + reranker | OpenSearch, pgvector, S3 Vectors |
| ETL pipeline | **Ingestion pipeline** (parse → chunk → embed → index) | S3, EventBridge, SQS, Step Functions |
| Session store | **Agent memory** (short-term turns, long-term facts) | AgentCore Memory, DynamoDB |
| Service-to-service calls | **Tool calls** via MCP | AgentCore Gateway |
| AuthZ / RBAC | Agent identity, tool-level permissions, document-level ACL filters in retrieval | AgentCore Identity + Policy, metadata filters |
| Input validation | **Guardrails**: prompt-injection, PII, topic, grounding | Bedrock Guardrails / ApplyGuardrail |
| Config management | **Prompt + model version registry** | Bedrock Prompt Management, AppConfig |
| Unit / integration tests | **Evals**: golden sets, LLM-as-judge, regression gate | AgentCore Evaluations, custom eval runner |
| Logs, metrics, traces | **LLM traces**: prompts, tokens, cost, latency per step, quality scores | OTel GenAI conventions, AgentCore Observability, Langfuse |
| Canary / A-B deploy | Shadow or weighted traffic to new prompt/model; compare eval scores | Gateway weights, AgentCore Optimization A/B |
| Capacity planning | Quotas (RPM/TPM), provisioned throughput, account sharding | Service Quotas, multiple accounts |
| Multi-tenancy | Per-tenant indexes or filters, per-tenant quotas, per-tenant cost | Metadata filters, gateway virtual keys |

---

## 5. Sample monorepo layout

One repo, several deployable services, shared libraries, infra as code next to the code. Python services, CDK for infra.

```
ai-platform/
├── README.md
├── pyproject.toml / uv.lock          # workspace; each service pins its own deps
├── Makefile                          # make test, make eval, make deploy ENV=dev
│
├── services/                         # ── deployable units (one container/Lambda each)
│   ├── chat-api/                     # FastAPI: REST + WebSocket handlers, auth context
│   │   ├── app/
│   │   │   ├── main.py               # app factory, middleware (tracing, tenant)
│   │   │   ├── routes/               # /chat, /sessions, /feedback
│   │   │   ├── schemas.py            # Pydantic request/response models
│   │   │   └── deps.py               # DI: clients built from config, not globals
│   │   ├── Dockerfile
│   │   └── tests/
│   ├── agent-runtime/                # the brain: runs on AgentCore Runtime
│   │   ├── agent/
│   │   │   ├── graph.py              # LangGraph nodes + edges (plan, retrieve, act, answer)
│   │   │   ├── nodes/                # one file per node; pure functions of state
│   │   │   ├── state.py              # typed graph state
│   │   │   └── policies.py           # max steps, tool allow-list, human-approval hooks
│   │   ├── entrypoint.py             # AgentCore runtime handler
│   │   └── tests/
│   ├── ingestion-worker/             # SQS consumer / Step Functions tasks
│   │   ├── pipeline/
│   │   │   ├── parse.py  chunk.py  embed.py  index.py
│   │   │   └── idempotency.py
│   │   └── tests/
│   ├── tools/                        # each tool is its own small service/Lambda
│   │   ├── ticket-create/            # exposed to agents as MCP via AgentCore Gateway
│   │   └── kb-search/
│   └── llm-gateway/                  # gateway config (LiteLLM), not app code
│       ├── config.yaml               # model list, fallbacks, per-tenant budgets
│       └── Dockerfile
│
├── packages/                         # ── shared libraries (imported, never deployed alone)
│   ├── core/                         # settings, logging, errors, tenant context, retries
│   ├── llm/                          # ModelClient interface → gateway; streaming; token count
│   ├── retrieval/                    # Retriever interface, hybrid search, rerank, ACL filters
│   ├── guardrails/                   # input/output checks wrapping ApplyGuardrail
│   ├── memory/                       # MemoryStore interface (AgentCore Memory / DynamoDB)
│   ├── cache/                        # exact + semantic cache over Valkey
│   └── telemetry/                    # OTel setup, GenAI span helpers, cost calculator
│
├── prompts/                          # ── prompts are versioned assets, not strings in code
│   ├── answer_with_context/
│   │   ├── v3.jinja
│   │   └── meta.yaml                 # model, temperature, owner, eval set, changelog
│   └── router/
│
├── evals/                            # ── the AI test suite
│   ├── datasets/                     # golden Q&A, retrieval relevance labels, red-team prompts
│   ├── metrics/                      # faithfulness, answer relevance, recall@k, tool-call accuracy
│   ├── judges/                       # LLM-as-judge prompts + calibration notes
│   ├── run_eval.py                   # runs a prompt/model/route against a dataset
│   └── thresholds.yaml               # CI fails if a score drops below these
│
├── infra/                            # ── CDK app, one stack per plane
│   ├── app.py
│   ├── stacks/
│   │   ├── network_stack.py          # VPC, subnets, VPC endpoints (Bedrock, S3, DynamoDB)
│   │   ├── edge_stack.py             # CloudFront, WAF, API Gateway, Cognito
│   │   ├── data_stack.py             # DynamoDB, Aurora, S3, KMS keys
│   │   ├── knowledge_stack.py        # OpenSearch / KB, ingestion queue, Step Functions
│   │   ├── gateway_stack.py          # LiteLLM on ECS, ElastiCache, Secrets Manager
│   │   ├── agent_stack.py            # AgentCore Runtime, Memory, Gateway targets, IAM
│   │   ├── services_stack.py         # ECS services / Lambdas for chat-api and workers
│   │   └── observability_stack.py    # dashboards, alarms, log retention, trace export
│   └── config/{dev,staging,prod}.yaml
│
├── .github/workflows/
│   ├── ci.yml                        # lint, type-check, unit tests, build images
│   ├── eval.yml                      # on prompt/agent/retrieval changes: run evals, gate on thresholds
│   └── deploy.yml                    # cdk deploy per env; canary weights for new model/prompt
│
└── docs/
    ├── architecture.md               # the plane diagram above
    ├── adr/                          # decisions: why OpenSearch over pgvector, why SQS before agent
    └── runbooks/                     # throttling storm, bad prompt rollback, index rebuild
```

### Why it is split this way

- **services/ vs packages/**: classic rule. Things that deploy and scale on their own are services; things that are shared are libraries. The agent, the API and the ingestion worker scale for different reasons (connections vs tokens vs documents), so they are separate deployables.
- **Every AI dependency sits behind an interface in packages/** (`ModelClient`, `Retriever`, `MemoryStore`, `Guardrail`, `Cache`). That is what lets you swap Bedrock for SageMaker, OpenSearch for pgvector, or mock them in tests.
- **prompts/ and evals/ are first-class folders.** A prompt change is a behaviour change, so it gets a version, an owner and an eval run, like code.
- **Tools are services.** Each tool has its own IAM role and is exposed through the Gateway, so the agent can only do what its tool list and policy allow.
- **infra/ mirrors the planes.** One CDK stack per plane keeps blast radius small and lets you redeploy the agent without touching the network or data.

### The key seam in code (sketch)

```python
# packages/llm/client.py
class ModelClient(Protocol):
    async def chat(self, messages: list[Msg], *, route: str, tenant: str,
                   stream: bool = True) -> AsyncIterator[Token]: ...

# services/agent-runtime/agent/nodes/answer.py
async def answer(state: State, deps: Deps) -> State:
    prompt = deps.prompts.render("answer_with_context", version="v3",
                                 question=state.question, chunks=state.chunks)
    deps.guardrails.check_input(prompt, tenant=state.tenant)          # AI safety
    with deps.telemetry.span("chat", model_route="answer-default"):    # OTel GenAI span
        text = await collect(deps.llm.chat(prompt, route="answer-default",
                                           tenant=state.tenant))       # gateway handles fallback
    deps.guardrails.check_output(text, grounding=state.chunks)
    return state.with_answer(text)
```

The node knows *what* it wants (a route name, a prompt version); the gateway and config decide *which* model and *how* to retry. That separation is the whole point.

---

## 6. Scaling, resilience, cost and latency

**Scaling**
- Stateless API and workers on Fargate/Lambda scale on queue depth and connections; agent sessions run isolated on AgentCore Runtime.
- The real ceiling is **model quota (RPM/TPM)**, not CPU. Plan for it: cross-region inference for throughput, provisioned throughput for steady load, separate AWS accounts for hard isolation.

**Resilience**
- Queue before the model; DLQ for poison messages; idempotent workers.
- Gateway fallback to a second model on throttling or errors; backoff and retries still apply.
- Cross-region inference adds capacity but AWS is explicit it is **not** a disaster-recovery mechanism.
- Agent loops need hard limits: max steps, max tokens, timeouts (a Lambda-based orchestrator is capped at 15 minutes).

**Cost and latency levers (cheapest first)**
1. Cache: exact → semantic → Bedrock prompt caching for long repeated prefixes (AWS cites up to 85% lower latency and up to 90% lower input-token cost on supported models).
2. Smaller model by default, route hard questions to a bigger one.
3. Trim context: better chunking and reranking beat stuffing 20 chunks.
4. Stream tokens so time-to-first-token feels fast.
5. Track cost per tenant and per feature from trace token counts.

**Vector store choice (AWS guidance, short version)**
- OpenSearch: hybrid keyword + vector, low latency, hot data.
- Aurora pgvector: you need SQL joins with vectors.
- S3 Vectors: billions of vectors, cheap, sub-100 ms is fine; can tier with OpenSearch.
- MemoryDB / Valkey: very low latency, e.g. semantic cache.
- Neptune Analytics: GraphRAG.
- Bedrock Knowledge Bases: managed ingestion + retrieval on top of most of the above.

---

## 7. Observability: two layers

| Layer | Question | Signals |
|---|---|---|
| System | Is it up and fast? | p50/p95 latency, error rate, queue depth, throttles, CloudWatch alarms, X-Ray traces |
| AI | Is it right, safe and affordable? | tokens in/out, cost per request, time-to-first-token, retrieval hit quality, guardrail blocks, eval scores, user feedback |

Use one trace ID across both (more in [AgentCore observability](../observability/agent-core-observability.md) and [tracking every LLM request](../observability/tracking-every-llm-request.md)). OpenTelemetry's GenAI conventions name the spans (`chat`, `embeddings`, `invoke_agent`, `execute_tool`) and attributes (`gen_ai.request.model`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`). Chat and embeddings are mature; agent and tool spans are still in development, so check the current spec.

---

## 8. CI/CD with an eval gate

1. PR opens → lint, types, unit tests (mocked `ModelClient`, `Retriever`).
2. If `prompts/`, `agent/`, `retrieval/` or gateway config changed → run `evals/run_eval.py` on the golden set against staging models; fail if below `thresholds.yaml`.
3. Merge → `cdk deploy` to dev → staging.
4. Prod: new prompt/model goes out at a small traffic weight; compare online quality and cost; promote or roll back by flipping config, not by redeploying code.

---

## 9. Security checklist

- IAM role per service and per tool; the agent role cannot call what its tools don't expose.
- Secrets in Secrets Manager; KMS on S3, DynamoDB, OpenSearch.
- VPC endpoints so Bedrock/S3/DynamoDB traffic stays private.
- Document ACLs stored as chunk metadata and enforced as **retrieval filters**, not in the prompt.
- Treat retrieved text and tool output as untrusted input (indirect prompt injection); guardrails on both sides; human approval for risky tool actions.
- Audit log of every tool call (who, what, args, result).

---

## 10. Interview angles

- "Design a RAG chatbot for 10k enterprise users" → draw the planes, then go deep on ingestion idempotency, hybrid retrieval, per-tenant ACL filters, cache, and the eval gate.
- "Your Bedrock calls are throttling at peak" → queue + backpressure, gateway fallback, cross-region inference, provisioned throughput, account sharding, caching.
- "How do you ship a prompt change safely?" → versioned prompt, eval run in CI, weighted rollout, trace-based comparison, instant config rollback.
- "Where do classic and AI design differ?" → the model is non-deterministic and quota-bound, so you add evals as tests, guardrails as validation, and token budgets as rate limits.

---

## Sources

- [AWS Well-Architected Generative AI Lens](https://docs.aws.amazon.com/wellarchitected/latest/generative-ai-lens/generative-ai-lens.html)
- [Announcing the updated Generative AI Lens (agentic preamble, scenarios), Nov 2025](https://aws.amazon.com/blogs/architecture/announcing-the-updated-aws-well-architected-generative-ai-lens)
- [Guidance for Agentic AI Operational Foundations on AWS](https://docs.aws.amazon.com/solutions/agentic-ai-operational-foundations-on-aws/)
- [Generative AI Application Builder on AWS: architecture overview](https://docs.aws.amazon.com/solutions/latest/generative-ai-application-builder-on-aws/architecture-overview.md)
- [What is Amazon Bedrock AgentCore](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/what-is-bedrock-agentcore.html)
- [Guidance for Multi-Provider Generative AI Gateway on AWS](https://docs.aws.amazon.com/solutions/multi-provider-generative-ai-gateway-on-aws/)
- [Implementing resilience patterns with Amazon Bedrock and an LLM gateway](https://aws.amazon.com/blogs/machine-learning/implementing-resilience-patterns-with-amazon-bedrock-and-llm-gateway/)
- [Optimize LLM response costs and latency with effective caching](https://aws.amazon.com/blogs/database/optimize-llm-response-costs-and-latency-with-effective-caching)
- [Bedrock prompt caching](https://docs.aws.amazon.com/bedrock/latest/userguide/prompt-caching.html)
- [Choosing an AWS vector database for RAG: options](https://docs.aws.amazon.com/prescriptive-guidance/latest/choosing-an-aws-vector-database-for-rag-use-cases/vector-db-options.html)
- [Use the ApplyGuardrail API](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-use-independent-api.html)
- [Implementing Microservices on AWS (whitepaper)](https://docs.aws.amazon.com/whitepapers/latest/microservices-on-aws/microservices-on-aws.html)
- [OpenTelemetry GenAI semantic conventions explained (Dynatrace)](https://www.dynatrace.com/news/blog/opentelemetry-genai-semantic-conventions/)

## Notes

- **Not verified:** the GitHub sample code for the Agentic AI Operational Foundations guidance was not read, so the monorepo layout in section 5 is my own synthesis, not a copy of AWS's.
- **Added by me:** the code sketch, the folder names, the eval gate thresholds file and the interview angles.
- AgentCore adds services often; check the AgentCore docs for the current list before an interview.

---

[Production](./README.md) · [AI Engineering](../README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
