# Foundational topics in system design, part 1

**Source:** Arpit Bhayani, System Design Masterclass, session 1 (Foundational Topics in System Design - I)

Main points from the session, for building and interviews. The session designs an online/offline indicator, then covers database design and caching using a blogging app. Scale is kept simple on day one.

## 1. How to approach a system

**Two ways to build any system.** Neither is a hard rule.

| Approach | How it works | Use when |
| --- | --- | --- |
| Spiral | Pick the core of the system (often the database schema, or the communication layer such as WebSockets for a messaging app) and build components around it as needed | The system is familiar and you know what it needs |
| Incremental | Start with the simplest architecture (user, load balancer, API server, database), see how each part behaves under load, find the bottleneck, re-architect, repeat | The situation is ambiguous; typical for startups |

**Choose technology from the core property and access pattern, not from habit.**

- Ask what the component needs (key-value access, expiry, ordering, strong consistency), then pick any tool that provides it.
- "I only use Redis" or "I only use DynamoDB" is rigidity. If your company is not on AWS you cannot use DynamoDB, and you still have to build the system.
- Sometimes a relational database is enough where people reach for Cassandra. Know the properties first.

**Document every option you considered and why you chose one.** If someone asks "did you think of this?", you should already have an answer. Every decision is a trade-off, so ask "can I do better here?" at every step.

**Interview line:** "I start from the access pattern and the properties I need, pick the simplest design that gives them, and note the alternatives and the trade-off I took."

## 2. Case study: online/offline indicator

Show a green dot when a user is online and grey when offline (as in Facebook or Twitter). Scale is ignored at first.

### Version 1: store a boolean

- Store `user id` (integer) and `online` (boolean). The access pattern is key-value: read one user, read many users, update one user.
- **Batch read endpoint:** expose `/status/users` that takes many user ids and returns all their statuses. One endpoint per user would force the front end to make one call per dot, which is a poor experience and overloads the server.

### Pull or push?

- Pull (server asks the client "are you alive?") does not work, because HTTP has no persistent connection and the server cannot call the client.
- So the client **pushes a heartbeat** by calling a `/heartbeat` endpoint periodically (a POST for the authenticated user).

### Why periodic, not just login and logout?

- A device can die (battery, unplugged) without sending "I am offline". You can announce being online but you cannot announce your own crash.
- So the backend decides: if no heartbeat arrives for long enough, the user is offline. "Long enough" is a business choice (10 seconds, 30 seconds, 10 minutes).

### Version 2: store the last heartbeat time

```mermaid
sequenceDiagram
    participant C as Client
    participant A as API server
    participant D as Database
    loop every few seconds
        C->>A: POST /heartbeat
        A->>D: set last_heartbeat = now for this user
    end
    C->>A: GET /status/users (many ids)
    A->>D: read rows
    D-->>A: rows
    A-->>C: online or offline per user
```

```mermaid
flowchart TD
    A[For each requested user] --> B{"Entry exists?"}
    B -- no --> OFF[Offline]
    B -- yes --> C{"last heartbeat older<br/>than now minus 30 s?"}
    C -- yes --> OFF
    C -- no --> ON[Online]
```

Whenever a table is drawn like this it does not mean the database is relational. It is only a way to show the schema.

### Size it

- A row is user id (4 bytes) plus epoch seconds (4 bytes), so 8 bytes.
- 1 billion users is 1 billion rows, so about 8 GB. That fits in the RAM of a cheap machine.
- **Storage is not the problem.** Computation is (see the load below).

### Optimisation: absence means offline

- Keep entries only for users who are online. If there is no entry the user is offline, and entries expire 30 seconds after the last heartbeat.
- A **cron job** that deletes expired rows works, but it is another moving part: you must host it, keep it running and monitor it. Do not add boxes just to draw them.
- **Better: let the database do it.** Redis and DynamoDB both give key-value access with a TTL (time to live). Each heartbeat resets the TTL to 30 seconds and the database deletes the key by itself.
- If the product wants a "last seen" time, you cannot delete the rows, so you keep them. Storage was never the constraint anyway.

### Redis or DynamoDB?

Both give key-value and expiry. The discussion is the point, so the factors are worth knowing.

| Factor | Leans towards |
| --- | --- |
| Small team, no time to run infrastructure | Managed service such as DynamoDB (you pay and it becomes your extended team) |
| Team has Redis experience or a managed Redis is available | Redis |
| Vendor lock-in concern (cost, security incidents, discontinued services, a cloud provider entering your business) | Open source such as Redis |
| Already tied to one cloud, or you are the vendor | Lock-in matters little |
| Future needs such as Bloom filters, HyperLogLog, geospatial queries | Redis |
| Reacting instantly when a key expires (tell the front end a user went offline) | Redis, which can notify on expiry over a persistent connection; DynamoDB streams are slower |
| Hiring | An open source tool many people know is easier to staff than a proprietary one |
| Persistence | Redis can persist too (AOF and RDB files, flush frequency), so it can be the primary database |
| Availability | A property of the team, not the tool. A managed service gives it to you, otherwise your engineers must |

- Lock-in means that if you want to move cloud, you rewrite the code that uses the provider's tool.
- Redis as the primary database is fine here: the data is only 8 GB and fits in RAM. "Redis is only a cache" is a stereotype.
- Features that only some databases have are fine if you need them. Draw a line between realistic and unrealistic worries. If you must move later you can reimplement the feature (a cron job, or change data capture with Debezium for MySQL).

### The load: connections, not storage

- Clients send a heartbeat every 10 seconds, so 6 per minute each. With 1 million active users that is 6 million requests per minute (about 100,000 per second, my conversion), and each one is a database write.
- The next section covers one fix. Sharding and vertical scaling come in later weeks.

### Reuse the pattern

- The same design gives **failure detection in a distributed system**: every node sends a heartbeat to a central tracker, and silence means the node is down. A load balancer can use it to stop sending traffic to a dead backend.
- Real online indicators use WebSockets (covered later). This design is for learning how to reason.

**Interview line:** "Clients push heartbeats because a crashed device cannot announce it is offline. I store a key per online user with a TTL, so expiry is the database's job and I run no cleanup service. The load is write volume, not storage."

## 3. Connection pooling

**The problem.** Each heartbeat is a tiny write: one row, by primary key. Most of the time goes into opening and closing the TCP connection between the API server and the database.

- Opening takes a three-way handshake and closing a two-way teardown, so about 5 network trips for one micro update.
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
| Maximum | Cap per server. Set it to the database's connection limit divided by the maximum number of servers, then add headroom (the lesson uses about 1.2 times) |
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

## 4. Foundational components

Every system has six decisions to make. Today covers the first two.

1. Database
2. Caching
3. Scaling
4. Delegation (async work)
5. Concurrency
6. Communication

## 5. Database design for a blogging app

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

## 6. Caching

**What a cache is.** Anything that saves you an expensive disk read, network call or computation. It is not only RAM. Memoisation in dynamic programming is a cache. A local disk copy can save a network call.

- Caches are glorified hash tables: key and value. Redis adds structures such as HyperLogLog, Bloom filters and geospatial indexes.

**The common setup (cache-aside).** A remote cache that every API server can reach sits logically between the API servers and the database.

```mermaid
sequenceDiagram
    participant A as API server
    participant C as Remote cache
    participant D as Database
    A->>C: get blog
    alt cached
        C-->>A: value
    else not cached
        C-->>A: nothing
        A->>D: query (joins across tables)
        D-->>A: data
        A->>C: store it
    end
```

- A popular blog no longer triggers a multi-table join each time, so the database load drops.

**Why not just use another table in the database?** It is possible. The difference:

- Memory is faster than disk, especially for small reads. The gap is small for a 1 KB read.
- A B+ tree lookup needs several disk reads, but an in-memory hash gets the value in one step.
- A cache is limited by RAM, which is dearer, and a database by disk, which is cheaper.
- A cache can be a managed service with its own bill, and using the same database adds load to existing requests.
- So: how much you read, how it is stored, how many IOs it takes and what it costs decide it. The difference is often small. The computation you save is the big win.

**Compression:** a cache should not compress for you. Compress in the application before sending: you save both memory and network bandwidth. It helps for big values (say 10 KB text to 1 KB) and hurts for tiny ones such as an email address.

**Exercise from the session:** list every place you could cache in a typical architecture (client, CDN, load balancer, application memory, remote cache, database), what each saves and what you lose. A Goldman Sachs engineer found a new caching place this way and got a large speed-up.

**Interview line:** "A cache is anything that saves disk IO, network IO or computation. I use a remote key-value cache next to the API servers, fill it on a miss, and compress large values in the application."

## 7. Quick Q&A

| Question | Answer |
| --- | --- |
| Why can't the server pull status from clients? | HTTP is stateless with no persistent connection, so the server cannot call the client |
| Why heartbeats instead of login and logout calls? | A crashed or unplugged device cannot say it is offline |
| Why a batch status endpoint? | One call for many users, not one call per dot |
| How do you size the online/offline store? | 8 bytes per user, so 1 billion users is about 8 GB. Writes are the real load |
| Why avoid a cron job for expiry? | One more process to run and monitor. Use database TTL |
| What does connection pooling save? | The TCP handshake and teardown (about 5 trips) for each query |
| Is a connection pool a service? | No, a library in the API server |
| How do you set the pool maximum? | Database connection limit divided by the maximum number of servers, plus a little headroom |
| When is pooling least useful? | When queries are heavy, so connection time is small against query time |
| Why soft delete? | Recovery, archival, audit and fewer B+ tree rebalances |
| When must you hard delete? | Right to be forgotten, and re-use of a unique value such as email |
| Why long text is stored apart? | To keep rows small and fast to scan |
| Why store dates as integers? | Smaller and faster to compare, at the cost of readability |
| What counts as a cache? | Anything that saves disk IO, network IO or computation |
| Should a cache compress data? | No, compress in the app so less data also crosses the network |
| What are the four resources a system is limited by? | Memory, CPU, disk and network |
| Is HTTP always short-lived? | HTTP is stateless by design, but `keep-alive` keeps the connection open. WebSockets are a separate protocol |
| Is HTTP tied to TCP? | It is a specification and can run over other transports (UDP), though almost no one does |

## Notes

- Added beyond the session: the conversion of 6 million requests per minute to about 100,000 per second.
- The speaker says a 4-byte epoch runs out around 2032. A signed 32-bit epoch overflows in January 2038, so I used 2038.
- The captions garble some words. I read "dynamo to be, ready" as DynamoDB and Redis, "radius" as Redis, "hard beat" as heartbeat, "crown job" as cron job and "sttp" as HTTP.
- "Atlas" in the right-to-be-forgotten discussion is, I believe, Atlassian's multi-day outage, where data was recovered from backups. The transcript does not say.
- The speaker says to read about three things later: how Redis persistence works (AOF and RDB), how MySQL stores DATETIME, and how a database holds many TCP connections on a limited set of ports.
- Left out: the course logistics (schedule, recordings, feedback forms, one-on-ones) and promotion of other courses.
- Topics promised for later sessions: sharding, vertical scaling, strong consistency, how cache TTL works, WebSockets and the remaining four foundational components.

---

[Index](./README.md)
