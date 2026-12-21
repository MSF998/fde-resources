# Blob storage, Bloom filters and big data

Files go in blob storage, huge membership checks go in a Bloom filter, and huge jobs go to a processing tool.

**You are here:** stage 10 of 10 in the [system design path](./README.md#the-path). Before: [Availability and resilience](./09-availability-and-resilience.md). Next: the case studies.

```mermaid
flowchart TD
    A{What is the problem?} -->|files and media| S[Blob storage]
    A -->|have I seen this before| B[Bloom filter]
    A -->|too much data for one machine| P[Spark and friends]
```

## 1. Blob storage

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

- Cheap, durable storage with multiple copies, very high availability (S3 Standard is designed for 99.999999999 percent durability, "11 nines", and 99.99 percent availability), pay for storage and access.
- Native integration with AWS and with big data tools (Spark, Kafka), which is why S3 is nearly synonymous with blob storage.

**Limits**

- Reads are slower than a local SSD attached to the machine. Use S3 when slower reads are fine (images, video, backups), not for data needing very fast reads.
- Not a full file system: you use the SDK or API calls rather than native file system calls.

**Use S3 for**

- Database backups, application log archives, static site hosting, images, video, audio, CSV exports.
- Moving old or infrequently accessed data out of the database (e.g. old notifications) or logs off server disks.
- Anything that must be centrally accessible to many services, and big data storage.

**Interview line:** "I store uploaded files in blob storage like S3 instead of on the API server's disk, so any server can serve any request and storage scales independently. It's cheap and durable but slower to read than local SSD, and I keep only the object key in my database."

## 2. Bloom filters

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

**How it works** (the source's single-hash simplification)

- A "filter" is a bit array. For 8 bits: hash the word, take it modulo 8, and set that bit to 1. Apple maps to bit 2, ball to bit 6, cat to bit 2 (the same bit as apple).
- Check a word by hashing it and looking at the bit. Bit 0 means definitely not present (dog maps to 5, which is 0). Bit 1 means maybe present (elephant maps to 6, set by ball, so it is a false positive).
- Space: apple, ball and cat take about 12 bytes as strings, but only 1 byte (8 bits) in the filter.
- Note: real Bloom filters use several hash functions per item, not one. The standard sizing formulas (not given in the source) for n items and false positive rate p are m = -n ln p / (ln 2)^2 bits and k = (m/n) ln 2 hash functions.

**Trade-offs**

- Gains: much less space, fast checks. Loses: correctness on "yes" answers (false positives), and no deletion.
- As more items go in, more bits become 1 and the false positive rate rises; if every bit is 1, every check says "yes".
- A plain Bloom filter has a fixed size: the modulo and hash positions cannot change, so enlarging means building a new one from the source of truth. A Bloom filter is therefore never the source of truth.
- Redis 8 includes Bloom filters. By default they grow by adding a sub-filter when full (`BF.RESERVE key error_rate capacity`, expansion 2). `NONSCALING` turns that off, and the false positive rate then rises past capacity.

**Where to use** (the filter must say "definitely not present", and rare false positives are acceptable)

- Recommendation feeds (Instagram reels, Medium articles), Tinder swipes (skip profiles already swiped), feed generation (show posts the user has definitely not seen), and web crawlers (skip URLs already visited).
- Don't use it when a false "yes" is unacceptable.

**Interview line:** "A Bloom filter is a bit array plus hash functions that answers 'definitely not in the set' or 'maybe in the set'. It uses far less memory than storing the keys, with no deletes and a tunable false positive rate. I use it to avoid showing or crawling the same thing twice, with the real data kept in a database."

## 3. Big data tools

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
- Others named: Flink, DuckDB, Flume, NiFi, Pinot, Airflow, Airbyte, Hadoop/HDFS and MapReduce. The source says to know Spark well and treat the rest as optional.

**Interview line:** "Big data tools distribute a job across commodity machines: a coordinator splits the data, workers process partitions, and the tool handles failures, retries and completion. I use Spark for batch and streaming jobs, and write only the transformation logic."

**Collecting the data: data hose and warehouse**

- Companies collect user behaviour (clicks, searches, payments) to understand users and improve the product. Google Analytics is one way. Rolling your own uses a data hose and a data warehouse.
- Events come from the web server's business logic or straight from the front end into the **data hose** (the entry point for raw events).
- The hose reshapes the data into a storable format. Both the raw and the reshaped versions go into the **data warehouse** (a storage solution, similar to a database).
- These are common at scale but not strictly required for a system to work.

## 4. Quick Q&A

| Question | Answer |
| --- | --- |
| What does blob stand for? | Binary large object |
| Why not store uploads on the API server's disk? | Doesn't scale across servers and ties files to one machine |
| What is a bucket? | A globally unique namespace holding objects addressed by keys |
| What is S3 good at? | Cheap, durable, scalable storage of any file |
| What is it weak at? | Read speed compared to a local SSD; no native file system API |
| Typical S3 uses? | Media, backups, logs, exports, big data, archiving old data |
| Equivalent services? | Google Cloud Storage, Azure Blob Storage, HDFS |
| What does a "no" mean? | The item is definitely not present |
| What does a "yes" mean? | The item may be present (could be a false positive) |
| Can you delete from a Bloom filter? | No, the source's design drops deletion |
| Why is it space efficient? | It stores bits, not the items |
| What happens as it fills up? | The false positive rate climbs towards 100 percent |
| How do you enlarge one? | A plain one is rebuilt from the source of truth. Redis adds sub-filters automatically by default |
| Is it the source of truth? | No, it is an auxiliary structure |
| Use cases? | Recommendations, swipe feeds, web crawlers |
| What is commodity hardware? | Ordinary general-purpose machines, not specialized and costly hardware |
| Why use a distributed processing tool? | One machine can't handle the data or compute time, and failure handling is hard to build yourself |
| What does the coordinator do? | Splits the job, assigns chunks, handles failures, merges results |
| What if a worker dies in Spark? | The coordinator reassigns its chunk to another worker |
| Which tool to learn first? | Apache Spark, including Spark Streaming |
| Is big data only aggregations? | No, also copying, transforming and enriching data |

## 5. Practice

- Use the AWS free tier; read the API docs; try partial reads, replacing a file, uploading a large file; learn ACLs.
- Use Redis Bloom commands, insert random keys, and deliberately find a false positive; read Arpit Bhayani's Go Bloom filter repository.
- Run Spark locally on a sales dataset using data frames; then build a Spark Streaming job that reads blog-publish events from Kafka, looks up user details and writes enriched JSON files to disk.

## Notes

- **Source:** Arpit Bhayani, System Design for Beginners (lessons 22, 23, 25) and Zero To Mastery, System Design + Architecture, part 1.
- **Updated:** 2026-12-21.
- **Corrected:** the S3 durability figure was quoted as 99.99999 percent. S3 Standard is designed for 11 nines.
- **Corrected:** the course said Redis does not resize a Bloom filter. Redis Bloom filters scale by default.
- **Added by me:** the Bloom filter sizing formulas and the note on several hash functions.
- **Docs:** [S3 storage classes](https://aws.amazon.com/s3/storage-classes/), [Redis Bloom filter](https://redis.io/docs/latest/develop/data-types/probabilistic/bloom-filter/)

**Next: [Case study: online/offline indicator](./case-studies/01-online-indicator.md)**, the first place to use all of this.

---

[Up one level](./README.md) · [Home](../README.md)
