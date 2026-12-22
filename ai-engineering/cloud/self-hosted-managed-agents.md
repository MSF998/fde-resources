# Self-hosted Claude Managed Agents: running the agent service on your own infrastructure

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Learn these first:** [Self-hosting agent platforms](./self-hosting-agent-platforms.md). The full order is in the [prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note).

**Source:** [Self-hosted Claude Managed Agents](https://platform.claude.com/docs/en/managed-agents/self-hosted), Anthropic (Claude Platform docs), no date shown. Also read the linked pages [Differences from the hosted service](https://platform.claude.com/docs/en/managed-agents/self-hosted/differences) and [Data and access](https://platform.claude.com/docs/en/managed-agents/self-hosted-data-and-access). Found via The Daily Diff (tdd.cat), 18 December 2026.

**Read first:** [Agent Core Runtime](./amazon-bedrock/agent-core-runtime.md), [Harness Engineering](../agents/07-harness/01-what-a-harness-is.md#1-what-a-harness-is)

Claude Managed Agents is Anthropic's hosted service for running agents: it holds the agent loop, the sessions and their history, and runs tools in sandboxes. The self-hosted version lets a company run that whole service in its own cloud account or data center, with the same API, so the SDK and the `ant` CLI work unchanged. The model still runs at Anthropic or at a provider the company picks. This is the question many enterprise clients ask first: "where does our data live, and who runs it?"

## Three ways to host it

Managed Agents has two parts you can host: **sandboxes** (containers or VMs where tools run commands and edit files) and **the service** (API, agent loop, storage).

| Option | Sandboxes | Service | Model |
| --- | --- | --- | --- |
| Cloud sandboxes (default) | Anthropic | Anthropic | Anthropic |
| Self-hosted sandboxes | You | Anthropic | Anthropic |
| Self-hosted Managed Agents | You | You | Anthropic, or a provider you choose |

**Choose full self-hosting when** you must store agents, sessions and history yourself, or you must send model calls to Amazon Bedrock, Claude models on Google Cloud, Microsoft Foundry or your own model gateway. **If you only need tools to run inside your network**, self-hosted sandboxes are enough. Full self-hosting means you run, secure and upgrade the server, its database and the sandboxes yourself.

## The parts of a deployment

| Part | What it does |
| --- | --- |
| Server (`cma-server`) | Serves the API, runs the agent loop, stores agents, sessions and history, calls the inference provider. It never runs shell or file tools |
| Database | PostgreSQL 16 or later. Without one, data lives in memory and a restart erases it |
| Workers | Poll the server for their environment's work queue and run the agent's `bash` and file tools inside sandboxes. Started with `ant beta:worker` or an SDK worker |
| Console | Web UI at the server's address; people sign in through your identity provider |
| Admin CLI (`cma-server-admin`) | Creates environments and their environment keys |

```mermaid
flowchart LR
    App[Your apps, SDK, ant CLI] -->|server API key| S[cma-server: API + agent loop]
    S --> DB[(PostgreSQL)]
    S -->|inference credential| P[Claude API, Bedrock, Google Cloud, Foundry or gateway]
    W[Worker in a sandbox] -->|"polls with environment key"| S
    W --> T[bash and file tools]
```

Work flows from server to workers, but the **workers connect to the server**, never the other way. The Docker Compose stack and the `cma-sandboxes` Helm chart start a worker per session in its own container or pod.

## Three credentials

| Credential | Held by | Used for |
| --- | --- | --- |
| Server API key | Your apps, `ant` CLI, admin CLI | Calling your server (plays the role of a Claude API key) |
| Inference credential | Server only | Model calls to your provider. Apps and workers never need it |
| Environment key | Workers | One environment's work queue and its sessions |

## Security: what becomes your job

- **The shell is real.** The `bash` tool runs with the worker's permissions and network access. The worker does not isolate it; the container or VM does. If you start a worker yourself, run it somewhere disposable that holds nothing you need to protect.
- **Everything Anthropic did for you is now yours:** securing the server, hosting memory stores and detecting unusual usage.
- **One deployment per tenant and per trust level.** Environments inside a deployment do not separate trust: the server API key reaches every environment, and any caller with a role can run sessions in all of them. Separate tenants, and trusted vs untrusted code, need separate deployments with their own database, API key and workers. Inside one deployment, use single sign-on with `developer` and `user` roles and keep the API key for admins.
- **Roles do not limit agent code.** Code an agent runs can call the server with any credential its sandbox holds, and an environment key can read and post into every session in its environment. So run each session in its own sandbox and keep the environment key out of it.
- **Dynamic workflows run outside the sandbox.** This beta feature is on by default and runs agent-written scripts inside the server's own process. Decide deliberately whether to keep it on.

## What data leaves the building

- Each model call carries the conversation so far: prompts, tool inputs and tool results.
- With the Claude API as provider, calls also carry session, agent and environment IDs as headers (no names or content). No setting turns them off; other providers never get them.
- A fixed `metadata.user_id` of `cma-server` is sent to the Claude API, Foundry and Claude-format gateways, and can be changed. A gateway must accept this field or every model call fails.
- Logs go to standard error and are collected by your platform. Traces and metrics are off until you set OpenTelemetry variables.
- Model-reply records (IDs, and with SSO possibly people's identifiers, no conversation content) are kept 45 days by default; set `store.model_request_retention_days` to `0` to stop them. Sessions are kept until you delete them, and deletes do not reach backups or exported logs.
- Anthropic has no remote access to the server or its logs.
- The API listens on `127.0.0.1:8400` by default. The egress gateway listener speaks plain HTTP and returns stored credential values, so only the gateway should reach it.

## Differences from the hosted service

| Area | On your server |
| --- | --- |
| Not available | Cloud environments (400), Messages API (404), webhooks, session outcomes, prebuilt `docx`/`pdf`/`pptx`/`xlsx` skills, dreams |
| Off until configured | MCP servers, Git repositories, web tools, environment-variable credentials, Files API |
| Empty start | No import of agents, skills, vault credentials, memory stores or past sessions; recreate them and update IDs |
| Stalls | A session with no worker polling its environment stalls with no error at the first tool call that needs one |
| Load | List requests can be held up to 60 s and return 529; retry after `retry-after-ms` |
| Tool results | Long custom tool results are cut without warning; MCP results over 8 MiB are refused |
| Secrets | Archiving a vault credential may leave the secret in your secret manager; check the log and delete it yourself |
| Only here | Choice of inference provider, single sign-on via OpenID Connect, your own secret manager, signed per-agent tokens for MCP calls |

## Getting started (as the page describes it)

1. Get access to the download through your Anthropic account team.
2. Follow the quickstart to start a server and run a first session.
3. Read the `operator-guide.md` in each release archive.

The server is under its own software licence agreement.

## What this means for an FDE

1. **Start the data-residency talk with the hosting table.** Ask whether the client needs only tools inside their network (self-hosted sandboxes) or also storage and model routing (full self-hosting). The second costs much more to run.
2. **Plan deployments by trust level, not by team.** Separate deployments for tenants and for trusted vs untrusted code; one deployment with many environments is not isolation.
3. **Treat the worker's sandbox as the security boundary.** Least privilege network and files, one sandbox per session, no environment key inside it.
4. **Make a migration checklist.** Recreate agents, skills, vaults and memory stores; switch on MCP, Git, web tools and Files API before creating agents; remove calls to unsupported APIs.
5. **Monitor for silent failures.** Alert on sessions with no worker, truncated tool results and 529s on list calls.
6. **Review dynamic workflows and retention settings with the client's security team** before go-live.

**Interview line:** "For a regulated client I separate three things: where tools run, where sessions are stored, and where the model runs. Self-hosted Managed Agents puts the first two in their account and lets them route the model to Bedrock or a gateway, but then isolation, retention and upgrades are their job, with one deployment per trust level."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What can you host yourself? | Sandboxes only, or sandboxes plus the service (API, agent loop, storage) |
| Does the model run on your servers? | No. It runs at Anthropic or a provider you pick, such as Bedrock or a gateway |
| What isolates the `bash` tool? | The container or VM the worker runs in, not the worker itself |
| Why one deployment per trust level? | The server API key and roles reach every environment in a deployment |
| What happens with no database? | Data is kept in memory and lost on restart |
| Who connects to whom? | Apps and workers connect to the server; the server never connects to a worker |

## Sources and changes

- **From the article:** everything above unless marked, taken from the main page and its "Differences" and "Data and access" pages.
- **Added by me:** the diagram, the FDE section and the interview line. The comparison with AgentCore is only implied by the "Read first" link.
- **Left out:** links to Kubernetes, Docker Compose and configuration details, which sit on other pages.

---

[Cloud](./README.md) · [Home](../../README.md)
