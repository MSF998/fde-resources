# Case study: Notification service

**You are here:** case study 4 of 12 in the [system design path](../README.md#the-path). Before: [API rate limiter](./03-rate-limiter.md). Next: [Real-time abuse masker](./05-abuse-masker.md).

**Diagram: Notification service**

```mermaid
flowchart LR
    T[Teams] --> CS[Control service]
    CS --> Meta[(Templates)]
    CS -->|single| PQ[[Priority queues P1 P2 P3]]
    CS -->|bulk| BQ[[Bulk queue]]
    BQ --> It[Iterator servers]
    It --> UR[(Users replica)]
    It -->|already sent?| BF[(Bloom filter)]
    It --> PQ
    PQ --> W[Workers]
    W --> Pr[Email, push and SMS providers]
    W --> BF
```

**Reuse:** separate priorities so bulk work cannot starve urgent work.

**Requirements:** send notifications to users over several channels (email, Android push, iOS push, SMS), horizontally scalable, with high fan-out. Design for extensibility, and anticipate unstated needs.

**Build-up**

1. Templates: a notification control service where teams define templates with variables (e.g. `Hi {{user.name}}, ...`, in Jinja or the language's template engine), stored in a small relational notification meta database. About 10,000 templates at 500 bytes is about 5 MB, so one database is plenty.
2. Channels via providers with SDKs (Mailgun or SES for email, OneSignal for push, Twilio for SMS). These calls are network heavy, so the sending servers need good network bandwidth.
3. Make sending asynchronous: the control service looks up the template, fills in the variables and puts a complete message (user, channel, final body) on a queue (SQS or RabbitMQ). Workers hold the provider SDKs, are stateless, need no database, and just emit. If a provider is down, the worker retries, and an unacknowledged message reappears after the visibility timeout, so delivery happens late rather than never. The control service stays free for other requests.
4. Bulk notifications ('everyone', or a segment such as inactive 7 days, Android, Bangalore): iterating over millions of users doesn't belong in the control service. It puts bulk requests (with the filter or cohort) on a second queue. Iterator servers read the users table (use a replica of the users database to protect production), apply the filter, build each final message from the template and push it to the sender queue.
5. Priorities: a marketing blast to 100 million users would delay an appointment reminder in a single queue (starvation). Use several queues with workers per priority: P1 for transactional (payments, appointment reminders), P2 default, P3 for marketing. More priority levels can be added.
6. Deduplication: if the iterator crashes after 500,000 messages and restarts, users get the same marketing message twice. This matters for marketing, not for transactional messages (two order-placed notices are tolerable). Keep a notification tracker recording that a user got a given campaign:
   - Key-value entries of user id plus campaign id: 8 bytes each. For 100 million users and 5 campaigns that is about 4 GB.
   - Better: a Bloom filter per campaign in Redis. Workers add the user id after sending; the iterator checks before enqueuing and skips when the filter says yes. A false positive means a user might miss a marketing push (the source says dropping around 5 percent of a campaign is acceptable), which trades a little correctness for much less memory (megabytes instead of gigabytes).
   - Check at the iterator, before enqueuing, so duplicates are never queued.

**Scalability recap:** stateless API servers; managed queues; small meta database; iterators reading from replicas; sharded Redis for Bloom filters; workers added per queue as needed.

**Interview line:** "The control service renders a complete message and drops it on a priority queue; stateless workers send it and retry; a separate iterator service handles bulk fan-out from a user replica; priority queues stop marketing from starving transactional messages; and Redis Bloom filters stop duplicate campaign sends cheaply."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| Why make sending asynchronous? | Provider outages and retries would otherwise hog the control service |
| Why do messages carry the full final body? | Workers stay stateless, with no database dependency |
| Who handles bulk fan-out? | Separate iterator servers, not the control service |
| Why priority queues? | To stop marketing blasts from delaying transactional notifications |
| How to avoid duplicate marketing sends? | A tracker of sent campaign and user pairs, checked by the iterator |
| Why a Bloom filter for the tracker? | Megabytes instead of gigabytes; false positives are acceptable for marketing |
| Why read users from a replica? | Not to load the production users database |

## Notes

- **Source:** Arpit Bhayani, System Design for Beginners (lesson 28).
- **Updated:** 2026-12-21.

**Next: [Real-time abuse masker](./05-abuse-masker.md)**, keeping work in memory.

---

[Up one level](./README.md) · [Home](../../README.md)
