# Case study: Web crawler

**You are here:** case study 12 of 12 in the [system design path](../README.md#the-path). Before: [Recommendation engine](./11-recommendation-engine.md). Next: the design documents.

**Diagram: Web crawler**

```mermaid
flowchart LR
    Sch[Scheduler and re-index requests] -->|hash domain onto ring| Q[[Queue per crawler group]]
    Q --> C[Crawlers]
    C --> UDB[(URL and domain database)]
    C --> D[Local disk]
    D --> Z[Zip and upload daemon]
    Z --> S3[(S3 batches)]
    S3 --> Sp[Spark parse]
    Sp --> Idx[(Inverted index)]
```

**Reuse:** work backwards from the output, and batch small writes.

**Goal and scope:** crawl a huge number of HTTP pages and build an inverted index (for each word, the list of documents that contain it). Relevance ranking is out of scope (TF-IDF is the keyword to look up). Scale and efficiency matter. A crawler (spider) starts from seed URLs, downloads pages, extracts links and visits them breadth-first. Scrapy is the well-known open source tool.

**1. Inverted index storage (the output)**

- Estimate: 1 billion pages with 32-byte ids, 1 million unique words, each word in about 1 percent of pages (10 million documents): 1 million words x 10 million ids x 32 bytes is about 320 TB (the key size of about 8 bytes is negligible). One node can't hold that, so use a distributed persistent key-value store such as DynamoDB.
- Space optimizations: compress rarely used lists (costs CPU to decompress); or a champion list, keeping only the top or most important documents per word (e.g. 1 million of 10 million).
- DynamoDB limits an item to 400 KB, so a list of millions of ids cannot be one item: split each word across many items (word as partition key, document id as sort key). A search engine reads this index and applies relevance on top.

**2. Filling the index**

- A Spark (or Hadoop MapReduce) job reads batches of crawled pages from S3, parses the HTML (strip scripts, styles and tags, keep body text), tokenizes and updates the index. Distributed because one machine can't parse a billion pages.
- S3 layout: batch pages into zip files (batching is one of the best performance tricks; one S3 write per page is slow and costly). Partition by time in the path, e.g. `internet/<year>/<month>/<day>/<5-minute slot>/batch.zip`, so you know what is processed and what is recent.

**3. Getting pages to S3**

- Crawlers write pages to the local disk in the same time-based folder structure. A small daemon, running a few minutes behind the clock, zips finished folders, uploads them to S3 and deletes the local folder (new writes always go to the current time slot, so old slots are complete). If the daemon crashes the disk still has the data; if a disk is lost, you simply re-crawl.

**4. Coordinating crawlers: URL database**

- A shared database tracks, per URL: id, last crawled time and statistics of the last five crawls. Older crawl history is archived to S3 so documents stay small. Partition (shard) by domain so a domain's URLs sit on one node and crawling happens one domain at a time.
- Per-domain configuration (cool-down period, rank or reputation, name and icon) lives in a second collection in the same database. Don't create a new database for everything; reuse existing ones.
- Skip repeat crawls: before crawling, read the domain's cool-down; if the URL was crawled within that period (say a week), discard the request. Pages rarely change, and this avoids load on websites.

**5. Bloom filter (optional optimization)**

- Keep a Bloom filter of recently crawled URLs (Redis Bloom filter or your own). If it says no, the URL is definitely not recently crawled, so crawl it without hitting the URL database. If it says yes, check the database. Don't put all URLs in it: the size is fixed in advance, so it would fill up and the false positive rate would climb; rebuild it every few hours or days. You could skip the filter entirely since databases cache hot keys; add it only if you know why.

**6. Priority crawling:** run separate crawler groups per priority (e.g. news sites at P0, everything else at P1); each domain is assigned a priority.

**7. Triggering crawls:** crawlers read from a queue. Two sources feed it: a scheduler that finds pages not crawled for a long time (e.g. every three months by default), and user re-index requests (like submitting a sitemap.xml to Google).

**8. Duplicate content:** about 28 percent of the web is duplicate. Hash each page's content and skip pages whose hash is already stored (string comparison is too slow). A trade-off: hash collisions may skip genuinely new pages. It's optional.

**9. Which crawler owns which domain:** use consistent hashing. Hash the domain onto the ring; the crawler group at the next position clockwise owns it. Benefits: one group handles all of a domain (resolves DNS once and caches it, no overlap between crawlers), and if a group fails its domains move to neighbors. In the design there are several queues, one per crawler group; the scheduler or re-index request uses the ring to pick the queue. (The source mentions a ring of 2^120 slots; typical rings use 2^128 or 2^32, which doesn't change the idea.)

**End-to-end flow:** queue message, crawler, local disk, daemon zips and uploads to S3, Spark parses and tokenizes, inverted index in DynamoDB; with the URL database, domain configuration and optional Bloom filter deciding what to crawl.

**Exercise from the source:** write a small Scrapy crawler and ingest into Elasticsearch (learn how inverted indexes power search); skip a page crawled within the last minute; implement consistent hashing; run five crawler processes that never overlap using it.

**Interview line:** "I work backwards: a DynamoDB inverted index (about 320 TB), filled by Spark from time-partitioned zip batches on S3; crawlers write locally and a daemon batches uploads; a URL and domain database enforces cool-downs; consistent hashing assigns each domain to one crawler group, fed by a scheduler and a re-index queue."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| What is an inverted index? | Map from a word to the documents that contain it |
| Why batch pages into zip files? | One S3 write per page is slow and expensive |
| Why partition S3 paths by time? | Easy to find recent unprocessed batches |
| How to avoid re-crawling too soon? | A per-domain cool-down checked against last crawled time |
| Where does domain configuration live? | A second collection in the same URL database |
| Why not store every URL in the Bloom filter? | It would fill up and raise false positives; rebuild periodically with recent URLs |
| How to prioritize news sites? | Separate crawler groups per priority |
| How is a domain assigned to a crawler? | Consistent hashing of the domain onto a ring of crawler groups |
| What is a champion list? | Keep only the most important documents per word to save space |
| What triggers a crawl? | Messages from the scheduler or user re-index requests |

## Notes

- **Source:** Arpit Bhayani, System Design for Beginners (lesson 36).
- **Updated:** 2026-12-21.
- **Added by me:** the DynamoDB item size limit.
- **Not verified:** the figure that about 28 percent of the web is duplicate.

**Next: [What is a BRD](../design-docs/what-is-a-brd.md)**, the start of the documents you write before building.

---

[Up one level](./README.md) · [Home](../../README.md)
