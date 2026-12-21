# Caching

What a cache is, how to fill it, where to put it and what it costs you.

**You are here:** stage 6 of 10 in the [system design path](./README.md#the-path). Before: [Scaling databases](./05-scaling-databases.md). Next: [Queues, streams and background work](./07-queues-and-streams.md).

```mermaid
flowchart LR
    U[User] --> B[Browser] --> C[CDN] --> L[Load balancer] --> A[API server] --> R[Shared cache] --> D[(Database)]
```

## 1. What caching is

**What caching is**

- Caching is the technique; a cache is the place. A cache is anything that saves you an expensive network I/O, disk I/O or CPU computation by keeping frequently accessed data somewhere faster and nearer. It is usually RAM, but not always: even an API server's memory or disk can act as a cache.
- Example: building a profile joins five or six tables. Cache the result in Redis (or Memcached) under a key such as `profile:<id>`; the next request skips the database entirely.
- Read flow (cache-aside): the API server checks the cache; on a hit it returns the value; on a miss it queries the database, stores the result in the cache with the same key, and returns it. If the cache is down, requests just go to the database more slowly, so a cache supplements the database rather than replacing it.
- Cache only data likely to be needed soon (RAM is costly): recently published tweets, recent news, authentication tokens checked on every request, the last \~10 minutes of a live stream (on a CDN).
- Caches are essentially glorified hash tables with key-value access. Add one where you see an item being accessed frequently, not for its own sake.

## 2. Filling, expiring and scaling a cache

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

**Interview line:** "I fill a cache on a miss with an expiry, and push to it ahead of reads when freshness matters or I know a key will be hot. It scales like a database, with replicas and shards."

## 3. Is a cache better than another table?

**Why not just use another table in the database?** It is possible. The difference:

- Memory is faster than disk, especially for small reads. The gap is small for a 1 KB read.
- A B+ tree lookup needs several disk reads, but an in-memory hash gets the value in one step.
- A cache is limited by RAM, which is dearer, and a database by disk, which is cheaper.
- A cache can be a managed service with its own bill, and using the same database adds load to existing requests.
- So: how much you read, how it is stored, how many IOs it takes and what it costs decide it. The difference is often small. The computation you save is the big win.

**Compression:** a cache should not compress for you. Compress in the application before sending: you save both memory and network bandwidth. It helps for big values (say 10 KB text to 1 KB) and hurts for tiny ones such as an email address.

## 4. Caching at every level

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
| CDN | Not just images and video. Any bytes from the backend, including near-static API responses (for example a popular-searches endpoint cached for one hour) | The request never reaches your infrastructure | Inconsistent until TTL;  |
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
- **Disk is under used.** A 20 GB disk typically holds 2 to 3 GB of OS and packages. Local disk is still much faster than a network call, so use it as a cache when slight inconsistency is fine. Teams do use this to speed up read heavy services.
- Trade-off: you lose a single central view. Good only if different servers returning different answers for a while is acceptable.

### Materialized views

- If 80% of the load is the same six-table join and the data changes rarely, pre-join and store the result as its own table.
- Can include derived columns (for example total marks from per-subject marks).
- You must refresh it, usually with database triggers. Frequent updates mean frequent refresh, which slows things. Best for slow-changing data. Data engineers use these all the time for analytics.

### Real examples

| Example | What it shows |
| --- | --- |
| Personalised recommendations stored in the browser | Store about 50, show 10 chosen at random each time, refresh once a day. Fast, and users think it is fresh. Tune the refresh time so users are not confused by constant reshuffling |
| Config platform with 3 ms latency budget | Layers: in memory, then disk, then CDN or S3. Snapshot pushed on every change. Works because invalidation is rare and inconsistency is tolerable. They avoid a "fallback" that is never exercised, instead making every layer part of the normal path |
| Netflix and Cloudflare | Popular shows cached inside ISP data centres, closer than the CDN. Possible because the data does not change |
| A front end service that fans out to many APIs and caches | Also a cache, and effectively an API gateway |
| React Query and similar libraries | Client side response caching. Everywhere, "no one wants to repeat computation" (memoization) |

**Interview line:** "For each hop on the request path I ask what a cache there would save and what consistency I would give up. If the data is near static I cache close to the user, and I always set a TTL."

**Don't cache everywhere:** each extra layer adds staleness and one more thing to invalidate (database, remote cache, load balancer, API server, CDN, client). Pick the best place and cache there.

## 5. CDN

**CDN in detail**

- A CDN is a set of servers spread across the world. A request goes to the nearest one; if it has the file it serves it, otherwise it calls the configured origin server, caches the response and returns it. This is lazy population, and entries expire automatically.
- Example: origin in Sydney, a user in India is served from the Mumbai CDN node after the first request. Cloudflare and Akamai are common CDNs.

- Problem: the origin server (say in the UK) is far from a user (say in Canada), so every request pays long travel latency.
- A CDN keeps copies of the files on edge servers around the world. DNS works with the CDN to hand the user the nearest edge server's IP, so the request never reaches the origin.
- Tradeoffs: you pay for it, and edge servers must be updated whenever the origin's files change. Worth it for large, global usage. Most companies launch regionally first and add a CDN later.

**Interview line:** "I split features by domain into services, keep authentication separate and pass an access token with permissions between them, send analytics through a hose into a warehouse, back everything up to cloud storage, and put static files on a CDN when users are global."

## 6. Quick Q&A

| Question | Answer |
| --- | --- |
| What is a cache? | Anything nearer or faster that avoids expensive network, disk or CPU work |
| Do caches have to be RAM? | No, any nearer storage that saves an expensive call can be a cache |
| What happens if the cache goes down? | Reads fall back to the database; slower but still correct |
| What should you cache? | Frequently or recently accessed data, such as recent tweets or auth tokens |
| What is lazy population? | Fill the cache only on a miss, after reading the database |
| What is eager population? | Write to the cache ahead of reads, by dual write or proactive push |
| Why always set a TTL? | Without expiry data stays forever, which leaks memory |
| How do you scale a cache? | Vertical scaling, read replicas, sharding |
| What is invalidation? | Deleting or updating a cached key when the source data changes |
| What can't you cache? | Data that must always be exactly current, such as account balances |
| What is a CDN? | A geographically distributed cache, lazily populated from an origin server |
| Why not cache at every layer? | More staleness and many places to invalidate |
| What counts as a cache? | Anything that saves disk IO, network IO or computation |
| Should a cache compress data? | No, compress in the app so less data also crosses the network |
| Can I cache on a load balancer? How to invalidate? | Yes, but only by time (no API), so be sure the TTL is acceptable |
| Does a CDN only cache images? | No. It caches any bytes, including API responses |
| Do CDNs use RAM? | Mostly disk. Data is big and SSD is fast enough |

## 7. Practice

- Run Redis locally, set and get keys, and time a Redis read against the same read from a relational database with a small Python script.
- List every place you could cache in a typical architecture (client, CDN, load balancer, application memory, remote cache, database), what each saves and what you lose. A Goldman Sachs engineer found a new caching place this way and got a large speed-up.
- Create a free account on Cloudflare or Akamai and configure a CDN in front of an origin.

## Notes

- **Source:** Arpit Bhayani, System Design for Beginners (lessons 11 to 13), Arpit Bhayani, System Design Masterclass (sessions 1 and 2) and Zero To Mastery, System Design + Architecture, part 1.
- **Updated:** 2026-12-21.
- **Added by me:** what the sources call "Redis as a cache" also applies to Valkey, the BSD-licensed fork of Redis. Redis 8 offers an AGPLv3 licence option.
- **Not verified:** managed load balancers differ: some caching layers do offer purge. Check the product before relying on "expiry only".
- **Docs:** [Valkey](https://valkey.io/), [Redis 8 release](https://redis.io/blog/redis-8-ga/)

**Next: [Queues, streams and background work](./07-queues-and-streams.md)**, what need not happen inside the request?

---

[Up one level](./README.md) · [Home](../README.md)
