# Deploy an agent with AgentCore

The hands-on path from a local LangChain agent to a running AgentCore runtime, and the monitoring ideas it prepares. Setup-heavy, so most of this note is prerequisites and traps.

**Read first:** [AgentCore overview](./agent-core.md), [Runtime](./agent-core-runtime.md), [Production failure modes](../../frameworks/langchain/production-failure-modes.md). See the [learning path](../../learning-tree.md#the-learning-path).

**Source:** FDE course technical session, 2026-07-28.

```mermaid
flowchart LR
    A["1. Prerequisites"] --> B["2. Local agent works"]
    B --> C["3. Scaffold an AgentCore project"]
    C --> D["4. Move code, set dependencies"]
    D --> E["5. Run locally in dev mode"]
    E --> F["6. Set keys and AWS target"]
    F --> G["7. Validate, dry run, deploy"]
    G --> H["8. Invoke by ARN, then monitor"]
```

## 1. What AgentCore gives you

In this course "harness" means everything around the model: tools, memory and the tool loop (the loop of tool calls you wrote counts too). LangChain is the orchestrator, not the harness. AgentCore is AWS's packaged harness, so you do not build each part.

| Layer | What AWS provides |
| --- | --- |
| Models | Bedrock models (Claude, Amazon Nova and others), or **bring your own model**, which the class did |
| Tools | MCP server hosting, a browser, a code interpreter, web search, inline functions |
| Memory | Short-term, long-term, user preference memory |
| Knowledge | Managed RAG ([knowledge bases](./knowledge-bases.md)) |
| Runtime | A small isolated machine (microVM) per session |
| Identity | Auth for inbound callers and outbound tools |
| Observability | CloudWatch and OpenTelemetry |
| Evaluation | LLM as judge and A/B tests |

**Why this tool for learning:** monitoring needs something deployed, and AgentCore turns your virtual environment into a container for you, so you skip writing a Docker file. You still need to learn Docker later ([deployment and CI/CD](../../production/deployment-and-cicd.md)). If a client is on Azure or GCP, use their equivalent (Cloud Run on GCP).

## 2. Prerequisites

| Check | Command idea | Trap |
| --- | --- | --- |
| Node.js and npm | `node --version`, `npm --version` | AgentCore and CDK install through npm |
| AWS CLI and a login | `aws login`, then `aws sts get-caller-identity` | The second command also shows your 12-digit account ID, needed later |
| Region | `aws configure set region us-east-1` | Use one region everywhere, and the same one in the target file |
| Python | 3.11 or 3.12 recommended | 3.14 and 3.9 caused problems. AgentCore builds its own environment, so the system version matters less |
| `uv` | Package manager used by the scaffold | |
| AgentCore CLI and CDK | `npm install` both, then check versions | **Windows** uses `agentcore.cmd`. **Mac** uses `agentcore` with no `.cmd`. A "command not found" means the install did not finish |
| AWS account credits | | New accounts get credits. Some UPI-only sign-ups did not get AgentCore access. A `+alias` on a Gmail address counts as a new account for sign-up |

Windows tip: if your folder path has a space, map a short drive letter to it first and work from there.

## 3. The steps

1. **Run the local agent first.** The agent (Redis-backed memory, tools) must work with plain `python agent.py` before anything else. Fix keys here, not later.
2. **Scaffold** a new AgentCore project folder with the CLI. It creates an app folder with a `pyproject.toml`, an agent entry file, a model loader, and CDK and config files.
3. **Move your agent file** into the scaffold's agent folder, and replace the `pyproject.toml` project and dependencies with yours (Python at least 3.10). Make sure your list includes the AgentCore SDK, LangChain core, Redis, LangSmith and OpenTelemetry packages.
4. **Run `uv sync`** inside the agent folder, then `agentcore validate` (or the equivalent) from the project root.
5. **Run in dev mode** (`agentcore dev`, with a logs flag). It starts a local server, normally on port 8080. Open a second terminal, set a session ID, and send a test request. "Method not allowed" usually means the server is not up yet or another app holds port 8080.
6. **Set keys and target.**
   - Put keys (model key, Redis URL, LangSmith key and project name, tracing flag) in the project's AgentCore config under the runtime's environment variables. The instructor kept a `.env` for local runs only and told students not to leave a local env file in the deploy folder.
   - Put your account ID and region in the AWS target file.
7. **Dry run, then deploy** with the deploy command and the default target. Say yes to the CDK and CloudFormation prompts. A first deploy bootstraps resources and is slow.
8. **Invoke by ARN.** The deploy returns the runtime ARN. Add it to your test client, set a session ID, and send a request. Later sessions hit it with Locust, a load tool, to produce traffic worth monitoring.

Remember: delete or stop what you deployed when you finish, because it uses credits.

## 4. Troubleshooting seen in the session

| Symptom | Likely cause and fix |
| --- | --- |
| Import error on the MCP shared-context module | A dependency mismatch (Python 3.14). Add a compatible MCP version with `uv add`, then `uv sync` |
| `uv sync` fails | Run it in the agent folder inside the app folder, not the project root |
| "No AWS region configured" or a US-East error | The region in the target file does not match your CLI region |
| Key not found at run time | The key is in the wrong place. Use the AgentCore config, and delete a stale local env file |
| "API key not valid" | A bad or restricted model key. Make a new one, or switch to OpenRouter by changing the LLM definition |
| "Model no longer available to new users" | A Gemini version was retired. Try a current Flash or Flash-Lite model |
| Deploy fails on service quota | The account hit its AgentCore runtime limit. Delete an old runtime, then redeploy |
| Deploy fails after a failed attempt | Delete the old deployment, then deploy again |
| Telemetry errors | `uv add` the AWS OpenTelemetry distro, then `uv sync` |

## 5. Why monitoring comes next

A normal program is traced with a logger. OpenTelemetry (OTel) does the same job in a standard shape.

| Term | Meaning |
| --- | --- |
| **Log** | One event, the lowest level (for example "history loaded") |
| **Span** | One block of work, such as one `llm.invoke`, with a start time, end time, span ID and parent span ID |
| **Trace** | One whole request and response, made of spans |
| **Metric** | Logs and spans aggregated into counts, rates and charts |
| **Instrumentation** | A package that knows a library (an LLM client, HTTP) and records its spans, such as token counts |
| **SDK and exporter** | The SDK adds trace IDs and service info. The exporter sends data to a **collector** (CloudWatch, LangSmith and others) |

OTel runs next to your code and captures events, so your code does not change. This session used LangSmith for traces because the model was not a Bedrock model, and CloudWatch for the runtime view. Dashboards and diagnosing by layer are in [Observability](../../observability/notes.md).

## Quick Q&A

| Question | Answer |
| --- | --- |
| What is a harness? | Tools, memory and the loop around the model |
| What does AgentCore deploy? | Your code in a managed container on a per-session microVM |
| Which key goes where? | Local runs in `.env`, deployed runs in the AgentCore config |
| Trace vs span? | A trace is one request. Spans are the steps inside it |
| Why LangSmith if CloudWatch exists? | The model was external, so LangSmith traces the chain and tools |

## Notes

- **Corrected:** none. The session's claim that AgentCore removes Docker is true only for creating the image. You still manage the container's cost and limits.
- **Added by me:** the stage diagram, the layer table, the symptom table and the "stop what you deployed" reminder.
- **Not verified:** exact CLI flag names (`agentcore dev --logs`, the deploy target flag, the confirm flag) were garbled in the transcript, so run `agentcore --help`. Package versions and model availability change often.
- **Left out:** API keys and account IDs. Never store them in notes. Also left out: individual troubleshooting chats.
- **Gap:** the monitoring demo itself (hitting the ARN with Locust and reading CloudWatch) was postponed to the next session.

---

[Amazon Bedrock and AgentCore](./README.md) · [Home](../../../README.md)
