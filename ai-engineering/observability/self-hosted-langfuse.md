# Self-hosted Langfuse: an audit trail for every prompt on your own server

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Learn these first:** [Self-hosting observability](./self-hosting-observability.md). The full order is in the [prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note).

**Source:** [An audit trail for every prompt](https://conn3x.org/blog/an-audit-trail-for-every-prompt), James Conway, Conn3x blog, 16 December 2026. Found via The Daily Diff (tdd.cat), 2026-12-16.

**Read first:** [Observability and cost attribution](../production/applied-ai-06-productionization-and-gotchas.md#observability-and-cost-attribution), [Observability notes](./notes.md#key-concepts).

A support bot tells a customer their refund was approved, and it was not. To investigate you need what the model was sent, what it answered, and whether it has done this before. If those records live in a vendor dashboard, getting them takes a support ticket. The article shows how to run Langfuse, the open-source LLM tracing platform, on a single server you control, so every call is a searchable record you can filter by user, day or cost. It is written around Conn3x's own deployment module (a "circuit"), but the architecture and the lessons apply to any self-hosted Langfuse.

## What runs where

Langfuse 4 has four parts of its own and relies on two shared services.

| Component | Port (loopback only) | Job |
| --- | --- | --- |
| langfuse-web | 3000 | Receives traces, serves the UI (telemetry off) |
| langfuse-worker | 3030 | Moves queued events into ClickHouse |
| ClickHouse 26.8 LTS | 8123, 9000 | Stores the traces |
| MinIO (Chainguard build) | 9002 | Stores raw events |
| PostgreSQL | shared service | Users, projects, API keys |
| Valkey (Redis-compatible) | shared service | The queue, set to `noeviction` so queued work is never dropped |
| Caddy | public | Reverse proxy to `127.0.0.1:3000`, adds TLS |

Services run under Podman as systemd units, pinned by tag and digest. Nothing but the proxy listens outside loopback.

```mermaid
flowchart LR
    App[Your app with Langfuse SDK] -- OTLP --> Caddy
    GW[LiteLLM gateway] -- OTLP --> Web
    Caddy --> Web[langfuse-web :3000]
    Web --> Q[Valkey queue]
    Q --> Worker[langfuse-worker]
    Worker --> CH[ClickHouse: traces]
    Worker --> S3[MinIO: raw events]
    Web --> PG[PostgreSQL: users, projects, keys]
```

## Sizing and setup

- **Memory:** one 4 GB host runs everything, including PostgreSQL and Valkey. The stack settles at about 2.0 to 2.3 GB. The installer refuses to proceed below 3,500 MiB free. Langfuse's own guidance for real traffic on one VM is 4 cores and 16 GB, so treat 4 GB as a small-team or pilot size.
- **First install:** about 3.6 GB of images plus database migrations, three to four minutes on a fresh 4 GB host.
- **Config:** an OpenTofu configuration with four sensitive variables (database password, Valkey password, admin password, Langfuse secret key), passed as `TF_VAR_` environment variables, never written to files. It creates the database user, the organisation, the project, the owner account and a project key pair, and turns sign-up off.
- **Apps connect** with three environment variables: `LANGFUSE_BASE_URL`, `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY`.

### Internal keys: back them up separately

On first install the host generates the internal secrets (session signing, the API-key hashing salt, the encryption key for stored provider keys, the ClickHouse and MinIO passwords) from `/dev/urandom` into a root-only `keys.env` file. They never appear in plans, state or CI logs. The catch: if you restore the database without this file, the API keys stop working and stored secrets cannot be decrypted. Back it up, but separately from the database.

## How traces get in

- **SDK traces:** Langfuse 4 takes OpenTelemetry at `/api/public/otel/v1/traces`, which current Python and JavaScript SDKs use. The older `/api/public/ingestion` endpoint and v1 traces API are refused on new Langfuse 4 installs, so old integrations need migrating.
- **Through a LiteLLM gateway:** the gateway can trace every call it routes. Its config points at `http://127.0.0.1:3000` with a separate gateway key pair. It must use the OpenTelemetry integration; LiteLLM's older `langfuse` callback does not work with Langfuse 4.

A trace holds the prompt, the response, token counts, cost and latency.

### What actually gets stored

| Setup | Prompt and response in Langfuse |
| --- | --- |
| LiteLLM with `log_prompts` off (default) | Shown as `"redacted-by-litellm"`; model, tokens, cost and timing still recorded |
| LiteLLM with `log_prompts` on | Full prompt and response |
| LiteLLM with `log_prompts` on and the Presidio guardrail | The masked prompt, such as `<PERSON>` in place of a name |
| Your own SDK traces | Full content by default |

The author tested the gateway path on an 8 GB Ubuntu host running LiteLLM, Presidio and Langfuse together; each request appeared as a generation within seconds.

## Testing it did

On 4 GB hosts with Ubuntu 24.04, Debian 13, Rocky Linux 10 (SELinux enforcing) and Fedora 44:

- A second plan showed no changes, and the health check answered.
- Sign-up was refused.
- A trace sent over OTLP was readable through the API within three seconds.
- A wrong secret key got `401`.
- Traces survived service restarts and reboots.
- Ports 3000 and 9002 did not answer from outside the host.

One surprise: Rocky's cloud image runs Cockpit on port 9090, the port Langfuse's Compose file gives MinIO, so MinIO moved to 9002.

## Risks and limits

- **The trace store is a copy of everything users typed,** customer details included. Keep sign-up off, keep the invite list short, and decide what Presidio masks before data reaches Langfuse.
- **MinIO's upstream repository was archived in April 2026.** The setup uses Chainguard's AGPL v3 build pinned by digest; Langfuse also documents SeaweedFS, not yet supported here. Treat this as a maintenance risk.
- **No TLS on the host itself:** you must put Caddy (or another proxy) in front.
- **No direct media uploads** from SDKs, because MinIO is loopback-only. Text traces work.
- **No backups included.** PostgreSQL, the ClickHouse and MinIO volumes and `keys.env` all need backing up.
- **Licensed features and LLM-based evals** must be configured by hand.
- **Upgrades between Langfuse versions were not tested.**
- The article gives no retention policy, deletion process or compliance certification, and no dollar costs (only 4 GB RAM minimum and ClickHouse storage that grows with traffic).

## What this means for an FDE

1. **Offer self-hosted tracing when data cannot leave the client.** Regulated clients (health, finance) often refuse a SaaS trace store; this is a credible one-box pilot that scales up to Langfuse's 16 GB guidance.
2. **Decide prompt logging per use case, in writing.** Full prompts help debugging and audits but create a sensitive data store. Default to masked prompts (gateway plus PII masking) and turn on full logging only where the client agrees.
3. **Route LLM calls through a gateway** so tracing, masking, limits and cost tags are set in one place instead of in every app.
4. **Standardise on OpenTelemetry.** It is the only ingestion path Langfuse 4 accepts on new installs, and it keeps the backend swappable.
5. **Write the runbook before go-live:** separate backups for the key file, a retention and deletion policy (the article leaves this to you), and an upgrade test.
6. **Lock it down:** loopback-only services, a TLS proxy, sign-up off, a short access list, and port checks against host services.

**Interview line:** "For a client that cannot send prompts to a SaaS vendor, I would self-host Langfuse behind a proxy, send traces over OpenTelemetry through a LiteLLM gateway that masks PII first, and treat the trace store and its key file as sensitive data with their own backups and retention."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Why self-host tracing? | So every prompt and response is a searchable record on infrastructure you control, not behind a vendor's support queue |
| What does Langfuse 4 need? | Web and worker services, ClickHouse for traces, S3-compatible storage (MinIO), PostgreSQL and a Redis-compatible queue |
| How small can it run? | 4 GB RAM for a pilot (about 2 to 2.3 GB used); Langfuse suggests 4 cores and 16 GB for real traffic |
| Which ingestion path? | OpenTelemetry at `/api/public/otel/v1/traces`; the old ingestion API is refused on new installs |
| Are prompts stored? | Depends: LiteLLM redacts by default, your own SDK keeps full content, Presidio can mask before storage |
| Biggest operational gotcha? | The generated key file: restore the database without it and keys and stored secrets are unusable |

## Sources and changes

- **From the article:** everything above unless marked.
- **Added by me:** the mermaid diagram, the "What this means for an FDE" section, the interview line and the Q&A wording. I left out the vendor's own install commands and module names and kept the architecture and lessons.

---

[Observability](./README.md) · [Home](../../README.md)
