# Arpit Bhayani: System Design Masterclass

Notes from the cohort course, added one session at a time. The course builds intuition by working from first principles and trade-offs, not by memorising answers. See also [System Design for Beginners](../arpit-bhayani-for-beginners/), the shorter course.

## Index

| Session | Covers |
| --- | --- |
| [1. Foundational topics, part 1](./01-foundational-topics-1.md) | Spiral and incremental building, online/offline indicator, connection pooling, soft deletes, data types, caching |
| [2. Foundational topics, part 2](./02-foundational-topics-2.md) | Caching at every level, scaling (replicas, sharding), delegation with queues and Kafka, concurrency taster, polling, WebSockets and server sent events |

## Check yourself

Answer from memory, then open the session.

1. Why must clients send heartbeats rather than a logout call?
2. How do you pick between Redis and DynamoDB for expiring keys?
3. What does a connection pool save, and how do you size its maximum?
4. Why soft delete, and when must you hard delete?
5. What counts as a cache?
6. Name five places on a request path where you can cache, and the catch of each.
7. Why scale bottom up?
8. Queue or stream: when each?
9. Why can a Kafka topic with 3 partitions use only 3 consumers per group?
10. Short polling, long polling, WebSocket or server sent events for a live stock ticker?

---

[Up one level](../README.md) · [Home](../../README.md)
