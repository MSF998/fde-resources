# System design notes: Arpit Bhayani, System Design for Beginners

**Source:** Arpit Bhayani, System Design for Beginners

Main points from the course, for building and interviews. Each new transcript batch becomes a new section.

## 1. What system design is and how to approach it

Source: lessons 1 to 3 (course introduction, what is system design, how to approach system design). The course has 36 lessons.

**Diagram: The process**

```mermaid
flowchart TD
    A["1. Requirements and scale"] --> B["2. Estimate size and load"]
    B --> C["3. Split into components"]
    C --> D["4. For each component decide:<br/>storage, scaling and fault tolerance,<br/>async work, communication"]
    D --> E{"Is each responsibility clear<br/>and exclusive?"}
    E -- no --> C
    E -- yes --> F{"Any single point of failure<br/>or part that cannot scale?"}
    F -- yes --> D
    F -- no --> G["Done. Explain the trade-offs"]
```

**What system design is**

- You have requirements and need to build a product. You decide the architecture (databases, API servers, CDN), the components inside each module (web server, database, cache) and the modules (e.g. authentication inside Facebook), and how they interact.
- It is what product development at a company looks like day to day, and it takes up more of your time as you grow from engineer to senior to tech lead.
- It trains you to split a big problem into small solvable ones, and to think about fault tolerance and availability.

**How to approach any design problem**

1. Understand the problem statement and its constraints (e.g. a URL shortener for 100 million requests a month). Don't over-engineer past the stated scale. Settle the core features and draw a boundary around them.
2. Break it into near mutually exclusive components or features (Facebook: authentication, notification, feed). Pick one at a time.
3. Dissect one component. Example, feed: a web server that reads the feed from a database, plus a generator that writes into the database. Only draw a box when you know its responsibility; if unsure (the "aggregator" example), leave it out and add it later.
4. Make four technical decisions for every component:
   - Storage: database and caching.
   - Scaling and fault tolerance: multiple servers behind a load balancer, and a recovery plan if the database crashes.
   - Asynchronous processing: push a message for a consumer to do later, e.g. pre-generate the feed instead of building it when the user opens the app.
   - Communication: TCP, UDP, HTTP, WebSockets, gRPC, REST.
5. Split a component further if needed by thinking like the engineer who has to code it. The feed generator reads from the follow service, the recommendation service and the post service, merges them and stores the result in a feed database.

**Direction:** a very big problem (Facebook, Uber, Tinder) is approached top down, starting with features. A narrow, specific problem is approached bottom up, starting with the database.

**Interview line:** "I start by pinning down the requirements and scale, split the system into components, and for each one decide storage, scaling and fault tolerance, async processing and communication. I only add a box when I can state its responsibility."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| First step in a design question? | Understand the problem and its constraints (scale, core features) |
| Why avoid designing for more scale than asked? | Over-engineering and losing focus |
| Four decisions per component? | Storage, scaling and fault tolerance, async processing, communication |
| Top down or bottom up? | Top down for a broad product, bottom up for a narrow problem |
| When do you skip a box on the diagram? | When you can't state its responsibility yet |
| Why pre-generate a feed asynchronously? | Building it at request time would make the app slow to load |

**Course practice note:** the instructor recommends doing the exercise at the end of each video and revising, since each lesson is dense.

## 2. How to tell you have built a good system

Source: lesson 4 (how do you evaluate that you have built a good system).

**Diagram: A starting picture**

Most designs are a subset of this. Start with the client, one server and one database, then add a box only when you have a reason.

```mermaid
flowchart LR
    U[Client] --> CDN[CDN: static files]
    U --> LB[Load balancer]
    LB --> API[Stateless API servers]
    API --> C[(Cache)]
    API --> DB[(Primary database)]
    DB -. replication .-> R[(Read replicas)]
    API --> R
    API --> Q[Queue or stream]
    Q --> W[Workers]
    W --> DB
    API --> S3[(Blob storage)]
    W --> S3
```

| Add this | When you see |
| --- | --- |
| Load balancer and more servers | One server cannot take the load, or must not be a single point of failure |
| Cache | The same data is read again and again |
| Read replicas | Reads far outnumber writes |
| Sharding | Writes or data outgrow one machine |
| Queue and workers | Work is slow and the user need not wait |
| Blob storage | Files such as images, video or exports |
| CDN | Static files and far away users |

Any system can be extended forever, so you need a test for when a design is good enough.

**The four checks**

1. **Broken into components.** "Design Facebook" is not answered by one box called Facebook.
2. **Each component has a clear, mostly exclusive responsibility.** One component's job should not overlap another's.
3. **Technical details are worked out for each component:** database and caching, scaling and fault tolerance, asynchronous processing, communication. Skip what does not apply (a web server may need nothing asynchronous).
4. **Each component is scalable, fault tolerant and available** on its own.

**Example: a feed system with separate responsibilities**

| Component | Only it does this |
| --- | --- |
| Web server | Serves the feed to users over HTTP, reading the finished feed from the database |
| Generator | Pulls candidate items from the post, follow and recommendation services into a temporary database |
| Aggregator | Filters and picks the best candidates for each user and writes the final feed |

Components may share a database. What must not overlap is the job each one does.

**Questions for check 4**

- Which database, and why? How does it cope with many more requests?
- Can the generator and aggregator work in parallel for millions of users?
- What happens if a web server, the database or an aggregator server goes down?
- Is there any part whose failure is a complete outage? Remove that **single point of failure**.

**Interview line:** "I check that the system is split into components with non-overlapping responsibilities, that storage, scaling, async work and communication are decided for each, and that each one is scalable, fault tolerant and available with no single point of failure."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| How do you know a design is good? | Clear components, exclusive responsibilities, technical details decided, each scalable, fault tolerant and available |
| Why should responsibilities not overlap? | It shows each box exists for a reason and keeps the parts independent |
| Generator vs aggregator? | The generator collects candidates, the aggregator picks and builds the final feed |
| What is a single point of failure? | A component whose failure takes the whole system down |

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

## 9. Populating and scaling a cache, and caching at different levels

Source: lessons 12 (populating and scaling a cache) and 13 (caching at different levels).

**Diagram: Cache-aside read**

```mermaid
sequenceDiagram
    participant A as API server
    participant C as Cache
    participant D as Database
    A->>C: get key
    alt hit
        C-->>A: value
    else miss
        C-->>A: nothing
        A->>D: query
        D-->>A: rows
        A->>C: set key with expiry
    end
```

Where to cache, nearest the user first: client, CDN, remote cache, database. Every extra layer is one more thing to invalidate.

**Populating a cache**

- A cache sits logically between the API server and the database.
- Lazy population (most common): on a miss, the API server reads the database, writes the result into the cache with an expiry, and returns it. Only data that was actually requested lands in the cache.
- Always set an expiry (5, 10, 15 minutes depending on the use case). A key with no expiry stays forever and is effectively a memory leak, since RAM is bounded.
- Example: a blog detail needs a join of blogs, authors and tags. Cache the final JSON under the blog id and later requests skip the joins.
- Eager population, two forms:
  - Dual write: the API server writes to the database and the cache together, so readers see the change immediately instead of waiting for the key to expire (live cricket score).
  - Proactive push: you know something will be read a lot (a popular person's tweet, a video being pushed into many users' recommendation feeds), so you push it into the cache ahead of time, even if it is old.

**Scaling a cache** (same ideas as scaling a database; caches are just faster databases)

- Vertical scaling: more RAM, disk and CPU.
- Read replicas: a primary and replicas; the API server knows the addresses and sends reads to replicas.
- Sharding (distributed cache): multiple caches, each with an exclusive subset of the data. The API server routes by hash or range, and each shard can have its own replicas.

**Caching trade-offs**

- Staleness: until a key expires you may serve old data. Don't cache what must always be accurate, such as a bank balance. Phone numbers and basic profile details are fine.
- Invalidation: proactively deleting or updating a key when the source changes. Depending on the use case you either delete the key or write the new value.

**Where to cache (layers)**

| Layer | What it holds |
| --- | --- |
| Client side (browser, mobile) | Near-static data: images, JavaScript bundles, basic user info, last-watched position (Prime Video). Fastest, since no request reaches your infrastructure; devices can disagree |
| CDN | A geographically distributed cache of static files, served from the nearest server |
| Remote cache (Redis) | A centralized cache reachable over the network by everything in your infrastructure; always set an expiry |
| Database used as a cache | A pre-computed value kept in sync in the same transaction, e.g. a `total_posts` column on the users table incremented when a post is published |
| Other components | Load balancer, API server memory or disk can also cache, but see below |

**CDN in detail**

- A CDN is a set of servers spread across the world. A request goes to the nearest one; if it has the file it serves it, otherwise it calls the configured origin server, caches the response and returns it. This is lazy population, and entries expire automatically.
- Example: origin in Sydney, a user in India is served from the Mumbai CDN node after the first request. Cloudflare and Akamai are common CDNs.
- Exercise from the course: create a free account on Cloudflare or Akamai and configure a CDN in front of an origin.

**Don't cache everywhere:** each extra layer adds staleness and one more thing to invalidate (database, remote cache, load balancer, API server, CDN, client). Pick the best place and cache there.

**Interview line:** "I populate caches lazily with an expiry, and eagerly (dual write or push) when freshness matters or I know something will be hot. I scale a cache like a database, with replicas and sharding. I cache at the layer that saves the most work, since every added layer adds staleness and invalidation cost."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| What is lazy population? | Fill the cache only on a miss, after reading the database |
| What is eager population? | Write to the cache ahead of reads, by dual write or proactive push |
| Why always set a TTL? | Without expiry data stays forever, which leaks memory |
| How do you scale a cache? | Vertical scaling, read replicas, sharding |
| What is invalidation? | Deleting or updating a cached key when the source data changes |
| What can't you cache? | Data that must always be exactly current, such as account balances |
| What is a CDN? | A geographically distributed cache, lazily populated from an origin server |
| Why not cache at every layer? | More staleness and many places to invalidate |

## 10. Asynchronous processing, message queues and Kafka

Source: lessons 14 (message brokers and queues) and 15 (message streams and Kafka essentials).

**Diagram: How should two parts talk?**

```mermaid
flowchart TD
    A{"Does the caller need<br/>the answer now?"} -- yes --> B{"Must the server push<br/>updates later?"}
    B -- yes --> WS[WebSocket]
    B -- no --> H[HTTP request]
    A -- no --> C{"Who should get<br/>the message?"}
    C -- "one of many identical workers" --> Q[Message queue]
    C -- "every interested service" --> K["Stream, such as Kafka"]
    C -- "whoever is listening now,<br/>loss is fine" --> P[Pub/sub]
```

**Diagram: Queue vs stream**

```mermaid
flowchart LR
    subgraph Queue: each message goes to one worker
        P1[Producer] --> Q[[Queue]]
        Q --> W1[Worker 1]
        Q --> W2[Worker 2]
    end
    subgraph Stream: every group reads every message
        P2[Producer] --> T[[Topic with partitions]]
        T --> G1[Search indexer group]
        T --> G2[Counter group]
    end
```

**Synchronous vs asynchronous**

- Synchronous: the request is handled and answered immediately (load a feed, log in, make a payment).
- Asynchronous: for long-running work (spinning up an EC2 machine, video encoding, large encryption, bulk uploads, auto-captioning). The API server records the request (e.g. a row marked "in progress"), pushes a task onto a broker, and answers right away. Workers pull the task, do it, and update the row to "done". The user is never blocked.
- Rule of thumb: defer or delegate anything you can, for a better user experience.

**Message queues / brokers** (SQS, RabbitMQ)

- Connect two systems through messages. Example: after a video upload to S3 the upload service sends a message (video id, uploader, path); a video-processing worker downloads it, creates 360p/480p/720p versions and uploads them back.
- Buffering: messages wait in the queue, so a slow consumer (the email sender after an order spike) can process at its own pace.
- Retention is configurable (SQS has a maximum of 14 days, per the lesson; check current limits).
- Reading a message does not delete it. The consumer processes, then explicitly deletes it. If it crashes first, the message reappears at the head of the queue after a timeout (SQS calls this the visibility timeout). Consequence: delivery is at least once, so a message can arrive twice (a user might get two emails). Make the processing logic handle duplicates.
- In a queue, each message goes to exactly one of several identical consumers.

**The problem streams solve** (Medium example)

- On publish you must (a) index the blog in Elasticsearch and (b) increment the user's post count. One consumer doing both can half-fail and leave search and count inconsistent. Two queues fix the worker side, but then the API server has to write to two queues, and it can crash between the two writes.
- The root cause is writing to multiple places. You want write once, read many.

**Message streams** (Kafka, AWS Kinesis)

- The API server writes one event. Different types of consumers (consumer groups, e.g. search and counter) each read every message, in insertion order, at their own pace.
- Messages are not deleted on read. They stay until a retention (deletion) policy removes them, e.g. after 14 days. A new consumer group can start reading from the first message.
- Each consumer group keeps its own checkpoint. Committing an offset tells Kafka "I've processed up to here", so a restarted consumer resumes from that point.

**Kafka essentials**

- A topic (e.g. `on_publish`) has multiple partitions. The producer attaches a partition key (e.g. user id), which is hashed (modulo the number of partitions) to choose the partition. The same key always lands in the same partition, which keeps one user's messages in order; one partition holds many users, not one.
- One partition is read by at most one consumer in a group. So the maximum parallelism for a consumer group equals the number of partitions: with 3 partitions, a 4th or 5th consumer in that group sits idle. With fewer consumers than partitions, one consumer reads several partitions. You can add partitions later.
- Exercise from the course: run Kafka locally, create a topic with partitions, produce and consume with a small script, change the number of consumers and partitions, and watch what happens.

|  | Message queue (SQS, RabbitMQ) | Message stream (Kafka, Kinesis) |
| --- | --- | --- |
| Delivery | Each message to one consumer | Each message to every consumer group |
| After reading | Consumer deletes it | Stays until retention expires; consumer commits an offset |
| Consumers | Identical workers sharing the load | Different consumer groups, each with its own position |
| Use | Task distribution, buffering | One write, many independent readers |

**Interview line:** "I move slow or deferrable work behind a queue so the API stays fast; delivery is at least once, so consumers must be idempotent. When several different services need the same event I use a stream like Kafka: one write, a consumer group per use case, partitions for parallelism and ordering per key."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| When use async processing? | Long-running or deferrable work, such as encoding, captioning, VM creation |
| Why can a message be delivered twice? | The consumer may crash after processing but before deleting it, so it reappears |
| Queue vs stream? | Queue: one consumer per message and deleted after. Stream: all consumer groups read it and it is retained |
| What is a Kafka partition key for? | Choosing the partition; the same key always goes to the same partition |
| Max consumers in a group? | Equal to the number of partitions of the topic |
| What is an offset commit? | A saved checkpoint so a restarted consumer resumes where it left off |
| Why not write to two queues from the API? | A crash between the two writes leaves systems inconsistent; use one write to a stream |

## 11. Real-time pub/sub and load balancers

Source: lessons 16 (real-time pub/sub) and 17 (load balancers).

**Diagram: Load balancing**

```mermaid
flowchart LR
    C[Clients] --> LB{Load balancer}
    LB --> S1[Server 1]
    LB --> S2[Server 2]
    LB -. unhealthy, skipped .-> S3[Server 3]
```

Servers alike: round robin. Unequal: weighted. Uneven request times: least connections. Need stickiness: hash.

**Real-time pub/sub**

- Queues and streams are pull-based: consumers fetch messages at their own pace from a buffer. Pub/sub pushes: when a publisher sends an event on a channel, the broker immediately forwards it to everyone currently subscribed.
- Example: Redis Pub/Sub (besides caching, Redis has channels you subscribe to). Gives very low latency.
- Limit: zero buffering. Nothing is stored, so a subscriber that joins later gets none of the earlier messages, and a subscriber that is offline when a message is sent misses it.
- Uses: message broadcast across servers (messaging apps), and configuration push (one server changes a config and every API server hears it right away).
- Exercise from the course: open several terminals, subscribe four to a channel, publish from one, then connect a new subscriber and confirm it gets no history.

**Load balancers**

- A load balancer (LB) is the single point of contact for a group of backend servers. It has a static IP or DNS name (e.g. `auth.example.com`), so clients don't need to know individual server addresses. It picks a backend using an algorithm, forwards the request, and passes the response back.
- The caller can be a human or another service: auth service calls the profile service through the profile service's load balancer.
- Advantages: scalability (add or remove servers behind it with no client changes; 200 req/min with one 100 req/min server, add a second; add a third for a sale) and availability (it stops sending traffic to an unhealthy server, so one crash is not an outage).

| Algorithm | How it picks | Use when |
| --- | --- | --- |
| Round robin | Next server in order, wrapping around | Default; servers are uniform |
| Weighted round robin | Round robin in proportion to weights (e.g. 1:2:1 for 4 GB, 8 GB, 4 GB servers) | Servers have unequal capacity |
| Least connections | Server with the fewest open connections from the LB | Requests vary a lot in duration (1 second to 5 minutes) |
| Hash based | Hash of a parameter (IP, user id, URL) modulo the number of servers | You need stickiness: all requests of a user go to the same server |

- Hash-based routing gives near-uniform spread yet stays sticky per key. Note that changing the number of servers changes the modulo and remaps keys; consistent hashing (lesson 24) addresses this.
- Exercise from the course: read AWS load balancer documentation and watch a configuration walkthrough.

**Interview line:** "A load balancer gives clients one stable address, spreads traffic with round robin, weighted round robin, least connections or hash-based routing, and removes unhealthy servers, so I can scale horizontally and stay available. Redis-style pub/sub pushes events to current subscribers with no buffering."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| What is the difference between pub/sub and a queue? | Pub/sub pushes to current subscribers with no buffer; a queue stores messages for consumers to pull |
| Can a late subscriber get old Redis pub/sub messages? | No, nothing is stored |
| Pub/sub use cases? | Broadcast between servers, config push |
| What does a load balancer abstract? | The number and addresses of the backend servers |
| When use weighted round robin? | When servers have different capacity |
| When use least connections? | When request durations vary widely |
| How do you get sticky sessions? | Hash-based routing on user id or IP |
| Two main LB benefits? | Horizontal scalability and availability |

## 12. Circuit breakers and data redundancy

Source: lessons 18 (circuit breakers; the file is titled "Circuit Balancers") and 19 (data redundancy and recovery).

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
- Implementation described in the lesson: a small database (simple key-value is enough) holding, for each service, "can I call it? yes or no". Services read it before each call. When a service is down, someone flips its flag. Start manual; automate health detection later.
- Improvements: reading the flag on every request overloads that database and makes it a dependency, so cache the flags in each API server, and push changes to all servers with Redis pub/sub so the cached flags update almost immediately.
- Note: the textbook circuit breaker trips automatically (closed, open, half-open) based on error rates; this course teaches the concept with a manual flag first.
- Exercise from the course: build a post service and a profile service, add the flag database, flip it manually and confirm calls stop, then add caching and pub/sub.

**Data redundancy and recovery**

- API servers are stateless, so losing one is fine. Databases are stateful; a disk crash can lose data. Think redundancy first: keep multiple copies so you can recover to the last good point. Redundancy can be at row/document, table or whole-database level.
- Backup and restore:
  - Daily incremental backups (a full backup once, then each day's changes). You lose at most the data since the last backup.
  - Weekly complete backups, as a clean restore point if incrementals are inconsistent.
  - A copy in another region or data center for disaster recovery (flood, fire).
- Continuous redundancy: keep a live replica of the database, replicated asynchronously or by writing to two databases. If the primary's disk dies, promote the replica. This replica can be a standby that serves no traffic.
- Use continuous replication for critical data, periodic backups for less critical data.
- Exercise from the course: set up replication between two MySQL servers, back up a MySQL database and restore it.

**Interview line:** "To stop cascading failures I put a circuit breaker in front of dependencies: if a service is unhealthy I skip the call and return a default, so one slow database doesn't take the whole system down. For data, I combine periodic backups (daily incremental, weekly full, cross-region copy) with a live replica for critical databases."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| What is a cascading failure? | One slow or failing service causes its callers to fail, and so on upstream |
| Why does slowness lead to outage? | Open connections pile up, timeouts hit, and callers' capacity is exhausted |
| What does a circuit breaker do? | Stops calls to an unhealthy service and returns a default instead |
| What goes wrong if every request checks the flag database? | That database gets overloaded and becomes a dependency; cache flags locally and push updates |
| Why are API servers easy to recover, databases not? | API servers are stateless, databases hold the data |
| Backup schedule suggested? | Daily incremental, weekly full, plus one copy in another region |
| Backup vs replica? | Backups restore to a past point; a replica is a continuously synced copy for fast takeover |
| Does the replica serve traffic? | Not necessarily; it can be a standby copy |

## 13. Leader election, client-server model, HTTP and WebSockets

Source: lessons 20 (leader election for auto-recovery) and 21 (client-server model and communication protocols).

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
- Pick an algorithm to study (the lesson names the Bully algorithm as the simplest). Exercise from the course: simulate it with threads on one machine, kill the leader thread, and watch the others elect a new one.

**Client-server model**

- A client asks, a server does the work. They talk over the network, mostly using TCP (reliable: retransmission, ordering); UDP is used for few, specialized cases.
- TCP facts to know:
  - Setup takes a three-way handshake (client sends, server acknowledges, client confirms), which means packets cross the network three times, so it is expensive for far-apart machines. Teardown takes a two-way exchange.
  - TCP does not close the connection after one request and response. It stays open until either side closes it or the network breaks.
  - TCP doesn't care what the bytes mean. The client and server must agree on a format.
- HTTP is just that agreed format (request line, headers, body; response likewise). You can define your own format: Redis uses its own protocol, and a toy key-value store could use `GET key\n`.

**HTTP versions**

- HTTP/1.1 is still the most widely used; HTTP/2 and 3 are enhancements. By default a server may close the connection after each response, so each request pays for a new three-way handshake plus teardown. The `Connection: keep-alive` header asks the server not to terminate the connection so it can be reused.

**WebSockets**

- Bidirectional communication over a long-lived TCP connection. The client opens the connection once, and after that the server can push data without being asked, with no per-message handshake overhead.
- Contrast with HTTP/1.1 short polling: the client repeatedly asks "any new message?", which is expensive and slow.
- Use for real-time, low-latency features: chat, live likes on a stream, stock tickers.
- Cost: persistent connections load the server and are harder to manage, so use them only when you need them.
- Exercise from the course: build a chat app with Socket.IO.

**Interview line:** "Leader election stops the 'who monitors the monitor' recursion: followers elect a new leader when the leader fails, so recovery needs no human. For communication, TCP gives reliable transport, HTTP is one format on top of it, keep-alive avoids repeated handshakes, and WebSockets keep a connection open so the server can push in real time."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| Why leader election? | Someone must monitor the monitors; it ends the recursion by electing a leader automatically |
| What happens if the leader dies? | The remaining workers run an election and one becomes leader |
| TCP connection setup? | Three-way handshake; two-way teardown |
| Does TCP close after one response? | No, only when either side closes or the network breaks |
| Is HTTP required over TCP? | No, any agreed format works (Redis has its own) |
| What does keep-alive do? | Keeps the connection open for reuse, avoiding repeated handshakes |
| HTTP vs WebSocket? | HTTP is client-initiated request/response; a WebSocket is persistent and lets the server push |
| Why not WebSockets everywhere? | Persistent connections are costly and hard to manage |

## 14. Blob storage and S3

Source: lesson 22 (blob storage and S3).

**Diagram: Blob storage and CDN**

```mermaid
flowchart LR
    U[User] -->|upload| API[API server]
    API --> S3[(Blob storage)]
    API --> DB[(Database: object key only)]
    U -->|download static file| CDN[CDN edge]
    CDN -->|on a miss| S3
```

**What blob storage is**

- Blob = binary large object: any file, treated as a stream of bytes with no schema or format constraints. S3 (AWS managed service) is the best-known example; GCS, Azure storage and HDFS are similar.
- Before: the API server saved uploads to a local disk in a hard-coded static folder, building an absolute path from the folder plus the file name and serving it back from the same path. With many servers this breaks: each server has its own files, so you would need sticky routing, and local disks fill up.
- With S3: servers store and fetch files from a shared, network-attached, effectively infinitely scalable store. Any API server can serve any request because all of them talk to S3.

**How S3 is organised**

- A bucket is a namespace with a globally unique name (e.g. `insta-images`).
- Keys look like paths: user 123's image stored as `user123/72896.png` in the bucket. The API server uploads it through the AWS SDK.
- Operations: create, replace, delete, read the whole file or a byte range, upload large files; plus access control (ACLs and policies) to keep files private.

**Strengths**

- Cheap, durable storage with multiple copies, very high availability (the lesson quotes 99.99999 percent, roughly 11 nines for durability in AWS docs; check current figures), pay for storage and access.
- Native integration with AWS and with big data tools (Spark, Kafka), which is why S3 is nearly synonymous with blob storage.

**Limits**

- Reads are slower than a local SSD attached to the machine. Use S3 when slower reads are fine (images, video, backups), not for data needing very fast reads.
- Not a full file system: you use the SDK or API calls rather than native file system calls.

**Use S3 for**

- Database backups, application log archives, static site hosting, images, video, audio, CSV exports.
- Moving old or infrequently accessed data out of the database (e.g. old notifications) or logs off server disks.
- Anything that must be centrally accessible to many services, and big data storage.
- Exercise from the course: use the AWS free tier; read the API docs; try partial reads, replacing a file, uploading a large file; learn ACLs.

**Interview line:** "I store uploaded files in blob storage like S3 instead of on the API server's disk, so any server can serve any request and storage scales independently. It's cheap and durable but slower to read than local SSD, and I keep only the object key in my database."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| What does blob stand for? | Binary large object |
| Why not store uploads on the API server's disk? | Doesn't scale across servers and ties files to one machine |
| What is a bucket? | A globally unique namespace holding objects addressed by keys |
| What is S3 good at? | Cheap, durable, scalable storage of any file |
| What is it weak at? | Read speed compared to a local SSD; no native file system API |
| Typical S3 uses? | Media, backups, logs, exports, big data, archiving old data |
| Equivalent services? | Google Cloud Storage, Azure Blob Storage, HDFS |

## 15. Bloom filters

Source: lesson 23 (Bloom filters).

**Diagram: Bloom filter**

```mermaid
flowchart TD
    A[Is this item in the set?] --> B{"Bits for its hashes<br/>all set?"}
    B -- no --> N[Definitely not. Trust it]
    B -- yes --> M["Maybe. Check the source of truth<br/>if a wrong yes matters"]
```

**What and why**

- A Bloom filter is a probabilistic (approximate) data structure. If it says "no", the item is definitely not in the set. If it says "yes", the item may be in the set (a false positive is possible).
- Problem: Instagram must not recommend a reel you already watched. Keeping a set of every watched post id per user grows huge across millions of users and thousands of reels, and the set must be loaded into memory to check, which is expensive and slow.
- Key insight: a watch is never undone, so you never need to remove an item. Giving up deletion lets you stop storing the actual ids.

**How it works** (the lesson's single-hash simplification)

- A "filter" is a bit array. For 8 bits: hash the word, take it modulo 8, and set that bit to 1. Apple maps to bit 2, ball to bit 6, cat to bit 2 (the same bit as apple).
- Check a word by hashing it and looking at the bit. Bit 0 means definitely not present (dog maps to 5, which is 0). Bit 1 means maybe present (elephant maps to 6, set by ball, so it is a false positive).
- Space: apple, ball and cat take about 12 bytes as strings, but only 1 byte (8 bits) in the filter.
- Note: real Bloom filters use several hash functions per item, not one. The standard sizing formulas (not given in the lesson) for n items and false positive rate p are m = -n ln p / (ln 2)^2 bits and k = (m/n) ln 2 hash functions.

**Trade-offs**

- Gains: much less space, fast checks. Loses: correctness on "yes" answers (false positives), and no deletion.
- As more items go in, more bits become 1 and the false positive rate rises; if every bit is 1, every check says "yes".
- Size is fixed when created. It can't just be grown, because the modulo and the hash positions change. To enlarge: create a bigger filter and re-insert every key from the source of truth (a database). So the Bloom filter is never the source of truth; it is an auxiliary structure. Over-provision up front; the lesson says 1 KB is enough for most use cases unless you operate at massive scale.
- Redis offers Bloom filters natively; you specify the size and false positive rate when creating one. Per the lesson, you re-ingest keys yourself to enlarge it (the instructor corrected an earlier remark that Redis resizes it).

**Where to use** (the filter must say "definitely not present", and rare false positives are acceptable)

- Recommendation feeds (Instagram reels, Medium articles), Tinder swipes (skip profiles already swiped), feed generation (show posts the user has definitely not seen), and web crawlers (skip URLs already visited).
- Don't use it when a false "yes" is unacceptable.
- Exercise from the course: use Redis Bloom commands, insert random keys, and deliberately find a false positive; read the instructor's Go Bloom filter repository.

**Interview line:** "A Bloom filter is a bit array plus hash functions that answers 'definitely not in the set' or 'maybe in the set'. It uses far less memory than storing the keys, with no deletes and a tunable false positive rate. I use it to avoid showing or crawling the same thing twice, with the real data kept in a database."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| What does a "no" mean? | The item is definitely not present |
| What does a "yes" mean? | The item may be present (could be a false positive) |
| Can you delete from a Bloom filter? | No, the lesson's design drops deletion |
| Why is it space efficient? | It stores bits, not the items |
| What happens as it fills up? | The false positive rate climbs towards 100 percent |
| How do you enlarge one? | Build a bigger filter and re-insert all keys from the source of truth |
| Is it the source of truth? | No, it is an auxiliary structure |
| Use cases? | Recommendations, swipe feeds, web crawlers |

## 16. Consistent hashing

Source: lesson 24 (consistent hashing).

**Diagram: Consistent hashing**

A key belongs to the first node clockwise. The ring here runs from 0 to 15.

```mermaid
flowchart LR
    N0["Node 0 at 3<br/>owns 13 to 3"] --> N2["Node 2 at 8<br/>owns 4 to 8"]
    N2 --> N1["Node 1 at 12<br/>owns 9 to 12"]
    N1 --> N0
```

Adding a node takes keys only from the next node clockwise. Removing one hands its keys to that next node.

**What it is (and isn't)**

- Consistent hashing is an algorithm, really a function call, that answers one question: which node owns this key (or request, or partition)? It is not a service, and it does not move data for you.

**Hash-based routing and why it breaks for stateful nodes**

- A load balancer or proxy computes `hash(key) mod N` to pick one of N nodes. For stateless API servers this is fine: removing a server just changes N, and any server can handle any request.
- For a distributed key-value store the nodes are stateful: a key must always go to the node holding it. If N changes (say 3 to 2), the hash of most keys maps to a different node, so you must re-hash every key and move data before serving. In the lesson's example 3 of 6 keys (about 50 percent) had to move; with billions of keys that is a huge transfer.

**How consistent hashing works**

- Use the same hash function without the modulo; its output range (e.g. 0 to 2^128 - 1, or 0 to 15 in the example) forms a ring.
- Each node is placed on the ring at the hash of its identifier (IP): node 0 at slot 3, node 2 at 8, node 1 at 12.
- To find the owner of a key, hash the key to a point on the ring and take the first node clockwise (the next node to the right, wrapping around). Key hashing to 0 belongs to node 0 (slot 3); key hashing to 10 belongs to node 1 (slot 12).
- Implementation: not a linked list. Keep a sorted array of node positions and use a binary search to find the next node. It lives inside the proxy or load balancer as a function.

**Scaling up and down**

- Add a node: hash its identifier to a slot (say slot 1). Only the keys between the previous node and the new slot, which used to belong to the next node clockwise, now belong to the new node. Operationally: snapshot that next node, build the new node from the snapshot, add it to the ring, then delete the keys the old node no longer owns. No other node is touched.
- Remove a node: copy everything it holds to the next node clockwise, then remove it from the ring. Only that neighbor is affected.
- Result: minimal data movement compared with `mod N`.
- Not covered in the lesson: with few nodes the ring can be unbalanced, and production systems usually place each node at many points on the ring (virtual nodes) to even out load.
- Exercise from the course: read the instructor's 2020 blog post on consistent hashing and implement it in your language with a sorted array and binary search.

**Interview line:** "Consistent hashing places nodes and keys on a hash ring; a key belongs to the next node clockwise. When a node is added or removed only its neighbor's keys move, instead of most keys as with hash mod N. It only tells you who owns a key; I still handle the data movement."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| What problem does consistent hashing solve? | Data ownership with minimal data movement when nodes change |
| Why does hash mod N fail for stateful nodes? | Changing N remaps most keys, forcing large data transfers |
| Does it work for stateless servers? | Yes, `mod N` is fine there since any server can serve any request |
| Who owns a key on the ring? | The first node clockwise from the key's hash |
| What happens when a node is added? | Only the next node's keys that now fall before the new node move |
| What happens when a node is removed? | Its data goes to the next node clockwise |
| Is it a service? | No, it is a function call in the proxy or load balancer |
| How is it implemented? | A sorted array of node positions plus binary search |

## 17. Introduction to big data tools

Source: lesson 25 (introduction to big data tools).

**Diagram: Big data job**

```mermaid
flowchart LR
    J[Job] --> M[Coordinator]
    M --> W1[Worker: part 1]
    M --> W2[Worker: part 2]
    M --> W3[Worker: part 3]
    W1 --> R[Merged result]
    W2 --> R
    W3 --> R
```

**What big data processing is**

- A set of tools that process data in a distributed way on commodity hardware (ordinary general-purpose cloud machines, not costly specialized hardware): divide and conquer when one machine isn't enough.
- Uses: analytics, training ML models, moving, transforming and enriching data between databases, warehouses and other systems, not just sums and averages.

**Word-frequency example (1 TB of text)**

- Single machine: read once, update an in-memory hash map per word (O(n) over the data).
- Parallelize: 10 threads each handle 100 GB. But with 10 TB, or limited CPUs per machine, you need many machines.
- Distributed version: split the file into partitions, give one to each server, each computes its own word counts, then send them to a coordinator that merges them. The user submits the job to the coordinator only.
- Hard parts the coordinator must handle: a machine crashing mid-chunk, partial results, a machine that never responds, ensuring completion, clean-up of temporary files, logging and error reporting. You don't want to rewrite this each time, which is what big data tools provide: you write only the business logic.

**Tools**

- Spark: large-scale processing on commodity hardware with one master (coordinator) and many workers. If a worker dies, its chunk is reassigned to another. Has connectors for most databases and warehouses (MySQL, Postgres, MongoDB, Redshift) and uses data frames.
- Example 1: merge users, orders, payments and logistics databases into a warehouse such as Redshift, in parallel.
- Example 2: read blog-published events from Kafka, enrich each with user and payment details from databases, and write to Elasticsearch for dashboards (Spark Streaming).
- Others named: Flink, DuckDB, Flume, NiFi, Pinot, Airflow, Airbyte, Hadoop/HDFS and MapReduce. The lesson says to know Spark well and treat the rest as optional.
- Exercise from the course: run Spark locally on a sales dataset using data frames; then build a Spark Streaming job that reads blog-publish events from Kafka, looks up user details and writes enriched JSON files to disk.

**Interview line:** "Big data tools distribute a job across commodity machines: a coordinator splits the data, workers process partitions, and the tool handles failures, retries and completion. I use Spark for batch and streaming jobs, and write only the transformation logic."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| What is commodity hardware? | Ordinary general-purpose machines, not specialized and costly hardware |
| Why use a distributed processing tool? | One machine can't handle the data or compute time, and failure handling is hard to build yourself |
| What does the coordinator do? | Splits the job, assigns chunks, handles failures, merges results |
| What if a worker dies in Spark? | The coordinator reassigns its chunk to another worker |
| Which tool to learn first? | Apache Spark, including Spark Streaming |
| Is big data only aggregations? | No, also copying, transforming and enriching data |

## 18. Case study: e-commerce product listing page

Source: lesson 26 (design e-commerce product listing). The remaining lessons (27 to 36) are case studies, which follow in later sections.

**Diagram: E-commerce product listing**

```mermaid
flowchart LR
    Cu[Customer site] --> LB[Load balancer]
    Ad[Admin site] --> LB
    LB --> API[Catalog backend]
    API -->|writes and reads| P[(Primary)]
    API -->|reads| R[(Replicas)]
    P -. replication .-> R
```

**Reuse:** size the data first. Replicas need no invalidation, a cache does.

**Requirements:** a small shop owner with about 100 products. The owner adds, updates and deletes products; customers browse the catalog. No payments. Traffic from customers is read heavy; writes come only from the owner.

**Design steps**

1. Storage: estimate the size. 100 items at about 1 KB each is about 100 KB, which fits on one node easily. The data has structure (title, description, color, reviews), so a relational database is fine; nothing fancier is justified.
2. Access: HTTP APIs, since every client understands it. Several API servers behind a load balancer with a domain name (e.g. `api.mystore.com`): a three-tier setup of users, compute and storage. From here on the diagram draws a load balancer plus servers as one box, called the catalog backend service, in front of the catalog database.
3. Customer front end: a catalog frontend service that calls the backend.
4. Admin UI: a separate frontend for the shop owner that calls the same backend APIs. Kept separate because user and admin code should not be tangled (bugs, and an admin code base is easier to attack if shipped with the customer app). The backend checks admin privileges on each write.
5. Scaling each piece:
   - Customer frontend and backend: stateless, so add API servers behind their load balancers using auto-scaling on request volume.
   - Admin UI: very low load, so one server behind a load balancer; auto-scaling keeps a minimum of one running (an AWS target group, for example, can maintain a minimum count) for availability.
   - Database: read heavy, so add read replicas. The backend opens one connection to the primary and one to each replica and picks one at random for each read; writes go to the primary.
6. Myth busted: the primary doesn't have to be write-only. Since writes are rare, the primary can serve reads too.

**Read replicas vs cache here**

- A cache would also scale reads but introduces invalidation when the owner updates a product. Replicas get updates automatically through replication, so no invalidation is needed. Adding a cache is still valid if you handle invalidation; just don't add one only because it exists.

**Exercise from the course:** design the schema, load 100 random rows, write the backend API, set up replication with two database connections (primary and replica), alternate reads between them, change data on the primary and see it appear on the replica; as a stretch add a cache and notice the invalidation problem.

**Interview line:** "I size the data first (100 items is about 100 KB, so one relational node), put stateless servers behind a load balancer, keep admin and customer front ends separate, and scale the read-heavy database with replicas rather than a cache because replication avoids cache invalidation."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| How to choose the database here? | Estimate the data size; small and structured, so relational |
| Why separate admin and customer front ends? | Isolates bugs and keeps admin code away from public users |
| How to scale reads? | Read replicas, with the backend spreading reads across connections |
| Can the primary serve reads? | Yes, there is no rule that it can't |
| Replicas or cache? | Replicas avoid invalidation; a cache needs invalidation on every update |
| How to keep the admin UI available? | A load balancer with auto-scaling set to a minimum of one server |

## 19. Case study: API rate limiter

Source: lesson 27 (designing an API rate limiter).

**Diagram: API rate limiter**

```mermaid
flowchart LR
    C[Client] --> G["Gateway or middleware<br/>with limiter library"]
    G -->|count per user, with expiry| R[(Sharded Redis)]
    G -->|under limit| S[Service]
    G -->|over limit| X[429]
```

**Reuse:** a library avoids the network hops of another service.

**Requirements:** limit the requests in a given period (e.g. 1,000 per second, drop the rest); let developers set thresholds at a granular level (per API route, e.g. via an annotation); and add no meaningful overhead to each request. A breach returns HTTP 429 (too many requests).

**Where it sits (first line of defense)**

- At a front-end proxy, load balancer or API gateway: the proxy asks the rate limiter, and a rejected request never reaches the service.
- Or in the service's middleware (code that runs before the handler): the request reaches the service, which then checks the limiter and returns 429.
- Choose based on whether you have a single entry point. Neither is the only way.

**Algorithm: fixed window (start simple)**

- Allow N requests per user per time window. Keep a counter and reset it when the window ends. Resetting is the same as deleting the key.
- This needs a fast key-value store with expiry, so Redis: `count++` on each request with an expiry equal to the window. (Atomic increment plus expiry is my addition; the lesson doesn't detail it.)

**Architecture decisions**

- First idea: a rate limiter API service with a load balancer in front of Redis. Problem: every request now pays several extra network hops, which breaks the "no overhead" requirement.
- Better: make the rate limiter a library, not a service. The proxy or payment service imports it and talks to Redis directly, saving the hops. The rate limiter then boils down to Redis plus library code (a pip or npm package, a Java library).
- Scaling the Redis store:
  - Vertical scaling: fine up to a point. It is the source of truth here, not a cache.
  - Read replicas: not useful, because every request writes (`count++`), so traffic isn't read heavy.
  - Sharding: yes. Keys are per user, IP or token, so there are no cross-shard queries. The library hashes the user id modulo the number of shards to choose a Redis node.
  - The library finds the Redis nodes from a small central configuration (a database row or a file in S3) read at startup and refreshed periodically, and opens a connection to each node.
- Storage math: per entry about 8 bytes (4-byte user id plus 4-byte count) or 20 bytes (16-byte IP or token plus count). For 100 million users at 20 bytes, that is 2 GB (the lesson wrote "200 MB, equal to 2 GB"; 100 million times 20 bytes is 2,000 MB = 2 GB). So storage isn't the problem; compute is, since each request increments a counter. That's why you shard.
- Admin console: a small Django-style server talking directly to Redis, so internal developers or product managers can see metrics (unique users, number rate limited) and change or exempt limits. Very low traffic (10 to 15 requests per day), so one server is enough.

**Lesson to take:** more boxes don't make a better system. Remove services that only add hops.

**Exercise from the course:** read about leaky bucket, fixed window and sliding window, and implement each on Redis as a library.

**Interview line:** "I put the rate limiter in the proxy or middleware as a library that talks directly to a sharded Redis, using a counter with expiry per user (fixed window). A separate rate limiter service would add network hops, so I avoid it. I shard because compute, not storage, is the bottleneck."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| What status code on breach? | 429 Too Many Requests |
| Fixed window algorithm? | Count requests per key in a window, reset at the window's end |
| Why Redis? | Fast key-value store with key expiry |
| Why a library, not a service? | Avoids extra network hops on every request |
| Why not read replicas? | Every request writes a counter; traffic is not read heavy |
| How to shard? | Hash the user id, IP or token modulo the number of Redis nodes |
| Is storage or compute the bottleneck? | Compute: 100 million users at 20 bytes is only 2 GB |
| Other algorithms to know? | Sliding window and leaky bucket |

## 20. Case study: notification service

Source: lesson 28 (designing and scaling notifications).

**Diagram: Notification service**

```mermaid
flowchart LR
    T[Teams] --> CS[Control service]
    CS --> Meta[(Templates)]
    CS -->|single| PQ[[Priority queues P1 P2 P3]]
    CS -->|bulk| BQ[[Bulk queue]]
    BQ --> It[Iterator servers]
    It --> UR[(Users replica)]
    It -->|already sent?| BF[(Bloom filter)]
    It --> PQ
    PQ --> W[Workers]
    W --> Pr[Email, push and SMS providers]
    W --> BF
```

**Reuse:** separate priorities so bulk work cannot starve urgent work.

**Requirements:** send notifications to users over several channels (email, Android push, iOS push, SMS), horizontally scalable, with high fan-out. Design for extensibility, and anticipate unstated needs.

**Build-up**

1. Templates: a notification control service where teams define templates with variables (e.g. `Hi {{user.name}}, ...`, in Jinja or the language's template engine), stored in a small relational notification meta database. About 10,000 templates at 500 bytes is about 5 MB, so one database is plenty.
2. Channels via providers with SDKs (Mailgun or SES for email, OneSignal for push, Twilio for SMS). These calls are network heavy, so the sending servers need good network bandwidth.
3. Make sending asynchronous: the control service looks up the template, fills in the variables and puts a complete message (user, channel, final body) on a queue (SQS or RabbitMQ). Workers hold the provider SDKs, are stateless, need no database, and just emit. If a provider is down, the worker retries, and an unacknowledged message reappears after the visibility timeout, so delivery happens late rather than never. The control service stays free for other requests.
4. Bulk notifications ('everyone', or a segment such as inactive 7 days, Android, Bangalore): iterating over millions of users doesn't belong in the control service. It puts bulk requests (with the filter or cohort) on a second queue. Iterator servers read the users table (use a replica of the users database to protect production), apply the filter, build each final message from the template and push it to the sender queue.
5. Priorities: a marketing blast to 100 million users would delay an appointment reminder in a single queue (starvation). Use several queues with workers per priority: P1 for transactional (payments, appointment reminders), P2 default, P3 for marketing. More priority levels can be added.
6. Deduplication: if the iterator crashes after 500,000 messages and restarts, users get the same marketing message twice. This matters for marketing, not for transactional messages (two order-placed notices are tolerable). Keep a notification tracker recording that a user got a given campaign:
   - Key-value entries of user id plus campaign id: 8 bytes each. For 100 million users and 5 campaigns that is about 4 GB.
   - Better: a Bloom filter per campaign in Redis. Workers add the user id after sending; the iterator checks before enqueuing and skips when the filter says yes. A false positive means a user might miss a marketing push (the lesson says dropping around 5 percent of a campaign is acceptable), which trades a little correctness for much less memory (megabytes instead of gigabytes).
   - Check at the iterator, before enqueuing, so duplicates are never queued.

**Scalability recap:** stateless API servers; managed queues; small meta database; iterators reading from replicas; sharded Redis for Bloom filters; workers added per queue as needed.

**Interview line:** "The control service renders a complete message and drops it on a priority queue; stateless workers send it and retry; a separate iterator service handles bulk fan-out from a user replica; priority queues stop marketing from starving transactional messages; and Redis Bloom filters stop duplicate campaign sends cheaply."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| Why make sending asynchronous? | Provider outages and retries would otherwise hog the control service |
| Why do messages carry the full final body? | Workers stay stateless, with no database dependency |
| Who handles bulk fan-out? | Separate iterator servers, not the control service |
| Why priority queues? | To stop marketing blasts from delaying transactional notifications |
| How to avoid duplicate marketing sends? | A tracker of sent campaign and user pairs, checked by the iterator |
| Why a Bloom filter for the tracker? | Megabytes instead of gigabytes; false positives are acceptable for marketing |
| Why read users from a replica? | Not to load the production users database |

## 21. Case study: real-time abuse masker

Source: lesson 29 (designing a real-time abuse masker).

**Diagram: Real-time abuse masker**

```mermaid
flowchart LR
    V[Viewers] <-->|WebSocket| S["Stream server<br/>trie in memory"]
    A[Admin UI] --> F[(Word list in S3)]
    F -->|loaded at boot| S
```

**Reuse:** not everything needs to be a service.

**Problem:** a live stream served by one server, with a chat box. Abusive words in chat messages must be masked in real time (replaced with stars, or deleted). The point of the lesson: not everything needs to be a service.

**Chat mechanics:** viewers connect to the server over WebSockets, usually through Socket.IO (a library on top of the WebSocket protocol). A Socket.IO room is the live stream; a message sent in a room is broadcast to everyone in it. The masking logic runs on the server before broadcasting.

**Abuse dictionary:** a text file with one word per line, stored in S3 and downloaded by the live stream server when it boots.

**Matching approaches**

1. Set lookup: split the message into tokens, check each token in a hash set, mask on a hit, join. Simple, but it builds a token list and does a string lookup for every word, which is wasteful for real-time work.
2. Trie (better): load the abuse words into a trie. Walk the message character by character while walking the trie node by node; on a mismatch or a non-letter, reset to the trie root. A word that ends on a terminal node is replaced with stars while building the output string. Total cost is O(n) in the message length, which is the best possible. (My caveat: the lesson's simple walk matches whole words; handling a bad word embedded inside a longer word is a design choice.)

**Architecture decisions**

- No databases offer a trie, so there is nothing to "look up" in a store.
- Poor design: an abuse-masking service called over HTTP for each message. The comparison takes microseconds, while the network call (and, on HTTP/1.1, TCP connection setup and teardown) adds milliseconds of latency per message.
- Better: keep the trie in the live stream server's memory. At boot, download the abuse list from S3 once (about 5,000 lines is tiny), build the trie, then serve with no network calls in the message path. It's a library, not a service.
- Updating the list: a small admin UI that loads the S3 file into a text box and saves it back. The live stream server picks up the change the next time it boots (restart or reload needed; the lesson does not describe hot reload).

**Exercise from the course:** build a Socket.IO chat room, host the abuse list somewhere (e.g. GitHub), download it at startup, build a trie, and write the O(n) masking function.

**Interview line:** "I keep the abuse dictionary in an in-memory trie loaded from S3 at boot, so masking is an O(n) pass on the server with no network call. A separate masking service would add more latency than the comparison costs."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| How do chat messages reach all viewers? | Socket.IO rooms over WebSocket connections |
| Why a trie instead of a set? | A single O(n) pass with no tokenizing or per-word string lookups |
| Where is the dictionary stored? | A text file in S3, loaded into memory at server boot |
| Why not a masking service? | A network call costs far more than the in-memory match |
| How is the list updated? | An admin UI edits the S3 file; servers reload on boot |
| Is a database needed for the trie? | No, none provides one; keep it in process memory |

## 22. Case study: Tinder-style feed

Source: lesson 30 (designing a Tinder feed).

**Diagram: Tinder-style feed**

```mermaid
flowchart LR
    App[App] --> API[API]
    App -->|location| Geo[(Redis geo)]
    API --> Q[[Queue]]
    Q --> Gen[Feed generator]
    Gen --> Geo
    Gen --> Prof[(Profiles)]
    Gen --> BF[(Bloom filter per user)]
    Gen --> Feed[(Feed table)]
    API --> Feed
    API -->|both said yes| M[(Matches)]
```

**Reuse:** one record per feed item, never one ever-growing list.

**Problem:** show each user a feed of nearby profiles with common interests; support swipe left (no) and right (yes); never show a profile the user has already swiped; create a match when both swipe right. Lesson goals: geospatial data and efficiency at scale.

**Feed criteria:** proximity first, then common interests (without either, users just swipe left).

**1. Location**

- The app periodically sends latitude and longitude over HTTP (the auth token in the header identifies the user). Only the current location is kept, not history.
- Size: user id 4 B + latitude 4 B + longitude 4 B = 12 B per user; 50 million users is 600 MB. Data isn't the problem; the write and query load is. So the store must support geospatial queries, accept fast writes and shard easily: Redis (key is the user id, geo support for radius queries).

**2. Interests / profiles**

- Social login (Facebook, Google, Twitter): after the user authorizes, the auth service pushes a message (Kafka or SQS; login is rare so it doesn't matter which) and enricher workers call each provider's API with the token and save what they get in a profile database. Users also write their own bio.
- Auth DB: MySQL or Postgres. Profile DB: a NoSQL document store (MongoDB, DynamoDB), not for scale but because the provider data is semi-structured with no common schema. Access is by user id only.

**3. When to generate the feed**

- The client shows about 10 profiles and calls the backend when it is about to run out (say near the 8th). Simpler than the server counting what each user has seen.

**4. Feed database** (potentially n x n entries: 50 million squared is 25 x 10^12 in the worst case), so it must shard heavily; access is by user.

- Never store the whole feed as one list in one document: it is unbounded and hits document size limits.
- Use one record per feed item: partition (hash) key user id, sort (range) key created-at, descending, in DynamoDB.
- Trade-off for the item content: store only the candidate user id (cheaper storage, but a profile service call per item at serve time) or embed the candidate profile (no extra call, but duplicated data, stale if the profile changes, and more storage). No single right answer.

**5. Feed generator**

- The feed API puts a message on a queue; a feed generator service finds the nearest users in Redis, loads their profiles, picks the best matches (for example, fetch 50 and keep the best 10) and writes them to the feed database. Asynchronous but must be fast, so scale the workers.

**6. Swipes and matches**

- No separate swipe database: add an `is_interested` attribute to the feed item (null by default, false for left, true for right).
- On a right swipe by A on B: mark A's item; then check B's feed for an entry for A. If it exists and is true, create a match. If B has no entry for A or said no, do nothing.
- A match database (key value, with a unique match id, e.g. a UUID) feeds the messaging service and other features.

**7. Zero repetition**

- Indexing the feed on candidate id would be wasteful. Use a Bloom filter per user in Redis (say about 10 KB each) that records every swiped profile. The generator checks it before adding a candidate to the feed, and updates it on every swipe.
- Cost: false positives mean a few unseen people are skipped, which is fine among a million candidates.

**Exercise from the course:** play with Redis Bloom filters and Redis geospatial radius queries (e.g. all users in a 5 km radius).

**Interview line:** "Proximity comes from Redis geo queries on current locations; profiles from a NoSQL store filled by enrichers after social login; a feed generator writes per-user feed items (user id partition key, created-at sort key) to DynamoDB; swipes are an attribute on the feed item; and a per-user Redis Bloom filter prevents repeats."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| Why Redis for location? | Geo queries, fast writes, shardable; the data is only 600 MB, so load is the issue |
| Why a NoSQL profile store? | Semi-structured provider data with no fixed schema |
| Why not store the feed as one list per user? | Unbounded growth would exceed document size limits |
| Feed table keys? | Partition on user id, sort on created-at |
| Where are swipes stored? | An is\_interested attribute on the feed item |
| How is a match detected? | The other user's feed item for you is also marked interested |
| How to avoid repeats? | A per-user Redis Bloom filter checked by the generator |
| When is the next feed fetched? | The client asks when it's nearly out of profiles |

## 23. Case study: Twitter trends page

Source: lesson 31 (designing Twitter trends).

**Diagram: Twitter trends**

```mermaid
flowchart LR
    Tw[Tweets] --> K[[Kafka]]
    K --> N[Fetch news links and cluster]
    N --> ES[(Elasticsearch clusters)]
    K --> Cl[Clean and tag entities]
    Cl --> Ct[(Counts per time window)]
    Ct --> Rank[Score and rank]
    Rank --> Job[Periodic enrich job]
    ES --> Job
    Job --> Tr[(Trends table)]
    API[Trends API] --> Tr
```

**Reuse:** do the heavy work in the background and serve a precomputed table.

**Problem:** the trends page shows trending topics and entities (not just hashtags). Clicking a trend shows a representative image and top articles from reliable sources. Lesson point: a simple-looking feature hides many components; build it one piece at a time from input to output.

**A. Input: tweets into Kafka**

- About 350,000 tweets per minute. Ingestion must be asynchronous: the API stores the tweet in the tweets database (sharded by user id, so a user's timeline stays on one shard and cross-shard queries are minimized) and publishes an event to Kafka (high write throughput and durability).

**B. Path 1: news clusters (the content behind a trend)**

1. Filter tweets that link to approved news sources (and replies or comments on them). Extract the URLs and push them to another Kafka topic.
2. Fetch each URL's page (title, image, body) and store it in a key-value database: URL, tweets that share it, and metadata.
3. Cluster the articles and tweets with any suitable algorithm (supervised or unsupervised, e.g. TF-IDF vectors; the lesson treats the algorithm as data science, out of scope). A predefined topic taxonomy (sports, cricket, politics...) exists, while clusters capture fine-grained events (a specific series). Rank clusters by recency as well as size, since recent events matter more.
4. Store each cluster in Elasticsearch: top n articles, a reference image, keywords and top tweet links. Elasticsearch because the queries are text-search style (e.g. 'cricket' returns the clusters for several different matches).
5. A news clustering service exposes an API over Elasticsearch.

**C. Path 2: what is trending (entities)**

1. A second consumer on the tweets Kafka drops low-quality and gameable tweets (plain replies, sensitive content, repeated tweets by one user, spam scripts) and writes clean tweets to another topic. Physically this can be one Kafka cluster with two topics.
2. Tag each clean tweet with domain and entity (domain: cricket; entity: a series or a person). Done with named entity recognition (NLP that spots places, people and so on) plus WordNet (a linked network of words) to map to real-world entities.
3. Aggregate counts per entity per time window in a key-value store.
4. A scorer and ranker continuously scores entities, merges duplicates (two spellings of one name) and ranks by popularity. The output is the candidate entities database.

**D. Serving**

- Reads must be cheap, so precompute. A periodic job (every 5 to 10 minutes) takes the top candidate entities, enriches each through the news clustering service (image, articles, keywords) and writes the finished trend data to a trends database. The trends API just reads that table. The write path is heavy and background; the read path is optimized.

**Exercise from the course:** draw the full diagram on paper; then pick a news clustering problem on Kaggle and solve it, since clustering is the new part here.

**Interview line:** "Tweets go through Kafka; one branch clusters news links into Elasticsearch, the other cleans tweets, tags entities with NER and counts them per time window; a scorer ranks candidates; a periodic job enriches the top ones and writes them to a precomputed trends table that the API reads."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| Why Kafka for input? | High write throughput and durability for 350,000 tweets per minute |
| Why Elasticsearch for clusters? | Search-style queries over cluster text, keywords and metadata |
| How are clusters ranked? | By recency as well as size |
| Why filter tweets before trend scoring? | To keep out spam and make it hard to game |
| How are entities extracted? | Named entity recognition with WordNet mapping |
| Why a precomputed trends table? | The read path stays fast; heavy work runs in the background |
| Why entities, not hashtags? | Many hashtags can refer to one entity, which can be merged and ranked as one |

## 24. Case study: URL shortener

Source: lesson 32 (designing a URL shortener).

**Diagram: URL shortener**

```mermaid
flowchart TD
    subgraph Create
        A[API server] -->|random server and range| T[(Ticket servers)]
        A -->|base-62 code| KV[(Code to URL store)]
    end
    subgraph Redirect
        U[Browser] --> B[API server]
        B --> C[(Redis)]
        B -->|on miss| KV
        B --> K[[Kafka]]
        K --> An[(Analytics store)]
        B -->|301| U
    end
```

**Reuse:** hand out ranges so many nodes can create unique ids.

**Requirements:** generate pseudo-random, human-readable short URLs that are hard to guess; visiting one redirects to the original. Custom aliases are out of scope. Scale: 100 million new URLs per month. Lesson goals: partitioning, sharding and an out-of-the-box id scheme.

**Why the obvious ideas fail**

- Hash the URL (MD5, SHA-256): the output is too long (SHA-256 is 256 bits; the lesson says '16 bytes', but 256 bits is 32 bytes, still far too long to be short). Also hashing is deterministic, so two users shortening the same URL get the same short link and you can't give each owner separate click statistics.
- Auto-increment id as the code: short, but predictable (1729, 1730...), so anyone can scrape every link.
- Encode the auto-increment id: map the id to a string with a base-62 alphabet (a to z, A to Z, 0 to 9 = 62 characters, so 6 bits per character). Example from the lesson: id 79 is `1001111`; left-pad to 12 bits as `000001 001111`, giving `b` and `p`, i.e. `bp`. Encoding, not encryption.
- Shuffling the character map hides the pattern but only a little: sequential ids still yield predictable neighbors. The root cause is the sequential ids, so the id must be unique and pseudo-random.

**Storage**

- A key-value store: short code to original URL plus metadata (created by, last accessed). Shortcode needs a unique key. About 8 bytes of code plus 120 bytes of URL per row, at 100 million per month is about 12.8 GB per month. Storage isn't the issue; request load is, so use a shardable key-value store (or a relational one with manual sharding).

**Redirect path**

- API server looks up the code (Redis cache first, since new URLs are hit most; then the database), puts an analytics event on Kafka (IP, user agent, OS, optional location from the request headers) before replying, then responds with an HTTP 301 so the browser redirects. (My note: 301 is cacheable by browsers, so repeat clicks may bypass your server and analytics; 302 avoids that. The lesson uses 301.)
- Kafka consumers write into a stats store (Elasticsearch or MongoDB, both strong at aggregations) that feeds a dashboard (e.g. Grafana) sold to customers as analytics.

**Generating the id: ticket servers with ranges**

- Need unique, pseudo-random, collision-free integers, atomically, at scale. Peak load is roughly 4,000 requests per minute (average about 2,000: 100 million per month is about 3 million per day, 125,000 per hour), so more than one node.
- Small-scale idea: a database table of ranges (id, start, end, current), e.g. 0 to 1000 split into four ranges of 250. To get an id: pick a range at random, then in one transaction read `current` and increment it by one. Because the range is picked at random each time but increments within the range, ids look scattered but never repeat. The id is then encoded with the custom base-62 map in the API server's memory.
- API servers know the ticket servers and their range ids (loaded at startup).
- Sizing the id space:
  - 32 bits is about 4 billion, which lasts about 40 months at 100 million per month. Too short.
  - 64 bits: 1.84 x 10^19 / 10^8 per month, about 1.5 x 10^10 years. Safe. A 64-bit id is 11 characters at 6 bits each.
  - Want codes 3 to 8 characters long: 18 bits minimum to 48 bits maximum. The lesson uses 2^18 as about 100,000 (really 262,144) and says 2^48 is 5.6 x 10^14 (really about 2.8 x 10^14); the method is right, the exact figures are a little off. Use big integers (64 bit) for range start and end.
  - One range lasts a year: 1.2 billion ids (12 months x 100 million). The number of ranges is the space divided by that: roughly 500,000 (the lesson's figure; with the corrected 2^48 it would be around 230,000, which doesn't change the design).
- Spread the ranges over several ticket servers, each owning a distinct subset. Randomness comes from choosing a ticket server at random, then a range at random, then the incrementing counter.
- Scraping can never be fully prevented (rate limiting helps); the huge space of 3 to 8 character codes just makes it unrewarding.

**Exercise from the course:** implement the integer-to-string encoding and back with a custom bit map; explore what request headers give for analytics (OS, browser, location) and visualize in Elasticsearch; implement the range transaction on two small database instances.

**Interview line:** "I don't hash and I don't expose auto-increments. Ticket servers hold many ranges; the API server picks a server and a range at random and atomically increments the range's counter, then base-62 encodes the integer with a private map. Redirects go through a Redis cache and publish click events to Kafka for analytics."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| Why not hash the URL? | Too long, and identical URLs get identical short links |
| Why not use the raw auto-increment id? | It is predictable, so links can be scraped |
| Characters in a short code? | 62: a-z, A-Z, 0-9; 6 bits each |
| What is a ticket server? | A database of id ranges that hands out unique integers atomically |
| How does it get randomness without collisions? | Random range choice plus an atomic counter within the range |
| Why 64-bit ids? | 32 bits runs out in about 3 years at this scale |
| Which status code redirects? | 301 in the lesson (302 if you want every click to reach the server) |
| Why Kafka on redirect? | To capture click analytics without slowing the response |

## 25. Case study: Pastebin / GitHub Gists

Source: lesson 33 (designing GitHub Gists and Pastebin).

**Diagram: Pastebin / Gists**

```mermaid
flowchart LR
    U[User] --> API[API server]
    API --> S3[(S3: file)]
    API --> DB[(Metadata)]
    Cron[Daily cleanup] --> DB
    Cron --> S3
    API --> K[[Kafka]] --> ES[(Analytics)]
```

**Reuse:** derive the file path instead of storing it, and skip a cache when reads are rare.

**Requirements:** store a text file (up to 10 MB) and share it by URL, public or secret (anyone with the link can open it; secret means it isn't listed on the owner's profile); optional expiry with automatic deletion; unique URLs; only the owner can edit. Lesson goals: don't store what you can derive, and design cost-effectively instead of reflexively adding a cache.

**Storage decision by numbers**

- 10 million writes per month at up to 10 MB each is a worst case of 100 TB per month. If each file is read about 50 times, reads total about 5 PB per month.
- Files this large shouldn't sit in relational rows. Store the file in S3 and the metadata in a relational table.
- Metadata row: UUID (36 bytes, generated by a UUID library, not a service), file name (display only, about 120 bytes), created-at, visibility (public or secret), owner id, expiry time. About 168 bytes per row, so 10 million rows is about 1.7 GB per month. Storage is not the issue; one node is fine, but be ready to shard (a relational database with manual sharding, or a key-value store like DynamoDB which shards for you).

**Derive, don't store:** the S3 path is built from other columns, e.g. `paste-bucket/<owner id>/<file uuid>`, so it isn't stored. Saving space in every row is the 'cost-efficient design' point.

**Flows**

- Upload: API server generates the UUID, builds the path, uploads to S3, then writes the metadata row (and returns the URL, e.g. `gist.example.com/<uuid>`).
- Read: API server extracts the UUID, reads the metadata row (owner, expiry), checks expiry, builds the S3 path, fetches the file and returns it, or returns 404 if missing or expired. All reads go through the API server (not direct S3 links) so authorization and expiry are enforced.

**Caching: deliberately not by default**

- Reads are few (maybe 5 to 50 per file), so a cache buys little and costs infrastructure.
- If you do cache: only small files (around 1 to 2 KB, not 10 MB blobs in RAM), and only files whose access is steady and declining, not ones that spike and die. Decide using analytics on real access patterns.
- Principle: caching is a trade-off with its own cost, not a magic fix.

**Expiration**

- Reads check expiry against the metadata and return 404 when expired.
- A periodic cleanup job (say daily) finds expired rows, deletes the file from S3 and the row from the database: a hard delete, with no archive, since keeping deleted sensitive data creates compliance risk. Keep it simple: batch deletes once a day.

**Fault tolerance:** a daily backup of the metadata database to S3 for disaster recovery (managed cloud already restarts crashed processes).

**Analytics:** on each access the API server extracts request header data (IP, location, OS, user agent), pushes an event to Kafka; consumers write to Elasticsearch; dashboards via Kibana or Grafana, and internal teams can use the same store. Only recent data stays in Elasticsearch; an archiver job moves anything older than six months to S3 to keep the cluster small and cheap.

**Exercise from the course:** capture request data into Elasticsearch and build dashboards in Kibana or Grafana (write aggregation queries); write a cleanup job and compare deleting 1 million rows one at a time against batches of 100, 1,000 and 10,000.

**Interview line:** "The file goes in S3 and the metadata row in a relational database; I derive the S3 path from owner and UUID rather than storing it, check expiry on every read, run a daily cleanup job that hard-deletes expired files, and skip a cache because the reads are rare. Analytics goes through Kafka to Elasticsearch, with six-month-old data archived to S3."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| Database or S3 for the file? | S3: 10 MB files at scale would bloat database rows |
| What stays in the database? | Metadata only: UUID, name, created, visibility, owner, expiry |
| Why not store the S3 path? | It can be derived from owner id and UUID |
| Why skip a cache? | Few reads per file; large files would waste RAM; infrastructure cost |
| When would a cache make sense? | Small files with steady, slowly declining access |
| How is expiry enforced? | Check on read (404) plus a periodic cleanup that hard-deletes |
| Why archive old analytics to S3? | Keeps the Elasticsearch cluster small and cheaper |
| Why batch deletes? | Far faster than deleting rows one by one |

## 26. Case study: fraud detection system

Source: lesson 34 (designing a fraud detection system).

**Diagram: Fraud detection**

```mermaid
flowchart TD
    subgraph Online: within 200 ms
        T[Transaction API] --> F["Fraud service<br/>model in memory"]
        T --> DB[(Transactions)]
        F -->|fraud| Sup[Customer support]
    end
    subgraph Offline
        Sup --> SDB[(Support database)]
        SDB --> Spark[Spark: join and clean]
        DB --> Spark
        Spark --> S3[(S3 data)]
        S3 --> Train[Spark MLlib training]
        Train --> Model[(Model in S3)]
    end
    Model -->|loaded at boot| F
```

**Reuse:** train offline, serve from memory online.

**Problem:** before a bank transfer completes, check if it's fraudulent. If suspicious, notify or call the customer (for large amounts, support confirms by phone; for small ones, an SMS); the transfer proceeds only when confirmed. Lesson goal: see where big data tools fit and what problem they solve.

**Transaction path**

- Storage: a transactions table (source account, target account, amount, status, plus metadata like IP, region, location, target bank). Status moves through states (initiated, blocked, detected as fraud, allowed, done). An inserted row does not mean money moved. Relational is fine, sharded on source account (no cross-account joins or foreign keys needed), with manual sharding if required.
- Transaction API (load balancer plus API servers) registers the transaction, then calls the fraud detection service synchronously with the transaction and its features. The service must answer within 200 ms. If not fraud, the API completes the transfer; if fraud, support is notified and the transfer is held or aborted.

**Algorithm: random forest**

- The synchronous call needs a simple, fast algorithm. A decision tree asks successive questions (amount above a threshold? international? unusual hour?), built automatically using entropy. A random forest is many trees each built on different feature subsets (e.g. location and time; location and bank; time, user and bank); a transaction runs through every tree and the majority vote decides.

**Where the training data comes from**

- The only reliable labels come from customer support: when a customer reports fraud, support records it in the customer support database (tickets and notes).
- A distributed job (Apache Spark) periodically reads the support database and the transactions database (a single machine would be too slow at millions of customers), joins and cleans them into structured records: each transaction's features, whether it was fraud, and correspondence keywords, and writes them to S3.
- A second Spark job using MLlib (Spark's machine learning library) trains the decision trees on the S3 data and writes the model back to S3.

**Serving the model**

- A model is just a serialized file (here the serialized trees). When a fraud detection server boots, it loads the model file from S3, rebuilds the trees in memory, and exposes an API that classifies a transaction in a few milliseconds. If fraudulent, it notifies customer support and tells the transaction API.
- Flow recap: transaction API writes an entry, calls the fraud service, which uses the in-memory model; training happens offline and continuously via Spark and S3.

**Note:** real banks may use deep learning; the algorithm changes, but the architecture (labels from support, batch training on big data tools, model stored on S3, in-memory serving behind a synchronous API with a latency budget) stays much the same.

**Exercise from the course:** write a small Spark job (in PySpark) that extracts database data into multiple JSON files on local disk; learn how random forest classifies; explore Spark with MLlib for training.

**Interview line:** "The transaction API calls a fraud service synchronously within a 200 ms budget; the service holds a random forest in memory loaded from S3. Training runs offline in Spark and MLlib on data joined from the transactions and customer support databases, with labels from support tickets, and writes the model back to S3."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| Why must the fraud algorithm be fast? | It is called synchronously inside the transfer, with a 200 ms limit |
| What is a random forest? | Many decision trees on different features, decided by majority vote |
| Where do fraud labels come from? | Customer support tickets that mark transactions as fraud |
| Why Spark here? | The data is too large for one machine; distributed join and training |
| What is Spark MLlib? | Spark's library for distributed machine learning |
| What is a model file? | A serialized structure (e.g. the trees) a server loads into memory |
| Why S3 in the middle? | A central store for training data and models that all jobs and servers share |
| Does an inserted transaction row mean money moved? | No, only status done does |

## 27. Case study: recommendation engine

Source: lesson 35 (designing a recommendation engine). The running example is Amazon product recommendations.

**Diagram: Recommendation engine**

```mermaid
flowchart LR
    Src[(Orders, products, users)] --> Sp[Spark jobs]
    Sp --> S3[(S3)]
    S3 --> ML[Cluster items and users]
    ML --> G[(Graph database)]
    ML --> Gen[Generator]
    G --> Gen
    Gen --> Rec[(Per user list)]
    API[Recommendation API] --> Rec
    API -->|list used up| Gen
```

**Reuse:** precompute what is too slow to compute on request.

**Start naive:** recommend the most popular items to everyone. Simple, but not personal (it may suggest something already bought or far outside the user's price range). Personalization needs ML.

**Two ideas, and a good feed blends both**

- Content filtering (exploitation): show items similar to what the user already consumed (more books like Atomic Habits, songs like the one playing). Works well in niche use cases.
- Collaborative filtering (exploration): show what similar users liked, even if unlike anything the user has consumed. This is how new things (shows, books, products) get discovered. The ratio of exploration to exploitation depends on the product.

**Content filtering pipeline**

1. Spark jobs read the product and order databases, filter out poor items (e.g. rating below 3) and write to S3. Everything lands in one place on S3.
2. A clustering job (Spark plus MLlib; K-means or similar) groups products by features (title, description, type tokens).
3. Serve: given a product, find its cluster (the model is loaded from S3 by the recommendation service) and pick items from it, optionally dropping what the user already bought. Alternatively precompute similar items.

- Similarity: represent each item as a vector in n-dimensional space (one dimension per feature, e.g. word tokens). Cosine similarity is the cosine of the angle between two vectors: near 1 for close items, near 0 for unrelated ones. Euclidean distance is another common measure. More dimensions are not always better; dimensionality reduction is used.

**Collaborative filtering pipeline**

1. Cluster users instead of items: from order history, browsing history and user data on S3. Two users are similar if they buy or browse similar things, in some aspect (user clusters overlap: a person can sit in a books cluster with one user and an electronics cluster with another).
2. Load the user clusters and the orders into a graph database (Neo4j, Dgraph). The question 'items bought by users similar to me that I haven't bought' is a classic graph query (find the missing edge); graph databases are built for this and are a practical use of them, though usually overkill elsewhere.
3. Pick candidates: a cluster can have thousands of users, so choose a few at random, or the top most similar by score (using the similarity score), or the whole cluster if it is small.
4. Rank: for each candidate item predict the rating or likelihood this user would give it (for example a weighted average of similar users' ratings), sort in descending order.

**Serving**

- Recommendations are expensive to compute, so a recommendation generator runs continuously (reading from the graph database) and writes a precomputed list per user into a key-value recommendation database. The recommendation API just reads it, so the home page shows 10 instantly.
- When the list is exhausted, the front end sends an event (Kafka) that makes the generator produce more asynchronously.

**Exercise from the course:** draw the whole architecture on paper; learn clustering (solve a Kaggle clustering problem) and collaborative filtering (a Kaggle problem); set up Neo4j locally with random users and orders and write the query 'items I haven't bought but my similar users have'.

**Interview line:** "I blend content filtering (clustered items) with collaborative filtering (clustered users plus a graph query for what similar users bought that I haven't). Spark and MLlib build the clusters from data on S3; a generator precomputes ranked recommendations per user into a key-value store, so serving is a lookup."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| Exploitation vs exploration? | Show more of what the user likes vs surface something new |
| Content vs collaborative filtering? | Similar items vs what similar users liked |
| What is cosine similarity? | Cosine of the angle between two feature vectors; closer to 1 means more similar |
| Why a graph database? | Easy to ask 'what did similar users buy that I didn't' |
| How to choose among many similar users? | Random sample, top similar by score, or all if few |
| How to rank candidates? | Predict the user's rating for each and sort descending |
| Why precompute recommendations? | On-the-fly computation is too expensive and slow |
| When are more generated? | When the front end signals the list is exhausted |

## 28. Case study: web crawler

Source: lesson 36 (designing a web crawler). Approach: work backwards from the output, one small problem at a time.

**Diagram: Web crawler**

```mermaid
flowchart LR
    Sch[Scheduler and re-index requests] -->|hash domain onto ring| Q[[Queue per crawler group]]
    Q --> C[Crawlers]
    C --> UDB[(URL and domain database)]
    C --> D[Local disk]
    D --> Z[Zip and upload daemon]
    Z --> S3[(S3 batches)]
    S3 --> Sp[Spark parse]
    Sp --> Idx[(Inverted index)]
```

**Reuse:** work backwards from the output, and batch small writes.

**Goal and scope:** crawl a huge number of HTTP pages and build an inverted index (for each word, the list of documents that contain it). Relevance ranking is out of scope (TF-IDF is the keyword to look up). Scale and efficiency matter. A crawler (spider) starts from seed URLs, downloads pages, extracts links and visits them breadth-first. Scrapy is the well-known open source tool.

**1. Inverted index storage (the output)**

- Estimate: 1 billion pages with 32-byte ids, 1 million unique words, each word in about 1 percent of pages (10 million documents): 1 million words x 10 million ids x 32 bytes is about 320 TB (the key size of about 8 bytes is negligible). One node can't hold that, so use a distributed persistent key-value store such as DynamoDB.
- Space optimizations: compress rarely used lists (costs CPU to decompress); or a champion list, keeping only the top or most important documents per word (e.g. 1 million of 10 million).
- A search engine reads this index and applies relevance on top.

**2. Filling the index**

- A Spark (or Hadoop MapReduce) job reads batches of crawled pages from S3, parses the HTML (strip scripts, styles and tags, keep body text), tokenizes and updates the index. Distributed because one machine can't parse a billion pages.
- S3 layout: batch pages into zip files (batching is one of the best performance tricks; one S3 write per page is slow and costly). Partition by time in the path, e.g. `internet/<year>/<month>/<day>/<5-minute slot>/batch.zip`, so you know what is processed and what is recent.

**3. Getting pages to S3**

- Crawlers write pages to the local disk in the same time-based folder structure. A small daemon, running a few minutes behind the clock, zips finished folders, uploads them to S3 and deletes the local folder (new writes always go to the current time slot, so old slots are complete). If the daemon crashes the disk still has the data; if a disk is lost, you simply re-crawl.

**4. Coordinating crawlers: URL database**

- A shared database tracks, per URL: id, last crawled time and statistics of the last five crawls. Older crawl history is archived to S3 so documents stay small. Partition (shard) by domain so a domain's URLs sit on one node and crawling happens one domain at a time.
- Per-domain configuration (cool-down period, rank or reputation, name and icon) lives in a second collection in the same database. Don't create a new database for everything; reuse existing ones.
- Skip repeat crawls: before crawling, read the domain's cool-down; if the URL was crawled within that period (say a week), discard the request. Pages rarely change, and this avoids load on websites.

**5. Bloom filter (optional optimization)**

- Keep a Bloom filter of recently crawled URLs (Redis Bloom filter or your own). If it says no, the URL is definitely not recently crawled, so crawl it without hitting the URL database. If it says yes, check the database. Don't put all URLs in it: the size is fixed in advance, so it would fill up and the false positive rate would climb; rebuild it every few hours or days. You could skip the filter entirely since databases cache hot keys; add it only if you know why.

**6. Priority crawling:** run separate crawler groups per priority (e.g. news sites at P0, everything else at P1); each domain is assigned a priority.

**7. Triggering crawls:** crawlers read from a queue. Two sources feed it: a scheduler that finds pages not crawled for a long time (e.g. every three months by default), and user re-index requests (like submitting a sitemap.xml to Google).

**8. Duplicate content:** about 28 percent of the web is duplicate. Hash each page's content and skip pages whose hash is already stored (string comparison is too slow). A trade-off: hash collisions may skip genuinely new pages. It's optional.

**9. Which crawler owns which domain:** use consistent hashing. Hash the domain onto the ring; the crawler group at the next position clockwise owns it. Benefits: one group handles all of a domain (resolves DNS once and caches it, no overlap between crawlers), and if a group fails its domains move to neighbors. In the design there are several queues, one per crawler group; the scheduler or re-index request uses the ring to pick the queue. (The lesson mentions a ring of 2^120 slots; typical rings use 2^128 or 2^32, which doesn't change the idea.)

**End-to-end flow:** queue message, crawler, local disk, daemon zips and uploads to S3, Spark parses and tokenizes, inverted index in DynamoDB; with the URL database, domain configuration and optional Bloom filter deciding what to crawl.

**Exercise from the course:** write a small Scrapy crawler and ingest into Elasticsearch (learn how inverted indexes power search); skip a page crawled within the last minute; implement consistent hashing; run five crawler processes that never overlap using it.

**Interview line:** "I work backwards: a DynamoDB inverted index (about 320 TB), filled by Spark from time-partitioned zip batches on S3; crawlers write locally and a daemon batches uploads; a URL and domain database enforces cool-downs; consistent hashing assigns each domain to one crawler group, fed by a scheduler and a re-index queue."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| What is an inverted index? | Map from a word to the documents that contain it |
| Why batch pages into zip files? | One S3 write per page is slow and expensive |
| Why partition S3 paths by time? | Easy to find recent unprocessed batches |
| How to avoid re-crawling too soon? | A per-domain cool-down checked against last crawled time |
| Where does domain configuration live? | A second collection in the same URL database |
| Why not store every URL in the Bloom filter? | It would fill up and raise false positives; rebuild periodically with recent URLs |
| How to prioritize news sites? | Separate crawler groups per priority |
| How is a domain assigned to a crawler? | Consistent hashing of the domain onto a ring of crawler groups |
| What is a champion list? | Keep only the most important documents per word to save space |
| What triggers a crawl? | Messages from the scheduler or user re-index requests |

## Design worksheet

Copy this for your own design.

```text
Problem:
Core features (and what is out):
Scale: users, requests per second, data size, read to write ratio:

Components          Responsibility (one line each)
-

For each component:
  Storage:
  Scaling and fault tolerance:
  Async work:
  Communication:

What happens if ___ goes down?
Single points of failure:
Trade-offs I chose, and why:
```

```mermaid
flowchart LR
    Client --> Server --> Database[(Database)]
```

## Notes

- Corrected from the captions: the third shard range in lesson 7 is U to Z, and speech recognition slips such as "caskets" (cascades).
- Lesson 8 calls read replicas sharding without partitioning. Many sources call this replication and keep "sharding" for split data.
- Added beyond the lessons: PostgreSQL defaults to read committed, not repeatable read, and treats read uncommitted as read committed.
