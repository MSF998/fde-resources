# Foundational topics in system design, part 2

**Source:** Arpit Bhayani, System Design Masterclass, session 2 (Foundational Topics in System Design - II)

Main points from the session, for building and interviews. Session 1 covered the first two of the six building blocks of a system (database design, caching basics). This session covers caching at every level, then scaling, delegation, concurrency and communication, using a blogging app (Medium) as the running example. Concurrency is only a taster here; it gets a full session in week 2.

## 1. Caching at every level

**Idea:** a cache is anything that saves you an expensive computation or an expensive IO. It is not only "Redis in RAM". Question every component on the request path: can I cache something here, and what does it save?

```mermaid
flowchart LR
    U[User] --> B[Browser or app storage]
    B --> C[CDN]
    C --> L[Load balancer or API gateway]
    L --> A[API server RAM and disk]
    A --> R[Central cache]
    R --> D[Database and materialized views]
```

| Where | What you cache | What it saves | Catch |
| --- | --- | --- | --- |
| Browser, local storage, app | Static assets, JWT, API responses, a pool of recommendations | The whole network call and backend work | Limited size; stale until expiry |
| CDN | Not just images and video. Any bytes from the backend, including near-static API responses (for example a popular-searches endpoint cached for one hour) | The request never reaches your infrastructure | Inconsistent until TTL; CDN internals come in week 3 |
| Load balancer or API gateway | Responses, as with a CDN | Backend, central cache and database calls | **No invalidation API, only time based expiry** |
| API server RAM | A hash map or local Redis of hot entries | The network hop to the central cache | See below |
| API server disk | Cached responses written to the local disk | The network hop to a central cache or database | Same as RAM, but far more space |
| Database | Views and materialized views | Repeated joins and query planning | Must be refreshed, so best for slow-changing data |
| Central cache | Shared hot data (Redis) | Database load | One network hop; one more thing to run |

### API server memory and disk as a cache

- Memory is local to one server. With several servers, each holds its own copy, so copies can disagree.
- It still pays off when you do **not need strong consistency**: you save an expensive network call to the central cache. Typical for near-static data such as published blogs, where staleness for a while is fine and updates are rare.
- With **sticky sessions** (a user always hits the same server) the local copy of that user's data is not shared, so inconsistency is not a concern.
- RAM on an API server is scarce (an 8 GB machine also runs the OS and the app), so always set a TTL and an eviction plan.
- **Disk is under used.** A 20 GB disk typically holds 2 to 3 GB of OS and packages. Local disk is still much faster than a network call, so use it as a cache when slight inconsistency is fine. A learner from a bank said they used exactly this idea to speed up a system.
- Trade-off: you lose a single central view. Good only if different servers returning different answers for a while is acceptable.

### Materialized views

- If 80% of the load is the same six-table join and the data changes rarely, pre-join and store the result as its own table.
- Can include derived columns (for example total marks from per-subject marks).
- You must refresh it, usually with database triggers. Frequent updates mean frequent refresh, which slows things. Best for slow-changing data. Data engineers use these all the time for analytics.

### Examples from the room

| Example | Lesson |
| --- | --- |
| Personalised recommendations stored in the browser | Store about 50, show 10 chosen at random each time, refresh once a day. Fast, and users think it is fresh. Tune the refresh time so users are not confused by constant reshuffling |
| Config platform with 3 ms latency budget | Layers: in memory, then disk, then CDN or S3. Snapshot pushed on every change. Works because invalidation is rare and inconsistency is tolerable. They avoid a "fallback" that is never exercised, instead making every layer part of the normal path |
| Netflix and Cloudflare | Popular shows cached inside ISP data centres, closer than the CDN. Possible because the data does not change |
| A front end service that fans out to many APIs and caches | Also a cache, and effectively an API gateway |
| React Query and similar libraries | Client side response caching. Everywhere, "no one wants to repeat computation" (memoization) |

**Interview line:** "For each hop on the request path I ask what a cache there would save and what consistency I would give up. If the data is near static I cache close to the user, and I always set a TTL."

---

## 2. Scaling

Scaling means handling a large number of **concurrent** requests. A large total is easy, concurrency is the hard part.

### Vertical scaling and its real limit

- You can keep resizing a machine (16 GB to 32 to 1 TB), but not forever.
- The limit is **hardware**, not the cloud console. Components connect over buses that must match in protocol and capacity, like a phone that takes a 256 GB SD card but will not recognise 512 GB. Going higher needs different hardware, and a data centre may not have it.
- Good practice: start vertical (simple), move to horizontal later. Do not optimise early.

### Horizontal scaling

- Add machines. Gives **linear amplification**: if one machine handles 100 requests per second, 500 needs 5 machines.
- You only know the per machine number by **load testing**. There is no formula. Do not guess a figure for an instance type.
- **Autoscaling** adds instances when a rule trips (for example average CPU above 60%, add one). It only starts and registers machines behind the load balancer. You write the rules.
- It reacts too slowly for sudden spikes (a marketing push notification). For big campaigns, scale up beforehand, in coordination with marketing.

### Scale bottom up

Adding API servers just pushes more load to the database, caches and other services, which may fall over. Failures then cascade, and this is a leading cause of major outages.

```mermaid
flowchart BT
    DB[1. Database and central cache] --> S[2. Dependent services]
    S --> API[3. API servers]
    API --> U[4. Open to users]
```

For a campaign this is a team or org level effort. Dependent teams must scale first or share their own scaling rules.

### Scaling a database

The database is the most critical and most brittle part, so protect it. Three levers:

| Lever | How | Notes |
| --- | --- | --- |
| Vertical | Change the machine type | Easy, has a limit |
| **Read replicas** | One master takes writes, replicas copy it asynchronously. Reads go to replicas | Works because most apps are 90:10 or 99:1 reads to writes |
| **Sharding** | Split data into mutually exclusive subsets across masters (for example by hash of user id). Each can have its own replicas | Needed when write load or data volume outgrows one node |

```mermaid
flowchart LR
    API[API server] -->|writes and critical reads| M[Master]
    API -->|ordinary reads| R1[Replica 1]
    API -->|ordinary reads| R2[Replica 2]
    M -.->|replicas pull changes| R1
    M -.->|replicas pull changes| R2
```

Details:
- **Replication is pull based.** Replicas ask the master for changes. The master does not push.
- **Routing is your job** in the simplest setup. The API server opens one connection per database and picks it per use case. Profile reads can go to a replica. A bank balance read goes to the master, because replication lag could show a wrong value.
- **Sharding by hash** works the same way: the API server hashes the user id, picks the shard, uses that connection. Proxy layers exist, but learn the naive way first because not every database has one.
- **Vertical sharding** is a different split: put some tables in one database and some in another.
- Each database gets its own **connection pool**, since TCP connections are stateful and per pair of servers. The pool can live in the API server or a proxy.
- **Master failure:** leader election promotes a replica. On a managed service (AWS) the cloud does it. If you run it yourself, you must build it. Covered in weeks 3 and 5.
- **How many replicas?** Each replica reads from the master and costs master CPU, memory and network. About 5 is fine. For more, chain them: replicas of replicas. If the master still struggles, shard.
- **Multi-master** is possible but means conflict handling, which is use case specific. Order of preference: read replicas, then sharding, then multi-master.
- A "cluster" from a vendor is usually sharding under one endpoint, so you do not route yourself. Open source databases without it need you to implement sharding.
- If a read heavy API cannot cache everything, the only answer is more replicas plus more API servers.

**Interview line:** "Reads are the usual bottleneck, so I add replicas and route non-critical reads to them. I shard when the master's write load or data size is too much, and I always scale bottom up so the database is ready before the API tier."

---

## 3. Delegation (async work and Kafka)

**Principle (a streaming company's VP engineering):** anything that does not need to happen in the request should not happen in the request. Do the minimum before responding, push the rest to workers.

Example: a total blogs count on the user row. Instead of updating on publish, the API server puts an "on publish" message on a broker and replies. A worker reads it and does `count + 1`.

- Faster responses, fewer concurrent writes hitting the database, less load on the "iPhone" of your infrastructure.
- Cost: the count is slightly delayed.

```mermaid
flowchart LR
    C[Client] --> A[API server]
    A -->|response now| C
    A -->|task message| BR[Broker]
    BR --> W[Workers]
    W --> D[(Database)]
```

### Message queue vs message stream

| | Message queue (SQS, RabbitMQ) | Message stream (Kafka, Kinesis) |
| --- | --- | --- |
| Consumers | **Homogeneous**: all do the same job and share the work | **Heterogeneous**: different teams each read everything |
| Message after reading | Consumer deletes it | Stays until the retention period ends (30, 60, 100 days); consumers just move forward |
| Fits | One job per message (send email, update count) | Several independent jobs on the same event |
| Cost | Billed per message (cheap at small scale) | Billed for running time (wasteful for small workloads) |
| Consumer pulls | Yes | Yes |

**Why streams.** If one worker both updates the count and indexes the blog in Elasticsearch, a crash between the two leaves them inconsistent (count 75, index 74). A retry then double counts (76 vs 75). Two teams also now share one codebase. A stream lets a **search consumer** and an **analytics consumer** each read the same event at their own pace, in separate codebases. If Elasticsearch is down, analytics keeps going. Distributed transactions are the alternative for strong consistency across two stores, and they are costly.

### Kafka essentials

```mermaid
flowchart LR
    P[Producer] -->|message with key| T[Topic: on publish]
    T --> P1[Partition 1]
    T --> P2[Partition 2]
    T --> P3[Partition 3]
    P1 --> C1[Search consumer 1]
    P2 --> C2[Search consumer 2]
    P3 --> C3[Search consumer 3]
```

- **Topic:** a named stream (for example "on publish"). **Partitions:** sub-streams within a topic. A key (for example user id) is hashed so all messages with that key go to the same partition.
- **Ordering is guaranteed only within a partition**, not across the topic. There is no global ordering.
- **Consumer group:** consumers doing the same job together. Kafka assigns partitions to consumers for you. You never subscribe to a partition by hand.
- **Parallelism limit:** at most one consumer per partition in a group. Three partitions means at most three useful consumers. Extra ones sit idle. Fewer consumers than partitions is fine (a consumer reads several partitions). Kinesis shards work the same way.
- **Commit:** the consumer tells Kafka "I have read up to here". After a crash it restarts from the last commit. Delivery is **at least once**, so you may reprocess messages and must tolerate it. Commit in batches, not per message, to avoid network calls. Auto or periodic commit is common.
- **Queue equivalent:** SQS has a **visibility timeout**. If the consumer does not delete the message in time, it reappears. Delete after processing, not before, or you can lose it.
- **Raising throughput beyond partitions:** have the Kafka consumers push to SQS and run hundreds of workers there. This is how most notification systems fan out.
- **Ordering with SQS:** a learner found that without ordering and sharding, many consumers picked messages for the same object at once. Moving to Kinesis (shard by object id) sent one object's messages to one consumer, which also let them cache and batch writes.
- **SNS** is neither queue nor stream. It broadcasts with no persistence. SNS plus SQS can mimic a stream but loses history.
- Features keep converging (RabbitMQ has persistent queues, Kafka is adding broadcast, databases all support JSON). Avoid absolute rules; know the properties.
- Kafka is not magic. There is a case where it fails badly (week 7).

**Interview line:** "I move everything non-essential out of the request into a queue. One job per message uses a queue. Several independent jobs on the same event use a stream, partitioned by the key I need ordering on, and I make consumers idempotent because delivery is at least once."

---

## 4. Concurrency (taster)

Concurrency gets the most out of one machine: multiple threads or processes. The hard parts are **correctness** (data stays right) and **throughput** (not serialising everything).

- `count++` is not atomic. Two threads doing it 1000 times each can end at 1,997 instead of 2,000.
- **Locks** protect the critical section. Analogy: a traffic signal at a junction lets one road use the middle at a time. This is pessimistic locking (mutex, semaphore). Optimistic locking and lock-free structures (CRDTs) are covered later.
- In the app: two readers clapping the same article at once must take a count from 100 to 102, never 101. Use database **transactions** or atomic operations.
- Full coverage: next week (database concurrency) and weeks 3, 6 and 7.

---

## 5. Communication

"Rest" is a specification of how to design endpoints, not just HTTP endpoints. The generic name for calling a procedure on a server is RPC (not the same as gRPC). Beyond plain request and response there are other patterns.

```mermaid
flowchart TD
    Q[How should the client get updates?] --> A{Does the server need to push?}
    A -->|no, status check| B[Short polling]
    A -->|wait for next change| C[Long polling]
    A -->|server only pushes| D[Server sent events]
    A -->|both sides send| E[WebSocket]
```

| Pattern | How it works | Good for | Cost |
| --- | --- | --- | --- |
| Request and response | Client asks, server answers | Most APIs | |
| **Short polling** | Client repeats the request every N seconds | Job status (starting an EC2 instance), live score | Many redundant requests. 1M users at 10 s is 6M requests a minute for nothing |
| **Long polling** | Server holds the request until something changes, then replies | Next ball of a match, slow status changes | Fewer requests, but the server loops and holds connections. You write it yourself. Lost if the server dies, so the client retries |
| **WebSocket** | One persistent bi-directional TCP connection (its own protocol, `ws` and `wss`, not HTTP) | Chat, multiplayer games, live reactions | Persistent connections are expensive to hold and scale (week 2 session) |
| **Server sent events** | One persistent one-way connection, server pushes | Stock tickers, deployment log streaming, remote terminal output | Very light. Client cannot send, only connect. About 20 lines to build |

Other points:
- WebSocket and SSE are for browsers and devices, not server to server.
- Behind a load balancer, WebSocket needs a sticky connection. If the load balancer or server dies, the client reconnects to whatever is up. Reconnecting about 1000 clients at once is not a problem.
- The link between the app and the database is a persistent TCP connection too, but with the database's own wire protocol (MySQL, Postgres, Redis RESP). The drivers' "dialects" implement it.
- **Push notifications** (Google or Apple services) are different again, with different delivery guarantees. A calendar app "mimics" push by generating a local notification itself. Managed services such as OneSignal hide this.
- Stock ticker example: filtering server side is over-engineering. 10,000 prices at 4 bytes is about 40 KB a second. Send everything and filter on the client.
- HTTP, WebSocket, SSE and MQTT are message formats (specifications) on top of a transport. A persistent connection must be TCP. UDP is deferred to week 4.
- Actually write a hello world of each: short polling, long polling, WebSocket (Socket.IO) and SSE. The course says understanding comes from implementing, not drawing boxes.

**Interview line:** "I choose the lightest pattern that gives the experience needed. Status checks use polling, one way streams use server sent events, and only two way real time features justify the cost of WebSockets."

---

## 6. Quick Q&A

| Question | Answer |
| --- | --- |
| Can I cache on a load balancer? How to invalidate? | Yes, but only by time (no API), so be sure the TTL is acceptable |
| Does a CDN only cache images? | No. It caches any bytes, including API responses |
| Do CDNs use RAM? | Mostly disk. Data is big and SSD is fast enough |
| Does autoscaling count as horizontal scaling? | Yes. It adds machines behind the load balancer from rules you define |
| Does adding read replicas hurt the master? | A little. Keep to about 5, or chain replicas, or shard |
| Is replication push or pull? | Pull, replicas fetch from the master |
| What if more consumers than partitions? | The extras get nothing |
| Queue or stream? | One consumer group, one job per message: queue. Several independent jobs per event: stream |
| Does the queue have a retry? | Yes, via visibility timeout, if you delete only after finishing |
| Is a Kafka commit a database commit? | No. It goes to Kafka and records how far this consumer group has read |
| How do I test WebSocket or SSE? | The instructor tests the logic that handles each message type, not the connection itself |
| Max WebSocket connections? | A server TCP and port limit, no special rule |
| Is message queue partitioned inside? | Unknown from outside, not exposed |
| Formula to choose sharding or replicas? | No. Look at data, constraints and access pattern |

---

## Notes

- The transcript was machine generated, so some terms were garbled (for example "GAFKA" for Kafka, "pdender.io" for a CDN vendor, "Sima first" for semaphores). Corrected from context.
- The API server disk idea was credited to a learner at a bank, kept generic here.
- Left out: housekeeping at the start (feedback, introductions, why there are no transcripts or post lecture reading), break, email delivery for the cohort, next week's schedule and the compression, security and UDP questions deferred to later weeks.
- Reading list from the session: how MySQL stores date and time, materialized views, the course author's video on what REST really is, SQS visibility timeout, MDN server sent events example, Google Cloud Messaging docs, Cloudflare blog on working with ISPs.
- Added beyond the source: the Interview lines and the mermaid diagrams. The decision diagram for polling vs push is my arrangement of the trade-offs described.
