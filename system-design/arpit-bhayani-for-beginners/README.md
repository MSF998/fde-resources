# Arpit Bhayani: System Design for Beginners

Building blocks first (sections 1 to 17), then case studies (18 to 28).

Main points from the course, for building and interviews. Each new transcript batch becomes a new section.

## Index

| Open | Sections |
| --- | --- |
| [How to approach system design](./01-approach.md) | 1 to 2 |
| [Databases](./02-databases.md) | 3 to 8 |
| [Caching, communication and resilience](./03-caching-and-communication.md) | 9 to 13 |
| [Storage, data structures and big data](./04-storage-and-data-structures.md) | 14 to 17 |
| [Case studies](./case-studies/) | 18 to 28, one file each |

## Jump to: section

- [1. What system design is and how to approach it](./01-approach.md#1-what-system-design-is-and-how-to-approach-it)
- [2. How to tell you have built a good system](./01-approach.md#2-how-to-tell-you-have-built-a-good-system)
- [3. Relational databases and ACID](./02-databases.md#3-relational-databases-and-acid)
- [4. Database isolation levels](./02-databases.md#4-database-isolation-levels)
- [5. Scaling databases: vertical, read replicas and sharding](./02-databases.md#5-scaling-databases-vertical-read-replicas-and-sharding)
- [6. Sharding and partitioning](./02-databases.md#6-sharding-and-partitioning)
- [7. Non-relational databases](./02-databases.md#7-non-relational-databases)
- [8. Picking the right database, and what caching is](./02-databases.md#8-picking-the-right-database-and-what-caching-is)
- [9. Populating and scaling a cache, and caching at different levels](./03-caching-and-communication.md#9-populating-and-scaling-a-cache-and-caching-at-different-levels)
- [10. Asynchronous processing, message queues and Kafka](./03-caching-and-communication.md#10-asynchronous-processing-message-queues-and-kafka)
- [11. Real-time pub/sub and load balancers](./03-caching-and-communication.md#11-real-time-pubsub-and-load-balancers)
- [12. Circuit breakers and data redundancy](./03-caching-and-communication.md#12-circuit-breakers-and-data-redundancy)
- [13. Leader election, client-server model, HTTP and WebSockets](./03-caching-and-communication.md#13-leader-election-client-server-model-http-and-websockets)
- [14. Blob storage and S3](./04-storage-and-data-structures.md#14-blob-storage-and-s3)
- [15. Bloom filters](./04-storage-and-data-structures.md#15-bloom-filters)
- [16. Consistent hashing](./04-storage-and-data-structures.md#16-consistent-hashing)
- [17. Introduction to big data tools](./04-storage-and-data-structures.md#17-introduction-to-big-data-tools)
- [18. Case study: e-commerce product listing page](./case-studies/18-product-listing.md#18-case-study-e-commerce-product-listing-page)
- [19. Case study: API rate limiter](./case-studies/19-rate-limiter.md#19-case-study-api-rate-limiter)
- [20. Case study: notification service](./case-studies/20-notification-service.md#20-case-study-notification-service)
- [21. Case study: real-time abuse masker](./case-studies/21-abuse-masker.md#21-case-study-real-time-abuse-masker)
- [22. Case study: Tinder-style feed](./case-studies/22-tinder-feed.md#22-case-study-tinder-style-feed)
- [23. Case study: Twitter trends page](./case-studies/23-twitter-trends.md#23-case-study-twitter-trends-page)
- [24. Case study: URL shortener](./case-studies/24-url-shortener.md#24-case-study-url-shortener)
- [25. Case study: Pastebin / GitHub Gists](./case-studies/25-pastebin.md#25-case-study-pastebin--github-gists)
- [26. Case study: fraud detection system](./case-studies/26-fraud-detection.md#26-case-study-fraud-detection-system)
- [27. Case study: recommendation engine](./case-studies/27-recommendation-engine.md#27-case-study-recommendation-engine)
- [28. Case study: web crawler](./case-studies/28-web-crawler.md#28-case-study-web-crawler)

## Check yourself

Answer from memory, then open the section.

1. How do you approach a system design question?
2. Why use a message queue?
3. What does a circuit breaker do?
4. What problem does consistent hashing solve?
5. What can a Bloom filter tell you, and what can it not?

## Notes

- Corrected from the captions: the third shard range in lesson 7 is U to Z, and speech recognition slips such as "caskets" (cascades).
- Lesson 8 calls read replicas sharding without partitioning. Many sources call this replication and keep "sharding" for split data.
- Added beyond the lessons: PostgreSQL defaults to read committed, not repeatable read, and treats read uncommitted as read committed.

---

[Up one level](../README.md) · [Home](../../README.md)
