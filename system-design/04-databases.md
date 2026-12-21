# Databases

Relational and non-relational stores, what transactions promise, and how to choose.

**You are here:** stage 4 of 10 in the [system design path](./README.md#the-path). Before: [Scaling servers and load balancing](./03-scaling-and-load-balancing.md). Next: [Scaling databases](./05-scaling-databases.md).

```mermaid
flowchart TD
    A{What must be true?} -->|money, orders, strict rules| R[Relational, ACID]
    A -->|lookups by key at large scale| K[Key-value]
    A -->|flexible records| D[Document]
    A -->|graph algorithms| G[Graph]
```

## 1. Relational databases and ACID

The database is the most brittle part of most architectures. It accounts for much of the latency, and if it goes down it takes everything with it.

**Why relational databases look this way**

- Data is stored in rows and columns, like the paper ledgers used for accounting.
- The first databases served financial systems, so they prioritised consistency, durability, integrity, constraints and keeping data together.

**ACID**

A **transaction** is a group of statements treated as one unit: start it, run the statements, then commit.

| Property | Meaning | Example |
| --- | --- | --- |
| Atomicity | All statements take effect or none do | Money debited from A must also be credited to B, even if the machine crashes midway |
| Consistency | The database moves from one valid state to another | With $100 you cannot transfer $200 |
| Isolation | Controls how much one running transaction sees of another | See the next section |
| Durability | Committed changes survive a crash, because they are on disk | A confirmed payment does not vanish |

- Social network example of atomicity: inserting a post and incrementing the user's `total_posts` must happen together, or the profile shows the wrong count.

**Tools for consistency**

- **Constraints:** check constraints, foreign keys and others that reject invalid data.
- **Cascades:** deleting a parent row (a user) deletes its children (their posts), so no rows are orphaned.
- **Triggers:** run SQL or a function when something changes. They are database specific, so people usually prefer to put business logic in a transaction in the application.

**Interview line:** "I pick a relational database when I need ACID: transactions that are all or nothing, constraints that keep data valid, controlled isolation and durable commits."

## 2. Isolation levels

**Diagram: Transactions and isolation**

Under **repeatable read**, T2 keeps seeing the old value even after T1 commits.

```mermaid
sequenceDiagram
    participant T1
    participant DB
    participant T2
    T2->>DB: read row
    DB-->>T2: a
    T1->>DB: update row to b
    T1->>DB: commit
    T2->>DB: read row again
    DB-->>T2: still a
```

| Level | Second read in T2 |
| --- | --- |
| Read uncommitted | `b`, even before the commit |
| Read committed | `b`, after the commit |
| Repeatable read | `a` |
| Serializable | T1's update and T2's read block each other until one finishes |

Isolation levels set how much one transaction can see of another that is running at the same time. SQL-92 defines four.

| Level | A read sees | Problem | Cost |
| --- | --- | --- | --- |
| Read uncommitted | Other transactions' changes, even uncommitted ones | **Dirty reads:** you may act on data that is rolled back | Little faster |
| Read committed | The latest committed value | Reading a row twice in one transaction can give two values | Better throughput than repeatable read |
| Repeatable read (MySQL default) | The same value every time within the transaction | Does not show newer commits until you start a new transaction | Usual choice |
| Serializable | Reads lock, so others wait until you commit or roll back | Blocking | Slowest, strictest |

**The same test under each level** (row holds `a`; T1 and T2 are two transactions)

- **Repeatable read:** T2 reads `a`. T1 updates and commits. T2 reads again and still gets `a`.
- **Read committed:** T1 reads `a`. T2 updates and commits. T1 reads again and gets the new value.
- **Read uncommitted:** T2 updates without committing. T1 reads the new value straight away.
- **Serializable:** T1 updates. T2's `select` waits until T1 commits or rolls back.

**Practical points**

- Defaults differ: MySQL (InnoDB) uses repeatable read, PostgreSQL uses read committed and treats read uncommitted as read committed.

- You rarely change the default. Some high throughput cases do.
- Exact behaviour depends on the database and its storage engine.

**Interview line:** "Isolation levels trade correctness for concurrency: read uncommitted allows dirty reads, read committed can return different values on a second read, repeatable read keeps reads stable, and serializable blocks."

## 3. Non-relational databases

"NoSQL" covers very different databases. What loosely joins them is **sharding out of the box**: they do not assume all data is on one node.

- "NoSQL scales and relational does not" is a misconception. A relational database can be sharded if you give up cross-shard foreign keys and transactions.

| Type | Examples | Strength | Limit | Good for |
| --- | --- | --- | --- | --- |
| Document | MongoDB, Elasticsearch (best known for search) | Closest to relational: JSON documents, complex queries, aggregations, partial updates | Each database has its own query layer and guarantees | In-app notifications, product catalogues with varying fields |
| Key-value | Redis, DynamoDB, Aerospike | Get, put and delete by key, very easy to shard | No aggregations or queries on the value | Profiles, orders, auth tokens, messages by ID |
| Graph | Neo4j, Dgraph | Graph algorithms such as shortest path | Not suited to transactions or iteration | Social graphs, recommendations, fraud detection |

- **Partial update:** change one field (`total_posts + 1`) without reading and rewriting the whole document. It saves network transfer.
- Amazon built DynamoDB after finding that most of its access was by primary key and did not use relational features. Key-value access is often enough.
- Key-value is an access pattern. A relational or document database can be used that way too.
- Use a graph database because you need graph algorithms, **not** just because the data can be drawn as a graph.

**Interview line:** "I choose by access pattern: key-value for lookups by ID at large scale, document for flexible records with richer queries, graph only when I need graph algorithms."

## 4. CAP, ACID and BASE

- A distributed system can guarantee only two of **C**onsistency, **A**vailability and **P**artition tolerance.
- A partition is a break in communication between nodes. In a distributed system the network can always fail, so **partition tolerance is a must**. The real choice is CP or AP.
- **Consistency**: every node shows the same data. Bank example: Sarah has $1,000, Matt has $0. She sends Matt $100. A consistent system updates all three database nodes before the transaction counts as complete, so every ATM shows $900 and $100.
- **Availability**: every request gets a response even during a partition, possibly stale. In the example, an ATM on a cut off node still shows Matt $0. A system that prefers consistency would return an error or say the system is down.
- **CP**: refuse or error rather than serve stale data. **AP**: always answer, fix up later. **CA** only exists with a single node (not distributed, so no partitions).
- CP or AP depends on the problem and drives the choice of SQL or NoSQL.

**BASE**

- **Basically available**: always returns data, fresh or stale.
- **Soft state**: state is in flux while nodes catch up.
- **Eventually consistent**: nodes converge later, not at the moment of the write.
- The source names Cassandra, Redis and MongoDB as BASE style NoSQL. (Note: this is the source's simplification. Some NoSQL stores, MongoDB included, now offer ACID transactions.)

| Choose | When |
| --- | --- |
| ACID / SQL (CP leaning) | Money, orders, anything where wrong or stale data is unacceptable |
| BASE / NoSQL (AP leaning) | Messaging, feeds, anything where availability and fast scaling beat freshness |

- Availability first systems scale out faster. SQL can scale too, but consistency makes it harder.

**Interview line:** "Partitions will happen, so I choose between consistency and availability per use case: payments go ACID and consistent, feeds and chat go BASE and eventually consistent. I remove single points of failure with a backup load balancer and clusters that sync state."

**Interview line:** "Network partitions will happen, so the real choice is consistency or availability during one. Payments choose consistency, feeds and chat can be eventually consistent."

## 5. Choosing a database

**Diagram: Which database?**

```mermaid
flowchart TD
    A{"Need sophisticated<br/>graph algorithms?"} -- yes --> G[Graph database]
    A -- no --> B{"Fits on one node?"}
    B -- yes --> C{"Key lookups only,<br/>and very fast?"}
    C -- yes --> RD[Redis]
    C -- no --> REL["Relational<br/>(correctness, complex queries)"]
    B -- no --> D{"Access only by key?"}
    D -- yes --> KV[Key-value store]
    D -- no --> E{"Need joins and<br/>know SQL well?"}
    E -- yes --> SH[Relational, sharded by hand]
    E -- no --> DOC[Document database]
```

**Picking a database**

- Every database was built to solve one problem very well, and niches overlap. Don't pick a favorite; choose the database last, after you know the properties you need.
- "Use NoSQL because relational databases don't scale" is a weak justification. NoSQL databases scale because they drop relations and constraints (foreign keys) and assume data is spread across nodes, so there are no cross-shard queries. A relational database with foreign keys dropped, no cross-shard queries and manual sharding (the API server knows which database to connect to) can scale out the same way.
- Each database still has peculiar strengths: Redis (in-memory key-value, advanced data structures, used as a cache), DynamoDB (sharded key-value access), graph databases (graph algorithms).
- Questions to ask: What kind of data (structured, semi-structured, unstructured)? How much (does it fit on one node, or do you need sharding out of the box; "just in case" is not a reason)? What is the access pattern, and are complex queries needed? Any special feature needed (expiry, bloom filters, HyperLogLog)?

| Situation | Pick |
| --- | --- |
| Fits on one node, needs strong consistency and correctness (payments) | Relational database |
| Fits on one node, needs complex queries, aggregations, views, stored functions | Relational database |
| Fits on one node, key-value access, must be very fast, or needs advanced data structures | Redis (in memory) |
| Too big for one node, team knows SQL and can shard by hand | Relational database with foreign keys dropped, manual sharding |
| Too big for one node, simple key-value access | DynamoDB or MongoDB (use it as plain key-value) |
| Needs sophisticated graph algorithms | Graph database (Neo4j, Dgraph) |
| No specific need, but data is huge and sharding is wanted out of the box | Document database such as MongoDB |

**Interview line:** "I choose the database last, from data size, access pattern, consistency need and special features."

## 6. Connection pooling

**The problem.** Each heartbeat is a tiny write: one row, by primary key. Most of the time goes into opening and closing the TCP connection between the API server and the database.

- Opening takes a three-way handshake and closing about four more segments, plus authentication, all for one tiny update.
- The database also spends CPU, network and buffers on each connection.

**The fix.** Open a few connections when the server starts and reuse them.

```mermaid
flowchart LR
    R1[Request 1] --> P{"Pool of open<br/>connections"}
    R2[Request 2] --> P
    R3[Request 3] --> P
    P --> D[(Database)]
    R4[Request 4] -.->|none free: wait, or open a new one up to the max| P
```

- A request takes a free connection, runs the query and returns the connection. No new handshake.
- This cuts response time and also cuts load on the database.
- The pool is a **library inside the API server**, not a service. It is a set of connection objects in a blocking queue: pop one, and wait if the queue is empty.
- MySQL, Postgres and Redis all support pooling, and libraries manage it for you.

**Settings**

| Setting | Meaning |
| --- | --- |
| Minimum | Connections opened at start. Usually 3 to 5 |
| Maximum | Cap per server. Set it to the database's connection limit divided by the maximum number of servers, then add headroom (the source uses about 1.2 times) |
| Idle timeout | Close connections unused for a while (say 10 minutes) so the database is not full of idle ones |
| When none is free | Wait for one, or open a new one if below the maximum |

Example: a database allows 1,000 connections and you will have at most 100 servers, so each gets about 10, maybe 12 to 15.

**Tune with data.** Start conservative, then watch connections in the pool, number of servers and the average time a query takes to complete. Average query time is the most useful metric.

**Risks**

- A large minimum or maximum per server limits how many servers you can add. With 1,000 allowed and 100 per server, server number 11 cannot connect.
- Too long an idle timeout lets one server hog connections, so other users are locked out.
- Too short a timeout means you keep reconnecting.
- It helps most for micro reads and writes. For heavy queries (joins of 10 or 15 tables) the query time dwarfs the connection time, so focus on CPU and memory instead.
- If the database is at its connection limit, new servers wait until a connection frees up. Fix it by scaling the database up or out.

**What limits a database.** Memory, CPU, disk and network are the only four. Connection count depends on RAM and network capacity. Managed services (such as AWS RDS) publish the limit for each instance size. For self-managed, benchmark on a machine with a high-bandwidth network card. A database that is scaled usually needs a bigger machine for connections and for data size.

**Interview line:** "For many small queries I put a connection pool in each API server. It skips the TCP handshake and teardown, which helps response time and database load. I size the maximum as the database limit divided by the maximum number of servers and tune it from metrics."

## 7. Table design: soft deletes, text and time

A `users` table (id, name, bio) and a `blogs` table (id, author id, title, body, published at, is deleted).

### Soft deletes

A soft delete marks a row `is_deleted = true` instead of removing it.

| Reason | Why |
| --- | --- |
| Recoverability | Like Google Drive's trash, where a file stays for 30 days |
| Archival | User-written content is valuable (for example for training models). A job moves soft-deleted rows to S3, then hard-deletes them. A hard delete followed by an immediate copy would be slow and impossible |
| Audit | If a user deletes evidence after a complaint, the platform may need it for police or legal requests |
| Database load | Most engines store data in a B+ tree. A hard delete can force rebalancing. Updating a flag does not |

- Soft deletes do not avoid the rebalancing forever, because you eventually hard-delete. The gain is **batching**: delete many rows at once (say 100 at a time) so the tree rebalances once, not 100 times.
- **Stagger hard deletes** instead of removing 100,000 rows in one go. Delete about 1,000 at a time over the day. A cron job does not make the service unavailable.
- Soft deletes grow the table, so run a periodic hard delete or move rows elsewhere.
- **Right to be forgotten (GDPR):** a user can ask a company to erase their data, usually within a month. Companies remove it from live systems and logs, but old snapshots and backups are not usually rewritten. Legal teams guide this.
- **Unique indexes:** if email must be unique, a soft-deleted row still holds the email. A user who deleted an account and signs up again with the same email needs the old row hard-deleted.
- Rule: ask whether the data needs recoverability, archival or audit. If yes, soft delete. Otherwise hard delete.

### Short text and long text

- Use short text (`VARCHAR`) for email, name or bio. Rows are fixed width, so the database can find each column by byte offset, and the value is stored with the row (one disk read).
- Use long text (`TEXT`) for a blog body or a 5,000-character comment. The database stores it in a separate place and keeps a reference in the row. Reading it costs an extra disk read.
- The reason is to keep rows small so scans are fast. A list page needs the title and first lines, not the whole body, so the body is read only when someone opens the post. You set the column type and the database does the rest.

### Storing a date and time

| Option | Pros | Cons |
| --- | --- | --- |
| Native date time type | Easy, readable, convenient comparisons in code | How it is stored on disk and compared depends on the database and may be slow |
| Epoch integer (seconds or milliseconds since 1 Jan 1970) | Tiny (4 bytes against about 20 for a string), integer comparison is the cheapest | Not readable. Time zone must be handled (use UTC everywhere) |
| Custom integer such as `YYYYMMDD` | Readable and an integer. Good when you only need the date | Only for the use case. Loses time of day |

- Example: in 2016 Redbus stored a datetime for an analytics table and it became a bottleneck. They did not need the time of day and wanted readable values, so they used an integer like `20220402`.
- Read your database's documentation to see how it stores dates. MySQL's DATETIME is stored in a compact serialised form that covers a huge range in few bytes.
- A 4-byte epoch runs out in 2038 (see Notes), and 8 bytes doubles the space. A native type avoids this problem.

**Interview line:** "I soft delete user-generated data so it can be recovered, archived and audited, and hard delete in staggered batches. I keep rows small by moving large text out of the row, and I choose how to store dates based on readability against comparison speed."

## 8. Quick Q&A

| Question | Answer |
| --- | --- |
| What does ACID stand for? | Atomicity, consistency, isolation, durability |
| What is atomicity? | All statements in a transaction happen or none do |
| How is consistency enforced? | Constraints, cascades and triggers |
| What does a cascading delete do? | Deletes child rows when the parent is deleted |
| What is durability? | A committed change survives a crash |
| Why avoid triggers for business logic? | They are database specific and harder to control than application code |
| What are the four isolation levels? | Read uncommitted, read committed, repeatable read, serializable |
| What is a dirty read? | Reading another transaction's uncommitted change |
| Read committed vs repeatable read? | Read committed sees new commits mid transaction, repeatable read does not |
| Which is MySQL's default? | Repeatable read |
| Which is slowest? | Serializable, because reads lock |
| What do non-relational databases share? | Loosely, sharding out of the box |
| Which is closest to relational? | Document databases |
| Why do key-value stores scale so well? | Access is only by key, so data is easy to distribute |
| What is a partial update? | Changing a field without rewriting the document |
| When a graph database? | When you need complex graph algorithms |
| Why do NoSQL databases scale easily? | No foreign keys or cross-shard queries, and sharding built in |
| Can a relational database be sharded? | Yes, with manual sharding and no cross-shard queries or foreign key checks |
| Which database for payments? | Relational, for strong consistency and correctness |
| Explain CAP. | Pick two of consistency, availability, partition tolerance. Partitions are unavoidable in distributed systems, so choose CP (error rather than stale) or AP (answer, maybe stale). |
| ACID vs BASE? | ACID (atomic, consistent, isolated, durable) for relational and money. BASE (basically available, soft state, eventually consistent) for NoSQL where availability matters more. |
| What does connection pooling save? | The TCP handshake, login and teardown for each query |
| Is a connection pool a service? | No, a library in the API server |
| How do you set the pool maximum? | Database connection limit divided by the maximum number of servers, plus a little headroom |
| When is pooling least useful? | When queries are heavy, so connection time is small against query time |
| Why soft delete? | Recovery, archival, audit and fewer B+ tree rebalances |
| When must you hard delete? | Right to be forgotten, and re-use of a unique value such as email |
| Why long text is stored apart? | To keep rows small and fast to scan |
| Why store dates as integers? | Smaller and faster to compare, at the cost of readability |

## 9. Practice

- Model users, profiles, posts and followers with constraints. Insert into two tables in one transaction, kill the database midway and see what survives.
- Run MongoDB, Redis and Neo4j locally and explore their features.

## Notes

- **Source:** Arpit Bhayani, System Design for Beginners (lessons 5, 6, 9, 10), Arpit Bhayani, System Design Masterclass (session 1) and Zero To Mastery, System Design + Architecture, part 1.
- **Updated:** 2026-12-21.
- **Corrected:** one source described the C in ACID as all nodes agreeing. In ACID it means the database stays valid under its rules. Nodes agreeing is the C in CAP.
- **Corrected:** a session said a 4-byte epoch runs out around 2032. A signed 32-bit epoch overflows in January 2038.
- **Added by me:** PostgreSQL isolation defaults.
- **Added by me:** CAP is often said as "pick two of three". Since partitions cannot be chosen away, read it as the CP or AP choice.

**Next: [Scaling databases](./05-scaling-databases.md)**, what when the database is the bottleneck?

---

[Up one level](./README.md) · [Home](../README.md)
