# Caching, communication and resilience

From Arpit Bhayani, System Design for Beginners.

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

---

[Previous](./02-databases.md) · [Index](./README.md) · [Next](./04-storage-and-data-structures.md)
