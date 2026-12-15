# Databases

From Arpit Bhayani, System Design for Beginners.

## 3. Relational databases and ACID

Source: lesson 5 (relational databases).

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

**Exercise:** model users, profiles, posts and followers with constraints. Insert into two tables in one transaction, kill the database midway and see what survives.

**Interview line:** "I pick a relational database when I need ACID: transactions that are all or nothing, constraints that keep data valid, controlled isolation and durable commits."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| What does ACID stand for? | Atomicity, consistency, isolation, durability |
| What is atomicity? | All statements in a transaction happen or none do |
| How is consistency enforced? | Constraints, cascades and triggers |
| What does a cascading delete do? | Deletes child rows when the parent is deleted |
| What is durability? | A committed change survives a crash |
| Why avoid triggers for business logic? | They are database specific and harder to control than application code |

## 4. Database isolation levels

Source: lesson 6 (database isolation levels, demonstrated on MySQL).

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

- You rarely change the default. Some high throughput cases do.
- Exact behaviour depends on the database and its storage engine.

**Interview line:** "Isolation levels trade correctness for concurrency: read uncommitted allows dirty reads, read committed can return different values on a second read, repeatable read keeps reads stable, and serializable blocks."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| What are the four isolation levels? | Read uncommitted, read committed, repeatable read, serializable |
| What is a dirty read? | Reading another transaction's uncommitted change |
| Read committed vs repeatable read? | Read committed sees new commits mid transaction, repeatable read does not |
| Which is MySQL's default? | Repeatable read |
| Which is slowest? | Serializable, because reads lock |

## 5. Scaling databases: vertical, read replicas and sharding

Source: lesson 7 (scaling databases). The same strategies apply to other stateful systems, relational or not.

**Diagram: The database is struggling**

```mermaid
flowchart TD
    A[Database is overloaded] --> B{"Can it be made bigger?"}
    B -- yes --> V["Scale up<br/>(short downtime)"]
    B -- "no, or not enough" --> C{"Mostly reads?"}
    C -- yes --> R["Read replicas<br/>or a cache"]
    C -- "no, writes or size" --> S["Shard. Choose a key that<br/>avoids cross-shard queries"]
```

**Diagram: Replication: synchronous vs asynchronous**

```mermaid
sequenceDiagram
    participant A as API server
    participant M as Master
    participant R as Replica
    Note over A,R: Synchronous: slower, no lag
    A->>M: write
    M->>R: write
    R-->>M: done
    M-->>A: done
    Note over A,R: Asynchronous: fast, replica can lag
    A->>M: write
    M-->>A: done
    R->>M: what is new?
    M-->>R: changes
```

**Vertical scaling**

- Add CPU, RAM and disk to the database. Cloud providers make it a couple of clicks.
- It needs a short **downtime**, because the database reboots.
- It has a hardware limit. Still, it is simple, so use it before taking on horizontal scaling.

**Read replicas (scale reads)**

- Most workloads are read heavy, for example 90 reads to 10 writes.
- The **master** takes writes. **Replicas** (followers) copy it and serve reads.
- Routing is not automatic. The API server holds one connection object per database and picks one for each query.

**Replication**

| Mode | How it works | Gain | Cost |
| --- | --- | --- | --- |
| Synchronous | Reply only after the write is on master and replica | Strong consistency, almost no lag | Slower writes |
| Asynchronous (most common) | Reply after the master writes. The replica periodically pulls new changes and applies them | Fast writes | **Replica lag:** a read may miss a recent write |

**Sharding (scale writes)**

- Use it when writes outgrow the biggest single machine.
- Split the data into mutually exclusive subsets, one per node. For example keys A to J, K to T and U to Z, so each of three shards carries only part of the keys.
- **Routing logic** in the API server picks the shard for each key.

**Exercise:** set up two databases with one replicating the other, and route reads and writes from a small API server.

**Interview line:** "I scale up first. Then I add read replicas for read load, usually with asynchronous replication and some lag, and shard when writes outgrow one machine."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| Downside of vertical scaling? | Downtime during the upgrade and a hard limit |
| What do read replicas scale? | Reads, not writes |
| Who decides where a query goes? | The API server |
| Synchronous vs asynchronous replication? | Consistency with slower writes, or fast writes with lag |
| What is replica lag? | The delay before a write on the master appears on the replica |
| How do you scale writes? | Sharding |

## 6. Sharding and partitioning

Source: lesson 8 (sharding and partitioning).

**Diagram: Sharding and partitioning**

```mermaid
flowchart LR
    API["API server<br/>routing logic"] -->|keys A to J| S1[(Shard 1)]
    API -->|keys K to T| S2[(Shard 2)]
    API -->|keys U to Z| S3[(Shard 3)]
```

People use the two words loosely. In short, a **database is sharded** and **data is partitioned**.

- **Partitioning:** splitting data into mutually exclusive subsets.
- **Sharding:** spreading across multiple database servers. Each server is a **shard**.

**Why:** if one database handles 1,000 writes per second at its largest size and you need 1,500, two shards with half the data each take about 750 each, with room up to 2,000.

**Partitions and shards are separate choices.** 100 GB split into partitions of 30, 10, 30, 20 and 10 GB can sit on two shards in any arrangement, as long as the API server can route to the right one. If a shard gets hot, move a partition to another.

**Ways to partition**

| Type | Split by | Example |
| --- | --- | --- |
| Horizontal (most common) | Rows of the same table | Some users in one database, the rest in another |
| Vertical | Tables | Auth tables in one database, profile tables in another, as when moving a monolith to microservices |

**The four combinations**

|  | Not partitioned | Partitioned |
| --- | --- | --- |
| **Not sharded** | One database with everything (monolith) | Separate `authentication` and `profile` databases on one MySQL server |
| **Sharded** | Read replicas: the same data on several servers | Each partition on its own server, as with classic microservices |

**Trade-offs of sharding**

- Gains: more reads and writes, more storage, and partial availability if one shard fails.
- Costs: operational complexity, routing logic and expensive **cross-shard queries**. Transactions across shards need distributed transactions and lose simple consistency.

**Design rule:** choose the sharding key so that cross-shard queries are rare or never happen.

**Interview line:** "Partitioning splits the data and sharding places it on separate servers. I pick the partition key to avoid cross-shard queries, because they are slow and need distributed transactions."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| Sharding vs partitioning? | Sharding is about multiple servers, partitioning about splitting data |
| Horizontal vs vertical partitioning? | By rows, or by tables |
| Can you partition without sharding? | Yes, several databases on one server |
| Can you have several servers without partitioning? | Yes, read replicas |
| Main cost of sharding? | Complexity and cross-shard queries |
| How do you handle a hot shard? | Move a partition to another shard |

## 7. Non-relational databases

Source: lesson 9 (non-relational databases).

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

**Exercise:** run MongoDB, Redis and Neo4j locally and explore their features.

**Interview line:** "I choose by access pattern: key-value for lookups by ID at large scale, document for flexible records with richer queries, graph only when I need graph algorithms."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| What do non-relational databases share? | Loosely, sharding out of the box |
| Which is closest to relational? | Document databases |
| Why do key-value stores scale so well? | Access is only by key, so data is easy to distribute |
| What is a partial update? | Changing a field without rewriting the document |
| When a graph database? | When you need complex graph algorithms |

## 8. Picking the right database, and what caching is

Source: lessons 10 (picking the right database) and 11 (what is caching).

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

**What caching is**

- Caching is the technique; a cache is the place. A cache is anything that saves you an expensive network I/O, disk I/O or CPU computation by keeping frequently accessed data somewhere faster and nearer. It is usually RAM, but not always: even an API server's memory or disk can act as a cache.
- Example: building a profile joins five or six tables. Cache the result in Redis (or Memcached) under a key such as `profile:<id>`; the next request skips the database entirely.
- Read flow (cache-aside): the API server checks the cache; on a hit it returns the value; on a miss it queries the database, stores the result in the cache with the same key, and returns it. If the cache is down, requests just go to the database more slowly, so a cache supplements the database rather than replacing it.
- Cache only data likely to be needed soon (RAM is costly): recently published tweets, recent news, authentication tokens checked on every request, the last \~10 minutes of a live stream (on a CDN).
- Caches are essentially glorified hash tables with key-value access. Add one where you see an item being accessed frequently, not for its own sake.
- Exercise from the course: run Redis locally, set and get keys, and time a Redis read against the same read from a relational database with a small Python script.

**Interview line:** "I choose the database last, from the data size, access pattern, consistency need and special features. Relational databases fit single-node correctness and complex queries; key-value or document stores fit data that must be sharded. A cache sits in front of the slow store for frequently read data and falls back to the database on a miss."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| Why do NoSQL databases scale easily? | No foreign keys or cross-shard queries, and sharding built in |
| Can a relational database be sharded? | Yes, with manual sharding and no cross-shard queries or foreign key checks |
| Which database for payments? | Relational, for strong consistency and correctness |
| When Redis? | Fast key-value access in memory, or advanced data structures |
| What is a cache? | Anything nearer or faster that avoids expensive network, disk or CPU work |
| Do caches have to be RAM? | No, any nearer storage that saves an expensive call can be a cache |
| What happens if the cache goes down? | Reads fall back to the database; slower but still correct |
| What should you cache? | Frequently or recently accessed data, such as recent tweets or auth tokens |

---

[Previous](./01-approach.md) · [Index](./README.md) · [Next](./03-caching-and-communication.md)
