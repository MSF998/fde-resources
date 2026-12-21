# Case study: API rate limiter

**You are here:** case study 3 of 12 in the [system design path](../README.md#the-path). Before: [E-commerce product listing](./02-product-listing.md). Next: [Notification service](./04-notification-service.md).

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
- This needs a fast key-value store with expiry, so Redis: `count++` on each request with an expiry equal to the window. (Atomic increment plus expiry is my addition; the source doesn't detail it.)

**Other algorithms worth knowing**

| Algorithm | Idea | Trade-off |
| --- | --- | --- |
| Fixed window | Count per window | Simple, but allows a double burst at the window edge |
| Sliding window | Count over the last N seconds | Smoother, more memory or math |
| Token bucket | Tokens refill at a steady rate, each request takes one | Allows controlled bursts. The most common choice in API gateways |
| Leaky bucket | Requests drain at a fixed rate | Very even output, bursts wait or drop |

**Architecture decisions**

- First idea: a rate limiter API service with a load balancer in front of Redis. Problem: every request now pays several extra network hops, which breaks the "no overhead" requirement.
- Better: make the rate limiter a library, not a service. The proxy or payment service imports it and talks to Redis directly, saving the hops. The rate limiter then boils down to Redis plus library code (a pip or npm package, a Java library).
- Scaling the Redis store:
  - Vertical scaling: fine up to a point. It is the source of truth here, not a cache.
  - Read replicas: not useful, because every request writes (`count++`), so traffic isn't read heavy.
  - Sharding: yes. Keys are per user, IP or token, so there are no cross-shard queries. The library hashes the user id modulo the number of shards to choose a Redis node.
  - The library finds the Redis nodes from a small central configuration (a database row or a file in S3) read at startup and refreshed periodically, and opens a connection to each node.
- Storage math: per entry about 8 bytes (4-byte user id plus 4-byte count) or 20 bytes (16-byte IP or token plus count). For 100 million users at 20 bytes, that is 2 GB (the source wrote "200 MB, equal to 2 GB"; 100 million times 20 bytes is 2,000 MB = 2 GB). So storage isn't the problem; compute is, since each request increments a counter. That's why you shard.
- Admin console: a small Django-style server talking directly to Redis, so internal developers or product managers can see metrics (unique users, number rate limited) and change or exempt limits. Very low traffic (10 to 15 requests per day), so one server is enough.

**Lesson to take:** more boxes don't make a better system. Remove services that only add hops.

**Exercise from the source:** read about leaky bucket, fixed window and sliding window, and implement each on Redis as a library.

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

## Notes

- **Source:** Arpit Bhayani, System Design for Beginners (lesson 27).
- **Updated:** 2026-12-21.
- **Added by me:** the atomic increment with expiry, and the algorithm table.

**Next: [Notification service](./04-notification-service.md)**, priority queues and fan-out.

---

[Up one level](./README.md) · [Home](../../README.md)
