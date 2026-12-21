# Case study: Online/offline indicator

**You are here:** case study 1 of 12 in the [system design path](../README.md#the-path). Before: [Blob storage, Bloom filters and big data](../10-storage-and-data-structures.md). Next: [E-commerce product listing](./02-product-listing.md).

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
- Connection pooling (stage 4) is one fix, and sharding (stage 5) is another.

### Reuse the pattern

- The same design gives **failure detection in a distributed system**: every node sends a heartbeat to a central tracker, and silence means the node is down. A load balancer can use it to stop sending traffic to a dead backend.
- Real online indicators use WebSockets (stage 8). This design is for learning how to reason.

**Interview line:** "Clients push heartbeats because a crashed device cannot announce it is offline. I store a key per online user with a TTL, so expiry is the database's job and I run no cleanup service. The load is write volume, not storage."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| Why can't the server pull status from clients? | HTTP is stateless with no persistent connection, so the server cannot call the client |
| Why heartbeats instead of login and logout calls? | A crashed or unplugged device cannot say it is offline |
| Why a batch status endpoint? | One call for many users, not one call per dot |
| How do you size the online/offline store? | 8 bytes per user, so 1 billion users is about 8 GB. Writes are the real load |
| Why avoid a cron job for expiry? | One more process to run and monitor. Use database TTL |

## Notes

- **Source:** Arpit Bhayani, System Design Masterclass (session 1). The conversion to about 100,000 requests per second is mine.
- **Updated:** 2026-12-21.

**Next: [E-commerce product listing](./02-product-listing.md)**, replicas against caching.

---

[Up one level](./README.md) · [Home](../../README.md)
