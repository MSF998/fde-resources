# MCP inside MySQL: enforcing agent rules in the database, not the MCP server

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Learn these first:** [Database-level permissions](./database-level-permissions.md). The full order is in the [prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note).

**Source:** [MCP inside MySQL: mysql-mcp-components 1.0.0 and mysql-mcp-server 1.9.0](https://askdba.net/mcp-inside-mysql-mysql-mcp-components-1-0-0-and-mysql-mcp-server-1-9-0/), Alkin Tezuysal, askdba.net, 14 December 2026. Found via The Daily Diff (tdd.cat), 2026-12-18.

**Read first:** [Adversarial testing: defences](../evals/adversarial-testing.md#defences), [MCP: choosing where logic lives](../tools-and-mcp/model-context-protocol/enterprise-servers.md#4-choosing-where-logic-lives), [MCP: tools, resources, prompts](../tools-and-mcp/model-context-protocol/notes.md#3-tools-resources-prompts).

A database MCP server usually guards the data with its own SQL validator, a read-only flag and a schema allowlist. Those rules live only in the MCP server, so anything that connects to MySQL another way skips them. These two releases (shipped 11 December 2026) move the guard into `mysqld` itself: MySQL decides, per session, whether an agent's statement is allowed, whatever client sent it. The overhead measured was about 1 to 2%.

## The two releases

| Release | What it is | Where it runs |
| --- | --- | --- |
| **mysql-mcp-components 1.0.0: `component_mcp_guard`** | Enforces MCP policy inside `mysqld`: kill switch, read-only, schema rules, time limit. Records each tool call in `performance_schema`, status variables and the audit log | MySQL 8.4, 9.7, 26.10 |
| **`component_mcp`** | Serves an MCP Streamable HTTP endpoint from inside `mysqld`; each call runs as the MySQL account its bearer token maps to. Exposes 20 tools with the same names and arguments as mysql-mcp-server | MySQL 26.10 only |
| **`mysql_mcp` SQL tool pack** | Stored procedures behind catalog tools like `list_tables`, `describe_table`, `search_schema` | MySQL 8.0 to 26.10, MariaDB 11.4 and 12.3 |
| **mysql-mcp-server 1.9.0** | The Go MCP server, over the normal MySQL protocol. Adds Streamable HTTP, tool pack detection, guard-aware errors and statement labels | Anywhere MySQL or MariaDB runs |

mysql-mcp-server stays the main product and the only choice on MySQL 8.0, MariaDB and managed cloud databases, which cannot load third-party components. Components only load on the exact MySQL release they were built for.

```mermaid
flowchart LR
    A[Agent] -->|MCP over HTTP| S[mysql-mcp-server]
    A -->|MCP over HTTP, MySQL 26.10| C[component_mcp inside mysqld]
    O[Any other client] -->|MySQL protocol| G
    S -->|MySQL protocol| G[component_mcp_guard inside mysqld]
    C --> G
    G -->|allowed statements| D[(Tables)]
```

Both MCP paths, and any other client using an MCP account, go through the same guard.

## How the guard decides

The guard applies to sessions whose account has the `MCP_USER` privilege and not `MCP_ADMIN`. It decides from privileges at connect time, so a client cannot opt out with connection attributes or SQL comments.

| Setting | Default | Effect |
| --- | --- | --- |
| `mcp.enabled` | ON | OFF refuses new MCP connections and blocks statements on existing ones: a kill switch |
| `mcp.read_only` | ON | Reads only, even if the account has write grants |
| `mcp.deny_system_schemas` | ON | Blocks table access in `mysql` and `sys` |
| `mcp.allowed_schemas` | empty (all) | Limits which schemas' tables MCP sessions can touch |
| `mcp.max_execution_time_ms` | 0 (off) | A SELECT time limit the session cannot raise |

- Read-only uses the **parsed statement class** (a parser decision, not a text filter; that contrast is my wording).
- Schema rules use **table-access events**, so a view over a forbidden table is refused.
- A refusal returns MySQL error 1290 naming the setting, and mysql-mcp-server passes that reason to the agent, so it can adjust instead of retrying blindly.
- Each tool call's statements carry a label comment with the tool name and a request id; the guard groups them into one row per call in `performance_schema.mcp_tool_calls`. That gives per-tool-call audit inside the database.

Grants stay the first line of control. The guard covers what grants cannot express, such as "read-only for this agent even though the account can write".

## Transport and identity

- mysql-mcp-server's HTTP endpoint at `/mcp` listens on loopback by default. Any other address requires a bearer token and TLS.
- With `component_mcp` on 26.10, the endpoint runs on port 33480 with bearer tokens, and each tool call runs as the MySQL account tied to that token. Per-user identity, and so per-user grants and audit, come for free.
- Deployment is a container image that creates the `mcp` account and installs the guard and tool pack on first start (amd64 and arm64), or the server alone via Homebrew, a container or a release binary.

## Cost

On MySQL 26.10.0, Oracle Cloud arm64 VM (16 Ampere OCPUs), 5 alternating pairs with and without the guard, 30-second sysbench runs at 8 threads:

| Workload | Instructions per transaction | TPS |
| --- | --- | --- |
| `oltp_point_select` | +2.21% | +2.00% (range -0.80% to +5.93%) |
| `oltp_read_write` | +0.96% | -0.69% (range -1.90% to +0.84%) |

Within the design budget (about 2.3% of instructions on point select, about 1% of TPS on read/write). The cost hits all traffic, not just MCP sessions, because MySQL sends events to every subscribed component. No amd64 numbers yet.

## Known gaps

- **Reads inside stored functions and triggers are invisible to `mcp.allowed_schemas`.** MySQL raises no table-access event for them, so a function in an allowed schema can return data from a forbidden one. Writes inside functions are still blocked by read-only, and stored procedures are not affected.
- **Views make it worse.** A view checks `EXECUTE` on the functions it calls against its definer, so an MCP account can reach such a function through a view without its own `EXECUTE` grant.
- **Mitigation until MySQL fixes it upstream:** grant MCP accounts `EXECUTE` only on the `mysql_mcp` schema, and keep any view they can read free of calls to functions that read restricted data. The guard's tests will flag when a MySQL release closes the gap.
- Exact-release builds, `component_mcp` on 26.10 only, managed services limited to mysql-mcp-server.

## What this means for an FDE

1. **Enforce data rules where the data is.** A validator in the MCP server protects only that path; a database-level guard (or at least a dedicated least-privilege role) protects every path. This is the "guard at the execution layer" idea from adversarial testing.
2. **Give each agent its own database account** with only the grants it needs, and on MySQL 8.4+ add the guard for rules grants cannot express: read-only, schema allowlist, time limit, kill switch.
3. **Keep the safe defaults** (`read_only` and `deny_system_schemas` ON) and set `allowed_schemas` to exactly what the use case needs.
4. **Use the kill switch in the runbook.** `mcp.enabled = OFF` stops all agent access without touching other applications.
5. **Audit per tool call.** Labelled statements grouped in `performance_schema` let a DBA answer "which agent tool ran this query" without a separate tracing stack.
6. **On managed databases** (RDS, Cloud SQL and similar cannot load components), fall back to mysql-mcp-server plus a tightly scoped read-only user, and close the stored-function gap with grants.
7. **Never expose the HTTP endpoint off loopback** without TLS and a bearer token.

**Interview line:** "If the agent's SQL rules live only in the MCP server, any other connection skips them. I push them into the database: a dedicated MCP account, a guard that enforces read-only and schema limits on the parsed statement, a kill switch, and per-tool-call audit rows, for about 1 to 2% overhead."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Why move the guard into MySQL? | Rules in the MCP server can be bypassed by any client that connects another way; the database sees every session |
| Who does the guard apply to? | Accounts with `MCP_USER` and not `MCP_ADMIN`, decided at connect time |
| How does read-only work? | On the parsed statement class, so it holds even if the account has write grants |
| What does it cost? | About +2% instructions on point selects and under 1% TPS change on read/write in the author's arm64 tests |
| Known bypass? | Reads inside stored functions (and via views) are not seen by the schema allowlist; restrict `EXECUTE` and view contents |
| What about RDS or MariaDB? | Components cannot load there; use mysql-mcp-server with a scoped account |

## Sources and changes

- **From the article:** everything above unless marked.
- **Added by me:** the mermaid diagram, the link to the "guard at the execution layer" idea, the managed-service examples (RDS, Cloud SQL) in point 6, the rest of the "What this means for an FDE" section, the interview line and the Q&A wording.

---

[AI engineering](../README.md) · [Home](../../README.md)
