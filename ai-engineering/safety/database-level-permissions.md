# Database-level permissions: making the database itself refuse what an agent must not do

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Needed for:** [PR #43](./mcp-inside-mysql.md) (MCP inside MySQL)
**Read first:** [Authorising agent actions](./authorising-agent-actions.md), [pgvector in production: Supabase specifics](../rag/pgvector-in-production.md#5-supabase-specifics), [Adversarial testing: defences](../evals/adversarial-testing.md#defences)

*Question this note answers: how do database accounts, grants, views and stored routines work, why do DEFINER routines open holes, and why is a rule enforced in the database stronger than one in the MCP server?*

## 1. Accounts and roles

In MySQL an **account** is a user name plus the host it may connect from: `'mcp_agent'@'10.0.%'` is a different account from `'mcp_agent'@'localhost'`. Each account authenticates (password, certificate, or a plugin) and then holds **privileges**. A **role** is a named bundle of privileges (MySQL 8.0 and later; Postgres has had roles for longer). You grant privileges to the role and the role to accounts, so changing one role changes every account that holds it. A MySQL trap: a granted role is **not active** in a session until you set it as a default role (`SET DEFAULT ROLE`) or enable `activate_all_roles_on_login`. `SELECT CURRENT_ROLE();` shows `NONE` until then.

## 2. GRANT and REVOKE

`GRANT` adds privileges, `REVOKE` removes them. Privileges apply at a **level**:

| Level | MySQL syntax | Example use |
| --- | --- | --- |
| Global | `ON *.*` | Admin accounts only. Never for an agent |
| Database | `ON support.*` | Everything in one schema |
| Table | `ON support.tickets` | One table |
| Column | `SELECT (id, status) ON support.tickets` | Hide sensitive columns |
| Routine | `EXECUTE ON PROCEDURE support.close_ticket` | Allow one stored procedure |

Common privileges: `SELECT`, `INSERT`, `UPDATE`, `DELETE` (data), `CREATE`, `ALTER`, `DROP` (schema), `EXECUTE` (routines), `FILE` (read and write server files; never give it to an agent). MySQL has no row-level security, so to limit rows you expose a **view** or a **procedure** instead of the table. Postgres does have **row-level security (RLS)**: policies that filter rows per user. Because privileges sit on roles, one `REVOKE` from a role (say, `EXECUTE` on a procedure) removes that path from every agent account at once.

## 3. Tables, views and stored routines as permission boundaries

| Object | What the caller needs | What it lets you express |
| --- | --- | --- |
| Table | The privilege on the table | All rows of the granted columns |
| View (a saved `SELECT`) | `SELECT` on the view, not the base table (in DEFINER mode) | Only the rows and columns the view's query returns |
| Stored procedure or function | `EXECUTE` on it | A fixed operation with checked inputs, such as "close a ticket only if it is resolved" |

A few procedures plus a few views turn the database into a narrow API: with no privilege on the base tables, the agent cannot run arbitrary SQL against them.

## 4. DEFINER vs INVOKER security

A view or routine runs either with the privileges of the account that **defined** it or of the account that **invokes** it.

| Database | Setting | Default |
| --- | --- | --- |
| MySQL procedures, functions, views | `SQL SECURITY DEFINER` or `SQL SECURITY INVOKER` | DEFINER |
| MySQL triggers and events | Always definer context (no invoking user exists) | DEFINER |
| Postgres functions | `SECURITY DEFINER` or `SECURITY INVOKER` | INVOKER |

DEFINER is what makes views and procedures work as boundaries in section 3: the caller borrows the definer's access for that one object. It is also a deliberate confused deputy ([note 17](./ssrf-and-confused-deputy.md)), so it needs care:

- **The definer's power leaks through anything it defines.** A DEFINER function owned by an admin and callable by the agent reads whatever the admin can read. Name a definer with only the privileges the object needs.
- **Postgres specifics:** new functions are executable by `PUBLIC` (everyone) by default, so revoke that; set a safe `search_path` in the function so a user cannot plant a same-named table; and remember a `SECURITY DEFINER` function usually bypasses RLS (it runs as the owner, and table owners skip RLS unless it is forced), the multi-tenant leak in the pgvector note.
- **[PR #43](./mcp-inside-mysql.md)'s gap:** MySQL raises no table-access event for reads inside stored functions, so the guard's schema allowlist cannot see them, and a view checks `EXECUTE` on the functions it calls against the view's definer, not the caller. The mitigation is pure grants: give MCP accounts `EXECUTE` only on the `mysql_mcp` schema and keep restricted-data functions out of any view they can read.

## 5. Why enforce agent rules in the database, not the MCP server

| Rule lives in | Who it binds | Typical failure |
| --- | --- | --- |
| The prompt | Only a cooperative model | Injection or the model's own judgement |
| The MCP server's SQL validator | Only calls through that server | Another client, a second server, or an agent with a shell ([PR #47](./agent-privilege-escalation.md)) connects directly; text-based checks miss comments, multi-statements and functions with side effects |
| Database grants and a guard on the parsed statement | Every session using that account, whatever client sent it | Gaps the engine cannot see (the stored-function case above) |

The database is where the action happens, so this is the "guard at the execution layer" from the adversarial-testing notes. Keep the MCP-side checks too: they give the agent fast, clear errors, and they protect accounts you do not control. Grants are the first line; a guard like `component_mcp_guard` covers what grants cannot express, such as "read-only even though the account can write", a schema allowlist, a query time limit, and a kill switch. **Audit logs** then answer "which agent ran this statement, for which tool call?". Options: MySQL Enterprise Audit (commercial) or community audit plugins (Percona, MariaDB's `server_audit`); the general query log (complete but heavy); `performance_schema` tables; Postgres `pgaudit`. [PR #43](./mcp-inside-mysql.md) adds statement labels (a comment with tool name and request ID) and groups them into one `performance_schema.mcp_tool_calls` row per tool call. Ship audit records somewhere the agent's account cannot write.

## Worked example

A support agent should read tickets without customer emails and close resolved tickets, nothing else. On MySQL 8.4:

```sql
CREATE ROLE 'agent_support';
CREATE DEFINER = 'ticket_owner'@'localhost' SQL SECURITY DEFINER VIEW support.v_tickets AS
  SELECT id, status, category, created_at FROM support.tickets;   -- no email column
CREATE DEFINER = 'ticket_owner'@'localhost' PROCEDURE support.close_ticket(IN p_id INT)
  SQL SECURITY DEFINER
  UPDATE support.tickets SET status = 'closed' WHERE id = p_id AND status = 'resolved';
GRANT SELECT ON support.v_tickets TO 'agent_support';
GRANT EXECUTE ON PROCEDURE support.close_ticket TO 'agent_support';
CREATE USER 'mcp_agent'@'10.0.%' IDENTIFIED BY '<from the secrets manager>';
GRANT 'agent_support' TO 'mcp_agent'@'10.0.%';
SET DEFAULT ROLE 'agent_support' TO 'mcp_agent'@'10.0.%';
```

An admin runs this (naming another definer needs `SET_ANY_DEFINER`). `ticket_owner` holds only `SELECT` and `UPDATE` on `support.tickets` and `EXECUTE` on the procedure, which MySQL checks for the definer at run time. What the agent's session gets:

| Statement | Result | Why |
| --- | --- | --- |
| `SELECT * FROM support.v_tickets` | Rows, no emails | `SELECT` on the view; view runs as its definer |
| `SELECT email FROM support.tickets` | Error 1142 (command denied) | No privilege on the base table |
| `CALL support.close_ticket(4471)` | 1 row closed if resolved, 0 otherwise | `EXECUTE` granted; the `WHERE` enforces the business rule |
| `DELETE FROM support.tickets` | Error 1142 | No `DELETE` anywhere |
| Same statements from a Python script using `mcp_agent` | Identical results | The rules live in the database, not in the MCP server |

**Interview line:** "I give each agent its own database account and role, expose only views and procedures, keep definers least-privileged, and add a guard for read-only and schema limits. Then the rules hold for every path into the database, not just calls that go through my MCP server."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Why is my granted role not working? | MySQL roles are inactive until set as default or activated |
| DEFINER vs INVOKER? | Runs with the creator's privileges vs the caller's |
| Default in MySQL and Postgres? | MySQL routines and views: DEFINER. Postgres functions: INVOKER |
| How do you limit rows in MySQL? | Expose a view or procedure; MySQL has no row-level security |
| Why not just validate SQL in the MCP server? | Other paths skip it; database grants bind every session |

## Sources

- [Stored Object Access Control](https://dev.mysql.com/doc/refman/8.4/en/stored-objects-security.html), MySQL 8.4 Reference Manual, Oracle
- [Using Roles](https://dev.mysql.com/doc/refman/8.4/en/roles.html), MySQL 8.4 Reference Manual, Oracle
- [CREATE FUNCTION (incl. writing SECURITY DEFINER functions safely)](https://www.postgresql.org/docs/current/sql-createfunction.html), PostgreSQL Documentation

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
