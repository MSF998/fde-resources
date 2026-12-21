# Case study: URL shortener

**You are here:** case study 8 of 12 in the [system design path](../README.md#the-path). Before: [Twitter trends](./07-twitter-trends.md). Next: [Pastebin and Gists](./09-pastebin.md).

**Diagram: URL shortener**

```mermaid
flowchart TD
    subgraph Create
        A[API server] -->|random server and range| T[(Ticket servers)]
        A -->|base-62 code| KV[(Code to URL store)]
    end
    subgraph Redirect
        U[Browser] --> B[API server]
        B --> C[(Redis)]
        B -->|on miss| KV
        B --> K[[Kafka]]
        K --> An[(Analytics store)]
        B -->|301| U
    end
```

**Reuse:** hand out ranges so many nodes can create unique ids.

**Requirements:** generate pseudo-random, human-readable short URLs that are hard to guess; visiting one redirects to the original. Custom aliases are out of scope. Scale: 100 million new URLs per month. Goals: partitioning, sharding and an out-of-the-box id scheme.

**Why the obvious ideas fail**

- Hash the URL (MD5, SHA-256): the output is too long (SHA-256 is 256 bits; the source says '16 bytes', but 256 bits is 32 bytes, still far too long to be short). Also hashing is deterministic, so two users shortening the same URL get the same short link and you can't give each owner separate click statistics.
- Auto-increment id as the code: short, but predictable (1729, 1730...), so anyone can scrape every link.
- Encode the auto-increment id: map the id to a string with a base-62 alphabet (a to z, A to Z, 0 to 9 = 62 characters, so 6 bits per character). Example from the source: id 79 is `1001111`; left-pad to 12 bits as `000001 001111`, giving `b` and `p`, i.e. `bp`. Encoding, not encryption.
- Shuffling the character map hides the pattern but only a little: sequential ids still yield predictable neighbors. The root cause is the sequential ids, so the id must be unique and pseudo-random.

**Storage**

- A key-value store: short code to original URL plus metadata (created by, last accessed). Shortcode needs a unique key. About 8 bytes of code plus 120 bytes of URL per row, at 100 million per month is about 12.8 GB per month. Storage isn't the issue; request load is, so use a shardable key-value store (or a relational one with manual sharding).

**Redirect path**

- API server looks up the code (Redis cache first, since new URLs are hit most; then the database), puts an analytics event on Kafka (IP, user agent, OS, optional location from the request headers) before replying, then responds with an HTTP 301 so the browser redirects. (My note: 301 is cacheable by browsers, so repeat clicks may bypass your server and analytics; 302 avoids that. The source uses 301.)
- Kafka consumers write into a stats store (Elasticsearch or MongoDB, both strong at aggregations) that feeds a dashboard (e.g. Grafana) sold to customers as analytics.

**Generating the id: ticket servers with ranges**

- Need unique, pseudo-random, collision-free integers, atomically, at scale. Peak load is roughly 4,000 requests per minute (average about 2,000: 100 million per month is about 3 million per day, 125,000 per hour), so more than one node.
- Small-scale idea: a database table of ranges (id, start, end, current), e.g. 0 to 1000 split into four ranges of 250. To get an id: pick a range at random, then in one transaction read `current` and increment it by one. Because the range is picked at random each time but increments within the range, ids look scattered but never repeat. The id is then encoded with the custom base-62 map in the API server's memory.
- API servers know the ticket servers and their range ids (loaded at startup).
- Sizing the id space:
  - 32 bits is about 4 billion, which lasts about 40 months at 100 million per month. Too short.
  - 64 bits: 1.84 x 10^19 / 10^8 per month, about 1.5 x 10^10 years. Safe. A 64-bit id is 11 characters at 6 bits each.
  - Want codes 3 to 8 characters long: 18 bits minimum to 48 bits maximum. The source uses 2^18 as about 100,000 (really 262,144) and says 2^48 is 5.6 x 10^14 (really about 2.8 x 10^14); the method is right, the exact figures are a little off. Use big integers (64 bit) for range start and end.
  - One range lasts a year: 1.2 billion ids (12 months x 100 million). The number of ranges is the space divided by that: roughly 500,000 (the source's figure; with the corrected 2^48 it would be around 230,000, which doesn't change the design).
- Spread the ranges over several ticket servers, each owning a distinct subset. Randomness comes from choosing a ticket server at random, then a range at random, then the incrementing counter.
- Scraping can never be fully prevented (rate limiting helps); the huge space of 3 to 8 character codes just makes it unrewarding.

**Exercise from the source:** implement the integer-to-string encoding and back with a custom bit map; explore what request headers give for analytics (OS, browser, location) and visualize in Elasticsearch; implement the range transaction on two small database instances.

**Interview line:** "I don't hash and I don't expose auto-increments. Ticket servers hold many ranges; the API server picks a server and a range at random and atomically increments the range's counter, then base-62 encodes the integer with a private map. Redirects go through a Redis cache and publish click events to Kafka for analytics."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| Why not hash the URL? | Too long, and identical URLs get identical short links |
| Why not use the raw auto-increment id? | It is predictable, so links can be scraped |
| Characters in a short code? | 62: a-z, A-Z, 0-9; 6 bits each |
| What is a ticket server? | A database of id ranges that hands out unique integers atomically |
| How does it get randomness without collisions? | Random range choice plus an atomic counter within the range |
| Why 64-bit ids? | 32 bits runs out in about 3 years at this scale |
| Which status code redirects? | 301 in the source (302 if you want every click to reach the server) |
| Why Kafka on redirect? | To capture click analytics without slowing the response |

## Notes

- **Source:** Arpit Bhayani, System Design for Beginners (lesson 32).
- **Updated:** 2026-12-21.

**Next: [Pastebin and Gists](./09-pastebin.md)**, blob storage and expiry.

---

[Up one level](./README.md) · [Home](../../README.md)
