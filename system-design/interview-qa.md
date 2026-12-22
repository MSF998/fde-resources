# System design interview Q&A

A quick revision sheet. Each core page also ends with its own questions.

| Question | Short answer |
| --- | --- |
| What happens when you type facebook.com? | DNS maps the name to an IP (nearest edge if there is a CDN), the browser sends a request to the load balancer, a web server runs the logic against the database or cache, and returns HTML, CSS and JS or JSON. |
| Vertical vs horizontal scaling? | Vertical adds resources to one server (ceiling, single point of failure). Horizontal clones servers behind a load balancer and shares one database. |
| What does a load balancer do and which strategies exist? | Entry point that spreads requests and skips dead servers. Round robin, weighted round robin (unequal servers, A/B tests), least connections. |
| How do you handle sessions with multiple servers? | Sticky sessions at the load balancer, or keep session state on the client or in a shared store so any server can take over (with some catch up delay). |
| Why add a cache and what are the risks? | Avoids repeating slow database work for shared hot data. Needs a TTL because data can go stale, and it holds only a small subset. |
| Job server vs web server? | Web servers run user driven business logic. Job servers run background application logic, fed by a queue, so slow work does not block users. |
| Queue vs priority queue? | Queue is FIFO. Priority queue sorts by priority first, then FIFO within the same priority. |
| What is a service and why split by domain? | A self-contained system for one domain (auth, news feed). Teams and scaling are independent, and services reuse each other, for example auth verifying access tokens. |
| How does an access token flow work? | Login goes to the auth service, which returns a token. Each request carries it, the web server has auth verify it (with permissions) and then calls the target service. |
| What does a CDN do and when is it worth it? | Serves files from edge servers near users to cut latency. Costs money and needs cache updates, so use it for global traffic. |
| How do you calculate availability? | Uptime / (uptime + downtime). 300 up and 15 down gives 95.2%. Each extra nine costs more, most aim for 2 to 4. |
| What is MTBF? | Total time in service / number of failures. 300 hours and 5 failures is 60 hours. |
| TCP vs UDP? | TCP: handshake, ordered, guaranteed, retransmits (web, APIs). UDP: no connection, no guarantee, faster (live video, VoIP). |
| Explain the TCP handshake. | Client SYN with ISN x, server ACK x+1 and SYN with ISN y, client ACK y+1. Then data flows with those numbers. |
| Forward vs reverse proxy? | Forward sits in front of clients and hides them. Reverse sits in front of servers and hides them, caches and often acts as the load balancer (nginx). |
| Load balancing vs clustering? | Load balanced servers are unaware of each other. Cluster nodes act as one unit, know each other and sync state for fast failover. |
| What is a single point of failure and how do you fix it? | One component whose failure takes the system down (load balancer, database). Add redundant, passive backups. |
| Explain CAP. | Pick two of consistency, availability, partition tolerance. Partitions are unavoidable in distributed systems, so choose CP (error rather than stale) or AP (answer, maybe stale). |
| ACID vs BASE? | ACID (atomic, consistent, isolated, durable) for relational and money. BASE (basically available, soft state, eventually consistent) for NoSQL where availability matters more. |
| Authentication vs authorisation? | Authentication: who are you (401 when missing). Authorisation: what may you do (403 when not allowed). See [auth](./auth/). |
| What is OAuth, and is it login? | Delegated authorisation: a client gets a limited, expiring token instead of the user's password. Login on top is OpenID Connect's ID token. |
| Which OAuth grant when? | User with a browser: authorisation code + PKCE. No user: client credentials. No browser: device grant. Expired token: refresh token. Never implicit or password. |
| What does PKCE protect? | A stolen or injected authorisation code: redeeming it needs the verifier, whose hash was sent at the start. |
| How does an API validate a JWT? | Allow-listed `alg`, signature against the issuer's JWKS by `kid`, then `iss`, `aud`, `exp`, and the scope for this operation. |
| Where should a SPA keep its tokens? | In a backend-for-frontend; the browser holds only an HttpOnly, SameSite, `__Host-` session cookie. |
| How does user identity reach a downstream service? | Token exchange (RFC 8693) for a token with that service's audience, not forwarding the user's token. |
| How do you revoke JWT access? | Short access tokens, revoke the refresh token; for emergencies a `jti` deny list or key rotation. |
| How would you choose SQL or NoSQL? | Financial or transactional data: SQL and ACID. Messaging, feeds, fast horizontal scale: NoSQL and eventual consistency. |

## Check yourself

Answer from memory.

1. How do you approach a design question?
2. What does a circuit breaker do?
3. What problem does consistent hashing solve?
4. Why can a Kafka consumer group use only as many consumers as there are partitions, and what changes with share groups?
5. Short polling, long polling, WebSocket or server sent events for a live ticker?

## Notes

- **Source:** Zero To Mastery, System Design + Architecture, part 1.

---

[Up one level](./README.md) · [Home](../README.md)
