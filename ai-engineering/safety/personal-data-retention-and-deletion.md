# Personal data in AI apps: retention, deletion and tenant isolation

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

*Prerequisite for [sessions and memory at scale](../production/sessions-and-memory-at-scale.md). Question this note answers: an AI app copies a user's words into many places. Which places, how long may each copy stay, and what does "delete my data" have to reach?*

## Why it matters to me

Nothing else in this repo covers the privacy side of storing chats and memories, and every FDE design review asks about it. My ServiceNow tickets hold employee names, phone numbers and sometimes health details from leave requests. A hospital client will ask how long prompts are kept, whether the model provider keeps them, and how a patient's erasure request reaches my vector index. In India the DPDP Rules now set deadlines for that. I want the plain picture before I design the storage.

**Read first:** [sessions and conversation state](../agents/05-memory/08-sessions-and-conversation-state.md), [user preferences and long-term memory](../agents/05-memory/09-user-preferences-and-long-term-memory.md), [database-level permissions](./database-level-permissions.md) (row-level security).

**Sources:** [PIB backgrounder on the DPDP Rules, 2025](https://pib.gov.in/PressReleasePage.aspx?PRID=2190655), [OpenAI conversation state guide](https://developers.openai.com/api/docs/guides/conversation-state) (retention of stored responses), [Claude prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) (cache isolation), [Claude memory tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool) (security considerations), [GDPR erasure in LLM memory and vector databases](https://tianpan.co/blog/2026/04/20/gdpr-llm-memory-erasure-vector-database) (Tian Pan, April 2026). Read 23 December 2026. This is an engineer's summary, not legal advice; the client's lawyers decide what applies.

## 1. Where a user's words end up

One chat message can be copied into ten places. A deletion that misses one of them hasn't deleted anything.

| Copy | Example | Easy to forget? |
| --- | --- | --- |
| Message store | Postgres `messages` row | No |
| Hot cache | Redis list of recent messages | Yes, until the TTL runs out |
| Conversation summary | Summary text that quotes the message | Yes |
| Long-term memory | A memory item extracted from it, and its **embedding** | Yes. Embeddings of personal data are still personal data; the cited article reports research recovering much of the original text from sentence embeddings |
| Trace store | LLM span with full input messages | Yes |
| Application logs | A debug line that printed the prompt | Very |
| Provider side | OpenAI stored responses (30 days by default unless `store: false`), Conversations objects (no 30-day limit) | Yes |
| Analytics and eval sets | A conversation copied into a golden set | Very |
| Backups and replicas | Nightly snapshot | Expire on their own schedule |
| Fine-tuning data or weights | A model trained on chats | Can't be removed except by retraining, so keep personal data out |

## 2. The rules in plain words

| Law | What it means for the design |
| --- | --- |
| **GDPR (EU)** | Right to erasure (Article 17), storage limitation, data minimisation. Respond to requests within a month as a rule |
| **India: DPDP Act 2023 and DPDP Rules 2025** | Rules notified 14 November 2025 with an 18-month phased rollout. People can ask for access, correction and erasure; requests must be answered within 90 days. Breaches must be told to affected people without delay. Storage limitation is a core principle. Consent Managers must be Indian companies |
| **HIPAA (US healthcare)** | Protected health information only with a business associate agreement, minimum necessary use, audit logs of who accessed what |

What this turns into in engineering terms:

1. **Purpose and retention per store.** Write it down: messages 1 year, hot cache 24 hours, traces with content 30 days, memories until deleted or unused for 180 days.
2. **One deletion job that knows every copy.** Keyed by `user_id` (and `tenant_id`), it deletes or tombstones in every store in section 1, then records "erasure requested at, confirmed at" per store.
3. **Tombstone, then physically delete on a short, written schedule.** Many vector indexes soft-delete and compact later; until compaction the data is still there. Keep that window short and documented.
4. **Provider settings checked.** Stateless APIs or `store: false`, zero-data-retention agreements where offered, and the provider's own retention in the contract.
5. **Minimise before storing.** Redact identifiers before embedding and before tracing, keep sensitive categories out of memory unless the product needs them and the user agreed.

## 3. Tenant isolation (multi-tenancy)

In a B2B product, the worst bug is company A seeing company B's data. With AI, leakage can come through retrieval, memory, caches or traces.

| Layer | How to isolate |
| --- | --- |
| Database rows | `tenant_id` on every row, Postgres row-level security or per-tenant schemas, tenant id taken from the auth token, never from the request body |
| Vector search | Filter by tenant **inside** the search (metadata filter, partition or per-tenant index). Filtering results afterwards can return zero results or leak through scores |
| Memory namespaces | Build them with a trailing separator (`/tenant/t_7/user/u_42/`), because a prefix search on `/tenant/t_7` also matches `/tenant/t_77` |
| Caches | Tenant and user in every cache key. Provider prompt caches are already separated: Anthropic says organisations never share caches, and on the Claude API caches are also isolated by workspace |
| Files and memory tools | Map the model's paths onto a per-user directory and block traversal (the Claude memory tool docs warn about `/memories/../../secrets.env`) |
| Traces | Tenant attribute on every span, and access control on the trace UI |
| Big or regulated tenants | Their own database or region (a "silo"), while small tenants share ("pool") |

Test it: an eval that asks tenant B's bot about something only tenant A said, run in CI.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Does deleting the message row delete the user's data? | No. Summaries, memories, embeddings, traces, logs, caches and backups hold copies |
| Are embeddings personal data? | Treat them as such. Text can be partly recovered from them |
| DPDP deadline for answering an erasure request? | 90 days |
| How long does OpenAI keep stored responses by default? | 30 days, unless `store: false`; Conversations objects have no 30-day limit |
| Why filter vectors by tenant inside the query? | A post-filter can leak or return nothing; isolation must happen before ranking |
| What is a tombstone? | A "deleted" mark that hides data until a later physical delete |

## Sources and changes

- **From the sources:** DPDP Rules dates, the 90-day response window and the other points from the PIB backgrounder; OpenAI's retention defaults; Anthropic's cache isolation; the memory tool's path traversal warning; the embeddings, tombstone and partition advice from the erasure article.
- **Added by me:** the list of copies, the plain-words table, the five engineering rules, the isolation table, the CI leakage test. GDPR and HIPAA points are general knowledge, not from a source read today.

---

[Safety](./README.md) · [Home](../../README.md)
