# Self-hosting observability: what you must know to run your own trace store

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Needed for:** [PR #39](./self-hosted-langfuse.md) (self-hosted Langfuse)

**Read first:** [Observability: key concepts](./notes.md#key-concepts), [Observability and cost attribution](../production/applied-ai-06-productionization-and-gotchas.md#observability-and-cost-attribution), [Network basics for security](../safety/network-basics-for-security.md)

*Question this note answers: what are OpenTelemetry, OTLP, ClickHouse, OpenTofu, Presidio, keys and salts, and retention, and why does each decide whether a self-hosted trace store is safe to run?*

You already know a trace is one request and a span is one step inside it, and that Langfuse records prompts, tokens and cost. [PR #39](./self-hosted-langfuse.md) moves that store onto a server you own. Running it yourself means you also own the plumbing, the database, the secrets and the deletion rules that a SaaS vendor used to handle.

## 1. OpenTelemetry, OTLP and the collector

**OpenTelemetry (OTel)** is a vendor-neutral standard for telemetry: traces, metrics and logs. Your code uses an OTel SDK to create spans. Each span has a name, start and end time, **attributes** (key-value pairs such as `gen_ai.request.model`), a `span_id`, its `parent_id`, and the shared `trace_id` that ties the trace together.

- **Exporter:** the SDK component that sends finished spans somewhere.
- **OTLP (OpenTelemetry Protocol):** the wire format exporters speak, over gRPC (usual port 4317) or HTTP (usual port 4318). Langfuse 4 accepts OTLP over HTTP at `/api/public/otel/v1/traces`.
- **Collector:** an optional middle service. A pipeline inside it has **receivers** (take data in), **processors** (add or drop attributes, sample, filter) and **exporters** (send it on). It lets you mask or sample in one place and switch backends without touching apps.

Why it matters for [PR #39](./self-hosted-langfuse.md): because Langfuse 4 only takes OTLP on new installs, apps that speak OTel can later point at a different backend by changing one URL.

## 2. Row stores vs columnar (OLAP) stores

| | Row store (PostgreSQL) | Columnar store (ClickHouse) |
| --- | --- | --- |
| Layout on disk | All fields of one record together | All values of one column together |
| Good at | **OLTP** (online transaction processing): fetch or update one row, such as a user or an API key | **OLAP** (online analytical processing): scan millions of rows but only a few columns, such as cost per day |
| Writes | Single-row inserts are cheap | Prefers batches; merges parts in the background |
| Compression | Lower (ClickHouse's article cites 1.5 to 3x) | Higher (5 to 10x), because similar values sit side by side |

This is why Langfuse keeps users, projects and keys in PostgreSQL but traces in ClickHouse, and why a queue (Valkey) and a worker batch events before they reach ClickHouse.

## 3. Infrastructure as code: Terraform and OpenTofu

**Infrastructure as code** means describing servers, databases and accounts in files, then letting a tool create them. **Terraform** is the best-known tool; **OpenTofu** is its open-source fork with the same language. The loop is `plan` (show what would change) then `apply` (make it so). A second `plan` showing "no changes" shows the code and the running setup agree, which [PR #39](./self-hosted-langfuse.md) tested.

The tool records what it built in a **state file**. Marking a variable `sensitive` hides it from plan output but does not by itself keep it out of state, so treat state as a secret (OpenTofu can encrypt state). [PR #39](./self-hosted-langfuse.md) avoids the problem by generating the most sensitive keys on the host instead.

## 4. PII masking with Presidio

**PII** is personally identifiable information: names, phone numbers, emails, ID numbers. **Microsoft Presidio** is an open-source SDK with an **analyzer** (finds PII using named-entity recognition, regular expressions, checksums and surrounding context) and an **anonymizer** (replaces what was found, for example with `<PERSON>`). Its own README warns that automated detection cannot guarantee it finds everything. So masking lowers risk; it does not make a trace store non-sensitive.

## 5. Encryption at rest, keys and salts

- **Encryption at rest:** data is encrypted on disk. Disk-level encryption protects against a stolen disk or snapshot, not against someone logged into the running server. **Application-level** encryption (Langfuse's `ENCRYPTION_KEY`, 256 bits) encrypts chosen fields, such as stored LLM provider keys.
- **Hashing with a salt:** Langfuse does not store your API secret keys, only a hash of each key combined with a random `SALT`. To check a request, it hashes the presented key with the same salt and compares.
- **Why losing them loses data:** restore the database with a new salt and every stored hash stops matching, so every app gets `401`. Lose the encryption key and the encrypted fields are random bytes forever. This is why [PR #39](./self-hosted-langfuse.md) says back up `keys.env` separately from the database: together they are a full compromise, apart neither works.

## 6. Retention and deletion

A **retention policy** says how long data is kept; a **deletion policy** says how a specific person's data is removed on request. ClickHouse can drop old rows automatically with a table TTL such as `TTL timestamp + INTERVAL 30 DAY`. Deleting one user's rows is harder in a columnar store (it rewrites data parts in the background), and copies in backups and exported logs survive unless your backup retention also expires them. [PR #39](./self-hosted-langfuse.md) leaves all of this to you.

## Worked example

Illustrative numbers for a support bot: 50,000 traces a day, 6 spans each, about 4 KB of prompt and response text per span.

| Step | Calculation | Result |
| --- | --- | --- |
| Raw data per day | 50,000 × 6 × 4,000 bytes | 1.2 GB |
| 30-day retention, raw | 1.2 GB × 30 | 36 GB |
| Compressed at 5x | 36 ÷ 5 | about 7.2 GB |
| No retention, one year, compressed | 1.2 × 365 ÷ 5 | about 88 GB, and every customer message kept |
| "Cost per user, last 7 days": spans scanned | 300,000 × 7 | 2.1 million |
| Columnar read (user ID, cost, timestamp: about 24 bytes) | 2.1 M × 24 bytes | about 50 MB |
| Row-store read (whole 4 KB rows) | 2.1 M × 4,000 bytes | about 8.4 GB |

Then the disaster drill: you restore PostgreSQL from last night's backup onto a new host, forget `keys.env`, and the installer generates a fresh salt. Every app's `LANGFUSE_SECRET_KEY` now returns `401`, and stored provider keys cannot be decrypted. Fix: restore the original `keys.env` before starting the services.

**Interview line:** "A self-hosted trace store is a copy of everything users typed. I ingest over OpenTelemetry, mask PII before storage, keep traces in a columnar store with a TTL, and back up the salt and encryption key separately from the database, because losing them breaks every API key and every encrypted secret."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is OTLP? | The OpenTelemetry wire protocol exporters use to send spans, over gRPC or HTTP |
| Why ClickHouse for traces? | Analytical queries read a few columns over millions of rows; columnar storage reads less and compresses more |
| What does `plan` with no changes prove? | The infrastructure code is repeatable and matches what is running |
| Does Presidio make traces safe? | It lowers risk; it cannot guarantee finding all PII |
| What happens if you lose the salt? | Stored API key hashes no longer match, so every client gets 401 |
| Why set a TTL? | Unbounded traces grow storage and keep personal data longer than needed |

## Sources

- [Traces](https://opentelemetry.io/docs/concepts/signals/traces/), OpenTelemetry documentation.
- [What is a columnar database?](https://clickhouse.com/engineering-resources/what-is-columnar-database), Mark Needham, ClickHouse.
- [Presidio README](https://github.com/microsoft/presidio), Microsoft.
- [Langfuse self-hosting: environment variables](https://langfuse.com/self-hosting/configuration), Langfuse (SALT, ENCRYPTION_KEY).

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
