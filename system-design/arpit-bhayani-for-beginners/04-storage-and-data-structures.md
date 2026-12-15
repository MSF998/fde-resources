# Storage, data structures and big data

From Arpit Bhayani, System Design for Beginners.

## 14. Blob storage and S3

Source: lesson 22 (blob storage and S3).

**Diagram: Blob storage and CDN**

```mermaid
flowchart LR
    U[User] -->|upload| API[API server]
    API --> S3[(Blob storage)]
    API --> DB[(Database: object key only)]
    U -->|download static file| CDN[CDN edge]
    CDN -->|on a miss| S3
```

**What blob storage is**

- Blob = binary large object: any file, treated as a stream of bytes with no schema or format constraints. S3 (AWS managed service) is the best-known example; GCS, Azure storage and HDFS are similar.
- Before: the API server saved uploads to a local disk in a hard-coded static folder, building an absolute path from the folder plus the file name and serving it back from the same path. With many servers this breaks: each server has its own files, so you would need sticky routing, and local disks fill up.
- With S3: servers store and fetch files from a shared, network-attached, effectively infinitely scalable store. Any API server can serve any request because all of them talk to S3.

**How S3 is organised**

- A bucket is a namespace with a globally unique name (e.g. `insta-images`).
- Keys look like paths: user 123's image stored as `user123/72896.png` in the bucket. The API server uploads it through the AWS SDK.
- Operations: create, replace, delete, read the whole file or a byte range, upload large files; plus access control (ACLs and policies) to keep files private.

**Strengths**

- Cheap, durable storage with multiple copies, very high availability (the lesson quotes 99.99999 percent, roughly 11 nines for durability in AWS docs; check current figures), pay for storage and access.
- Native integration with AWS and with big data tools (Spark, Kafka), which is why S3 is nearly synonymous with blob storage.

**Limits**

- Reads are slower than a local SSD attached to the machine. Use S3 when slower reads are fine (images, video, backups), not for data needing very fast reads.
- Not a full file system: you use the SDK or API calls rather than native file system calls.

**Use S3 for**

- Database backups, application log archives, static site hosting, images, video, audio, CSV exports.
- Moving old or infrequently accessed data out of the database (e.g. old notifications) or logs off server disks.
- Anything that must be centrally accessible to many services, and big data storage.
- Exercise from the course: use the AWS free tier; read the API docs; try partial reads, replacing a file, uploading a large file; learn ACLs.

**Interview line:** "I store uploaded files in blob storage like S3 instead of on the API server's disk, so any server can serve any request and storage scales independently. It's cheap and durable but slower to read than local SSD, and I keep only the object key in my database."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| What does blob stand for? | Binary large object |
| Why not store uploads on the API server's disk? | Doesn't scale across servers and ties files to one machine |
| What is a bucket? | A globally unique namespace holding objects addressed by keys |
| What is S3 good at? | Cheap, durable, scalable storage of any file |
| What is it weak at? | Read speed compared to a local SSD; no native file system API |
| Typical S3 uses? | Media, backups, logs, exports, big data, archiving old data |
| Equivalent services? | Google Cloud Storage, Azure Blob Storage, HDFS |

## 15. Bloom filters

Source: lesson 23 (Bloom filters).

**Diagram: Bloom filter**

```mermaid
flowchart TD
    A[Is this item in the set?] --> B{"Bits for its hashes<br/>all set?"}
    B -- no --> N[Definitely not. Trust it]
    B -- yes --> M["Maybe. Check the source of truth<br/>if a wrong yes matters"]
```

**What and why**

- A Bloom filter is a probabilistic (approximate) data structure. If it says "no", the item is definitely not in the set. If it says "yes", the item may be in the set (a false positive is possible).
- Problem: Instagram must not recommend a reel you already watched. Keeping a set of every watched post id per user grows huge across millions of users and thousands of reels, and the set must be loaded into memory to check, which is expensive and slow.
- Key insight: a watch is never undone, so you never need to remove an item. Giving up deletion lets you stop storing the actual ids.

**How it works** (the lesson's single-hash simplification)

- A "filter" is a bit array. For 8 bits: hash the word, take it modulo 8, and set that bit to 1. Apple maps to bit 2, ball to bit 6, cat to bit 2 (the same bit as apple).
- Check a word by hashing it and looking at the bit. Bit 0 means definitely not present (dog maps to 5, which is 0). Bit 1 means maybe present (elephant maps to 6, set by ball, so it is a false positive).
- Space: apple, ball and cat take about 12 bytes as strings, but only 1 byte (8 bits) in the filter.
- Note: real Bloom filters use several hash functions per item, not one. The standard sizing formulas (not given in the lesson) for n items and false positive rate p are m = -n ln p / (ln 2)^2 bits and k = (m/n) ln 2 hash functions.

**Trade-offs**

- Gains: much less space, fast checks. Loses: correctness on "yes" answers (false positives), and no deletion.
- As more items go in, more bits become 1 and the false positive rate rises; if every bit is 1, every check says "yes".
- Size is fixed when created. It can't just be grown, because the modulo and the hash positions change. To enlarge: create a bigger filter and re-insert every key from the source of truth (a database). So the Bloom filter is never the source of truth; it is an auxiliary structure. Over-provision up front; the lesson says 1 KB is enough for most use cases unless you operate at massive scale.
- Redis offers Bloom filters natively; you specify the size and false positive rate when creating one. Per the lesson, you re-ingest keys yourself to enlarge it (the instructor corrected an earlier remark that Redis resizes it).

**Where to use** (the filter must say "definitely not present", and rare false positives are acceptable)

- Recommendation feeds (Instagram reels, Medium articles), Tinder swipes (skip profiles already swiped), feed generation (show posts the user has definitely not seen), and web crawlers (skip URLs already visited).
- Don't use it when a false "yes" is unacceptable.
- Exercise from the course: use Redis Bloom commands, insert random keys, and deliberately find a false positive; read the instructor's Go Bloom filter repository.

**Interview line:** "A Bloom filter is a bit array plus hash functions that answers 'definitely not in the set' or 'maybe in the set'. It uses far less memory than storing the keys, with no deletes and a tunable false positive rate. I use it to avoid showing or crawling the same thing twice, with the real data kept in a database."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| What does a "no" mean? | The item is definitely not present |
| What does a "yes" mean? | The item may be present (could be a false positive) |
| Can you delete from a Bloom filter? | No, the lesson's design drops deletion |
| Why is it space efficient? | It stores bits, not the items |
| What happens as it fills up? | The false positive rate climbs towards 100 percent |
| How do you enlarge one? | Build a bigger filter and re-insert all keys from the source of truth |
| Is it the source of truth? | No, it is an auxiliary structure |
| Use cases? | Recommendations, swipe feeds, web crawlers |

## 16. Consistent hashing

Source: lesson 24 (consistent hashing).

**Diagram: Consistent hashing**

A key belongs to the first node clockwise. The ring here runs from 0 to 15.

```mermaid
flowchart LR
    N0["Node 0 at 3<br/>owns 13 to 3"] --> N2["Node 2 at 8<br/>owns 4 to 8"]
    N2 --> N1["Node 1 at 12<br/>owns 9 to 12"]
    N1 --> N0
```

Adding a node takes keys only from the next node clockwise. Removing one hands its keys to that next node.

**What it is (and isn't)**

- Consistent hashing is an algorithm, really a function call, that answers one question: which node owns this key (or request, or partition)? It is not a service, and it does not move data for you.

**Hash-based routing and why it breaks for stateful nodes**

- A load balancer or proxy computes `hash(key) mod N` to pick one of N nodes. For stateless API servers this is fine: removing a server just changes N, and any server can handle any request.
- For a distributed key-value store the nodes are stateful: a key must always go to the node holding it. If N changes (say 3 to 2), the hash of most keys maps to a different node, so you must re-hash every key and move data before serving. In the lesson's example 3 of 6 keys (about 50 percent) had to move; with billions of keys that is a huge transfer.

**How consistent hashing works**

- Use the same hash function without the modulo; its output range (e.g. 0 to 2^128 - 1, or 0 to 15 in the example) forms a ring.
- Each node is placed on the ring at the hash of its identifier (IP): node 0 at slot 3, node 2 at 8, node 1 at 12.
- To find the owner of a key, hash the key to a point on the ring and take the first node clockwise (the next node to the right, wrapping around). Key hashing to 0 belongs to node 0 (slot 3); key hashing to 10 belongs to node 1 (slot 12).
- Implementation: not a linked list. Keep a sorted array of node positions and use a binary search to find the next node. It lives inside the proxy or load balancer as a function.

**Scaling up and down**

- Add a node: hash its identifier to a slot (say slot 1). Only the keys between the previous node and the new slot, which used to belong to the next node clockwise, now belong to the new node. Operationally: snapshot that next node, build the new node from the snapshot, add it to the ring, then delete the keys the old node no longer owns. No other node is touched.
- Remove a node: copy everything it holds to the next node clockwise, then remove it from the ring. Only that neighbor is affected.
- Result: minimal data movement compared with `mod N`.
- Not covered in the lesson: with few nodes the ring can be unbalanced, and production systems usually place each node at many points on the ring (virtual nodes) to even out load.
- Exercise from the course: read the instructor's 2020 blog post on consistent hashing and implement it in your language with a sorted array and binary search.

**Interview line:** "Consistent hashing places nodes and keys on a hash ring; a key belongs to the next node clockwise. When a node is added or removed only its neighbor's keys move, instead of most keys as with hash mod N. It only tells you who owns a key; I still handle the data movement."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| What problem does consistent hashing solve? | Data ownership with minimal data movement when nodes change |
| Why does hash mod N fail for stateful nodes? | Changing N remaps most keys, forcing large data transfers |
| Does it work for stateless servers? | Yes, `mod N` is fine there since any server can serve any request |
| Who owns a key on the ring? | The first node clockwise from the key's hash |
| What happens when a node is added? | Only the next node's keys that now fall before the new node move |
| What happens when a node is removed? | Its data goes to the next node clockwise |
| Is it a service? | No, it is a function call in the proxy or load balancer |
| How is it implemented? | A sorted array of node positions plus binary search |

## 17. Introduction to big data tools

Source: lesson 25 (introduction to big data tools).

**Diagram: Big data job**

```mermaid
flowchart LR
    J[Job] --> M[Coordinator]
    M --> W1[Worker: part 1]
    M --> W2[Worker: part 2]
    M --> W3[Worker: part 3]
    W1 --> R[Merged result]
    W2 --> R
    W3 --> R
```

**What big data processing is**

- A set of tools that process data in a distributed way on commodity hardware (ordinary general-purpose cloud machines, not costly specialized hardware): divide and conquer when one machine isn't enough.
- Uses: analytics, training ML models, moving, transforming and enriching data between databases, warehouses and other systems, not just sums and averages.

**Word-frequency example (1 TB of text)**

- Single machine: read once, update an in-memory hash map per word (O(n) over the data).
- Parallelize: 10 threads each handle 100 GB. But with 10 TB, or limited CPUs per machine, you need many machines.
- Distributed version: split the file into partitions, give one to each server, each computes its own word counts, then send them to a coordinator that merges them. The user submits the job to the coordinator only.
- Hard parts the coordinator must handle: a machine crashing mid-chunk, partial results, a machine that never responds, ensuring completion, clean-up of temporary files, logging and error reporting. You don't want to rewrite this each time, which is what big data tools provide: you write only the business logic.

**Tools**

- Spark: large-scale processing on commodity hardware with one master (coordinator) and many workers. If a worker dies, its chunk is reassigned to another. Has connectors for most databases and warehouses (MySQL, Postgres, MongoDB, Redshift) and uses data frames.
- Example 1: merge users, orders, payments and logistics databases into a warehouse such as Redshift, in parallel.
- Example 2: read blog-published events from Kafka, enrich each with user and payment details from databases, and write to Elasticsearch for dashboards (Spark Streaming).
- Others named: Flink, DuckDB, Flume, NiFi, Pinot, Airflow, Airbyte, Hadoop/HDFS and MapReduce. The lesson says to know Spark well and treat the rest as optional.
- Exercise from the course: run Spark locally on a sales dataset using data frames; then build a Spark Streaming job that reads blog-publish events from Kafka, looks up user details and writes enriched JSON files to disk.

**Interview line:** "Big data tools distribute a job across commodity machines: a coordinator splits the data, workers process partitions, and the tool handles failures, retries and completion. I use Spark for batch and streaming jobs, and write only the transformation logic."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| What is commodity hardware? | Ordinary general-purpose machines, not specialized and costly hardware |
| Why use a distributed processing tool? | One machine can't handle the data or compute time, and failure handling is hard to build yourself |
| What does the coordinator do? | Splits the job, assigns chunks, handles failures, merges results |
| What if a worker dies in Spark? | The coordinator reassigns its chunk to another worker |
| Which tool to learn first? | Apache Spark, including Spark Streaming |
| Is big data only aggregations? | No, also copying, transforming and enriching data |

---

[Previous](./03-caching-and-communication.md) · [Index](./README.md) · [Next](./case-studies/18-product-listing.md)
