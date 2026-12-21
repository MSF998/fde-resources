# Case study: E-commerce product listing

**You are here:** case study 2 of 12 in the [system design path](../README.md#the-path). Before: [Online/offline indicator](./01-online-indicator.md). Next: [API rate limiter](./03-rate-limiter.md).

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

**Exercise from the source:** design the schema, load 100 random rows, write the backend API, set up replication with two database connections (primary and replica), alternate reads between them, change data on the primary and see it appear on the replica; as a stretch add a cache and notice the invalidation problem.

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

## Notes

- **Source:** Arpit Bhayani, System Design for Beginners (lesson 26).
- **Updated:** 2026-12-21.

**Next: [API rate limiter](./03-rate-limiter.md)**, a library instead of a service.

---

[Up one level](./README.md) · [Home](../../README.md)
