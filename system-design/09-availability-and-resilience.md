# Availability and resilience

Measure uptime, stop failures from spreading, keep copies of data and recover without a human.

**You are here:** stage 9 of 10 in the [system design path](./README.md#the-path). Before: [Live updates: polling, SSE and WebSockets](./08-live-updates.md). Next: [Blob storage, Bloom filters and big data](./10-storage-and-data-structures.md).

```mermaid
flowchart LR
    M[Measure: nines and MTBF] --> C[Contain: circuit breaker]
    C --> K[Copy: backups and replicas]
    K --> R[Recover: health checks and leader election]
```

## 1. Availability and reliability

**Why it matters**

- Build systems that meet business needs in a coherent, efficient, organised way by designing three things: **architecture, interfaces and data**.
- The two principles behind most decisions: **availability** and **reliability**. System design is about making the solution accessible and working, which is separate from product design (is the product good for the user).
- Interview reality: it tests whether you have worked on large distributed systems. Experience cannot be taken second hand, but the source gives a framework for reading real articles and talks.

**Availability**

- Percentage of a time period the system is up and doing its job.
- Formula: availability = uptime / (uptime + downtime).
- Example: 300 hours up, 15 hours down, 315 total: 300 / 315 = 0.952, so 95.2%.

| Nines | Availability | Allowed downtime per month (course figure) |
| --- | --- | --- |
| 1 | 90% | 72 hours |
| 2 | 99% | about 7 hours |
| 3 | 99.9% | about 43 minutes |
| 4 | 99.99% | about 4 minutes |
| 9 | 99.9999999% | 2.6 milliseconds |

- Each extra nine costs a lot more. Most companies aim for 2 to 4 nines. Cloud providers' services sit around 2 to 4 nines. Go higher only when lives depend on it (for example life support devices).
- Rows for 2 to 4 nines are my own calculation from the formula (30 day month), the source only states 1 nine and 9 nines.
- Over a year the downtime allowance is larger, and above 4 nines it becomes tiny.

**Reliability**

- Reliability is about whether the system crashes or errors while in use.
- Measured by mean time between failures (MTBF) = total time in service / number of failures. Example: 300 hours and 5 failures gives 60 hours between failures.
- Failures are inevitable (crashed servers, bugs, corrupt data, network faults, overheating). You raise reliability with fault tolerance and redundancy, which also help availability. The source ranks availability as the more important of the two.

**Interview line:** "Availability is uptime over total time and I pick the nines the business needs because every nine costs more. Reliability is mean time between failures, and I improve both with redundancy and fault tolerance."

**Interview line:** "Availability is uptime over total time, and each extra nine costs much more. I improve it with redundancy and fault tolerance."

## 2. Cascading failures and circuit breakers

**Diagram: Circuit breaker**

```mermaid
flowchart TD
    A[Feed service] --> F{"Flag: is profile<br/>service healthy?"}
    F -- yes --> P[Call profile service]
    F -- no --> D[Return a default, or leave it out]
    Ops[Operator or health check] -->|sets flag| Store[(Flag store)]
    Store -. push by pub/sub to cached flags .-> F
```

**Cascading failures**

- Services depend on each other transitively. Example: feed depends on recommendation and trending; trending depends on post; post and recommendation depend on profile; profile depends on its database.
- If the profile database is overloaded, the profile service slows down, so every service that calls it slows down. Slow responses hold HTTP/TCP connections open (each machine has a connection limit) and requests hit their timeouts (say 10 seconds) and fail. Incoming traffic keeps arriving, so the slowness spreads upstream and can become a full outage.

**Circuit breaker**

- Before calling another service, check whether it is healthy. If not, don't call. Return a default value or leave that part of the response out (a default profile, or a feed without profile details). What to do depends on the use case.
- The point: avoid piling up timeouts on a sick dependency, so a partial failure doesn't become a total collapse.
- Implementation described in the source: a small database (simple key-value is enough) holding, for each service, "can I call it? yes or no". Services read it before each call. When a service is down, someone flips its flag. Start manual; automate health detection later.
- Improvements: reading the flag on every request overloads that database and makes it a dependency, so cache the flags in each API server, and push changes to all servers with Redis pub/sub so the cached flags update almost immediately.
- Note: the textbook circuit breaker trips automatically (closed, open, half-open) based on error rates; the version above starts with a manual flag to show the idea.

Also set **timeouts** on every call, retry only safe (idempotent) calls, and wait longer between retries (exponential backoff with random jitter), or retries become the second outage.

## 3. Redundancy, backups and recovery

**Data redundancy and recovery**

- API servers are stateless, so losing one is fine. Databases are stateful; a disk crash can lose data. Think redundancy first: keep multiple copies so you can recover to the last good point. Redundancy can be at row/document, table or whole-database level.
- Backup and restore:
  - Daily incremental backups (a full backup once, then each day's changes). You lose at most the data since the last backup.
  - Weekly complete backups, as a clean restore point if incrementals are inconsistent.
  - A copy in another region or data center for disaster recovery (flood, fire).
- Continuous redundancy: keep a live replica of the database, replicated asynchronously or by writing to two databases. If the primary's disk dies, promote the replica. This replica can be a standby that serves no traffic.
- Use continuous replication for critical data, periodic backups for less critical data.

Test the restore. A backup you have never restored is a hope, not a backup. Two numbers set the plan: **RPO** (how much data you may lose) and **RTO** (how long you may be down).

## 4. Leader election

**Diagram: Leader election**

```mermaid
flowchart TD
    L[Orchestrator leader] -->|watches and replaces| W1[Worker 1]
    L --> W2[Worker 2]
    W1 -->|watch and replace| S[Backend servers]
    W2 --> S
    W1 -. if the leader dies, workers elect a new one .-> L
```

**Leader election for automatic recovery**

- An orchestrator watches the servers behind a load balancer and starts a replacement if one dies. But who watches the orchestrator? Adding another watcher just repeats the question forever. Leader election is the base case that stops the recursion.
- Setup: orchestrator workers watch the backend servers. An orchestrator leader watches the workers and replaces a dead one. If the leader dies, the workers run a leader election algorithm and one of them promotes itself to leader. No human is involved.
- Analogy: when the manager is away, a team member runs the stand-up.
- Pick an algorithm to study (the source names the Bully algorithm as the simplest). simulate it with threads on one machine, kill the leader thread, and watch the others elect a new one.

**Interview line:** "Something has to watch the watchers. Workers elect a new leader when the leader dies, so recovery needs no human. Real systems use consensus (Raft, for example through etcd or ZooKeeper)."

## 5. Quick Q&A

| Question | Answer |
| --- | --- |
| How do you calculate availability? | Uptime / (uptime + downtime). 300 up and 15 down gives 95.2%. Each extra nine costs more, most aim for 2 to 4. |
| What is MTBF? | Total time in service / number of failures. 300 hours and 5 failures is 60 hours. |
| What is a cascading failure? | One slow or failing service causes its callers to fail, and so on upstream |
| Why does slowness lead to outage? | Open connections pile up, timeouts hit, and callers' capacity is exhausted |
| What does a circuit breaker do? | Stops calls to an unhealthy service and returns a default instead |
| What goes wrong if every request checks the flag database? | That database gets overloaded and becomes a dependency; cache flags locally and push updates |
| Why are API servers easy to recover, databases not? | API servers are stateless, databases hold the data |
| Backup schedule suggested? | Daily incremental, weekly full, plus one copy in another region |
| Backup vs replica? | Backups restore to a past point; a replica is a continuously synced copy for fast takeover |
| Does the replica serve traffic? | Not necessarily; it can be a standby copy |
| Why leader election? | Someone must monitor the monitors; it ends the recursion by electing a leader automatically |
| What happens if the leader dies? | The remaining workers run an election and one becomes leader |

## 6. Practice

- Build a post service and a profile service, add the flag database, flip it manually and confirm calls stop, then add caching and pub/sub.
- Set up replication between two MySQL servers, back up a MySQL database and restore it.

## Notes

- **Source:** Zero To Mastery, System Design + Architecture, part 1 and Arpit Bhayani, System Design for Beginners (lessons 18 to 20).
- **Updated:** 2026-12-21.
- **Added by me:** timeouts, retries with backoff and jitter, restore testing, RPO and RTO, and consensus tools.
- **Added by me:** the downtime figures for two to four nines are calculated from the formula over a 30 day month.

**Next: [Blob storage, Bloom filters and big data](./10-storage-and-data-structures.md)**, what about files, huge sets and huge jobs?

---

[Up one level](./README.md) · [Home](../README.md)
