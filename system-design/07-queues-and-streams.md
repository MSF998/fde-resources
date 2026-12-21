# Queues, streams and background work

Move slow work out of the request, and choose between a queue, a stream and pub/sub.

**You are here:** stage 7 of 10 in the [system design path](./README.md#the-path). Before: [Caching](./06-caching.md). Next: [Live updates: polling, SSE and WebSockets](./08-live-updates.md).

```mermaid
flowchart TD
    A{Who should get the message?} -->|one of many identical workers| Q[Queue]
    A -->|every interested service, replayable| S[Stream]
    A -->|whoever is listening now| P[Pub/sub]
```

## 1. Do it later

**Principle (a streaming company's VP engineering):** anything that does not need to happen in the request should not happen in the request. Do the minimum before responding, push the rest to workers.

Example: a total blogs count on the user row. Instead of updating on publish, the API server puts an "on publish" message on a broker and replies. A worker reads it and does `count + 1`.

- Faster responses, fewer concurrent writes hitting the database, less load on the "iPhone" of your infrastructure.
- Cost: the count is slightly delayed.

```mermaid
flowchart LR
    C[Client] --> A[API server]
    A -->|response now| C
    A -->|task message| BR[Broker]
    BR --> W[Workers]
    W --> D[(Database)]
```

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

**Synchronous vs asynchronous**

- Synchronous: the request is handled and answered immediately (load a feed, log in, make a payment).
- Asynchronous: for long-running work (spinning up an EC2 machine, video encoding, large encryption, bulk uploads, auto-captioning). The API server records the request (e.g. a row marked "in progress"), pushes a task onto a broker, and answers right away. Workers pull the task, do it, and update the row to "done". The user is never blocked.
- Rule of thumb: defer or delegate anything you can, for a better user experience.

**Jobs and job servers**

- A job is a unit of work done in the background, independent of any user request. Example: fetch the latest articles from one news source and store them in the database, so the feed stays fresh.
- Job servers run application logic (not user driven business logic). Web servers serve users, job servers keep the data and system up to date.
- What counts as one unit is a design choice. One source per job, or all sources in one job. Decide using how long it takes, how big it is and where it can fail. Smaller jobs fail and retry more cheaply.

## 2. Message queues

**Message queues / brokers** (SQS, RabbitMQ)

- Connect two systems through messages. Example: after a video upload to S3 the upload service sends a message (video id, uploader, path); a video-processing worker downloads it, creates 360p/480p/720p versions and uploads them back.
- Buffering: messages wait in the queue, so a slow consumer (the email sender after an order spike) can process at its own pace.
- Retention is configurable (SQS keeps a message for up to 14 days, 4 by default).
- Reading a message does not delete it. The consumer processes, then explicitly deletes it. If it crashes first, the message reappears at the head of the queue after a timeout (SQS calls this the visibility timeout). Consequence: delivery is at least once, so a message can arrive twice (a user might get two emails). Make the processing logic handle duplicates.
- In a queue, each message goes to exactly one of several identical consumers.

**Order and priority**

- A job queue holds jobs until a job server takes them. A queue is first in, first out (FIFO), like a line at a door.
- A priority queue adds a priority number per job. Highest priority goes first, and ties are broken by FIFO. Example: news P2, magazine P1, blog P2 runs magazine, then news, then blog.
- Something has to put jobs on the queue. Often a web server (or any application server) does it, for example a cron job that enqueues work every day at 12:01 a.m.

**Interview line:** "Reads that repeat go through a cache with a TTL, anything slow or non user facing goes onto a queue for job servers, and I size a job so that a failure only costs me one small retry."

## 3. Queue or stream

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

| | Message queue (SQS, RabbitMQ) | Message stream (Kafka, Kinesis) |
| --- | --- | --- |
| Consumers | **Homogeneous**: all do the same job and share the work | **Heterogeneous**: different teams each read everything |
| Message after reading | Consumer deletes it | Stays until the retention period ends (30, 60, 100 days); consumers just move forward |
| Fits | One job per message (send email, update count) | Several independent jobs on the same event |
| Cost | Billed per message (cheap at small scale) | Billed for running time (wasteful for small workloads) |
| Consumer pulls | Yes | Yes |

**Why streams.** If one worker both updates the count and indexes the blog in Elasticsearch, a crash between the two leaves them inconsistent (count 75, index 74). A retry then double counts (76 vs 75). Two teams also now share one codebase. A stream lets a **search consumer** and an **analytics consumer** each read the same event at their own pace, in separate codebases. If Elasticsearch is down, analytics keeps going. Distributed transactions are the alternative for strong consistency across two stores, and they are costly.

Since Apache Kafka 4.2 (February 2026), **share groups** are production ready. They let many consumers share a topic like a queue, with per-message acknowledgement, so consumers are no longer capped by the partition count. Ordinary consumer groups still behave as described here.

## 4. Kafka essentials

```mermaid
flowchart LR
    P[Producer] -->|message with key| T[Topic: on publish]
    T --> P1[Partition 1]
    T --> P2[Partition 2]
    T --> P3[Partition 3]
    P1 --> C1[Search consumer 1]
    P2 --> C2[Search consumer 2]
    P3 --> C3[Search consumer 3]
```

- **Topic:** a named stream (for example "on publish"). **Partitions:** sub-streams within a topic. A key (for example user id) is hashed so all messages with that key go to the same partition.
- **Ordering is guaranteed only within a partition**, not across the topic. There is no global ordering.
- **Consumer group:** consumers doing the same job together. Kafka assigns partitions to consumers for you. You never subscribe to a partition by hand.
- **Parallelism limit:** at most one consumer per partition in a group. Three partitions means at most three useful consumers. Extra ones sit idle. Fewer consumers than partitions is fine (a consumer reads several partitions). Kinesis shards work the same way.
- **Commit:** the consumer tells Kafka "I have read up to here". After a crash it restarts from the last commit. Delivery is **at least once**, so you may reprocess messages and must tolerate it. Commit in batches, not per message, to avoid network calls. Auto or periodic commit is common.
- **Queue equivalent:** SQS has a **visibility timeout**. If the consumer does not delete the message in time, it reappears. Delete after processing, not before, or you can lose it.
- **Raising throughput beyond partitions:** have the Kafka consumers push to SQS and run hundreds of workers there. This is how most notification systems fan out.
- **Ordering with SQS:** without ordering and sharding, many consumers picked messages for the same object at once. Moving to Kinesis (shard by object id) sent one object's messages to one consumer, which also let them cache and batch writes.
- **SNS** is neither queue nor stream. It broadcasts with no persistence. SNS plus SQS can mimic a stream but loses history.
- Features keep converging (RabbitMQ has persistent queues, Kafka is adding broadcast, databases all support JSON). Avoid absolute rules; know the properties.
- Kafka is not magic. Know these limits before choosing it.

**Interview line:** "I move everything non-essential out of the request into a queue. One job per message uses a queue. Several independent jobs on the same event use a stream, partitioned by the key I need ordering on, and I make consumers idempotent because delivery is at least once."

## 5. Pub/sub

**Real-time pub/sub**

- Queues and streams are pull-based: consumers fetch messages at their own pace from a buffer. Pub/sub pushes: when a publisher sends an event on a channel, the broker immediately forwards it to everyone currently subscribed.
- Example: Redis Pub/Sub (besides caching, Redis has channels you subscribe to). Gives very low latency.
- Limit: zero buffering. Nothing is stored, so a subscriber that joins later gets none of the earlier messages, and a subscriber that is offline when a message is sent misses it.
- Uses: message broadcast across servers (messaging apps), and configuration push (one server changes a config and every API server hears it right away).

**Interview line:** "Slow work goes behind a queue. Delivery is at least once, so consumers must be idempotent. When several services need the same event I use a stream, keyed by what needs ordering. Pub/sub is for listeners that are connected now."

## 6. Quick Q&A

| Question | Answer |
| --- | --- |
| When use async processing? | Long-running or deferrable work, such as encoding, captioning, VM creation |
| Why can a message be delivered twice? | The consumer may crash after processing but before deleting it, so it reappears |
| Queue vs stream? | Queue: one consumer per message and deleted after. Stream: all consumer groups read it and it is retained |
| What is a Kafka partition key for? | Choosing the partition; the same key always goes to the same partition |
| Max consumers in a group? | Equal to the number of partitions of the topic |
| What is an offset commit? | A saved checkpoint so a restarted consumer resumes where it left off |
| Why not write to two queues from the API? | A crash between the two writes leaves systems inconsistent; use one write to a stream |
| What if more consumers than partitions? | The extras get nothing |
| Queue or stream? | One consumer group, one job per message: queue. Several independent jobs per event: stream |
| Does the queue have a retry? | Yes, via visibility timeout, if you delete only after finishing |
| Is a Kafka commit a database commit? | No. It goes to Kafka and records how far this consumer group has read |
| What is the difference between pub/sub and a queue? | Pub/sub pushes to current subscribers with no buffer; a queue stores messages for consumers to pull |
| Can a late subscriber get old Redis pub/sub messages? | No, nothing is stored |
| Pub/sub use cases? | Broadcast between servers, config push |
| Job server vs web server? | Web servers run user driven business logic. Job servers run background application logic, fed by a queue, so slow work does not block users. |
| Queue vs priority queue? | Queue is FIFO. Priority queue sorts by priority first, then FIFO within the same priority. |

## 7. Practice

- Open several terminals, subscribe four to a channel, publish from one, then connect a new subscriber and confirm it gets no history.

## Notes

- **Source:** Arpit Bhayani, System Design for Beginners (lessons 14 to 16), Arpit Bhayani, System Design Masterclass (session 2) and Zero To Mastery, System Design + Architecture, part 1.
- **Updated:** 2026-12-21.
- **Added by me:** Kafka share groups. SQS messages can be up to 1 MiB; for larger payloads store the file in blob storage and send its key.
- **Docs:** [Kafka 4.2 announcement](https://kafka.apache.org/blog/2026/02/17/apache-kafka-4.2.0-release-announcement/), [SQS quotas](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/quotas-messages.html)

**Next: [Live updates: polling, SSE and WebSockets](./08-live-updates.md)**, how does the client hear about changes?

---

[Up one level](./README.md) · [Home](../README.md)
