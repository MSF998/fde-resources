# Case study: Tinder-style feed

**You are here:** case study 6 of 12 in the [system design path](../README.md#the-path). Before: [Real-time abuse masker](./05-abuse-masker.md). Next: [Twitter trends](./07-twitter-trends.md).

**Diagram: Tinder-style feed**

```mermaid
flowchart LR
    App[App] --> API[API]
    App -->|location| Geo[(Redis geo)]
    API --> Q[[Queue]]
    Q --> Gen[Feed generator]
    Gen --> Geo
    Gen --> Prof[(Profiles)]
    Gen --> BF[(Bloom filter per user)]
    Gen --> Feed[(Feed table)]
    API --> Feed
    API -->|both said yes| M[(Matches)]
```

**Reuse:** one record per feed item, never one ever-growing list.

**Problem:** show each user a feed of nearby profiles with common interests; support swipe left (no) and right (yes); never show a profile the user has already swiped; create a match when both swipe right. Goals: geospatial data and efficiency at scale.

**Feed criteria:** proximity first, then common interests (without either, users just swipe left).

**1. Location**

- The app periodically sends latitude and longitude over HTTP (the auth token in the header identifies the user). Only the current location is kept, not history.
- Size: user id 4 B + latitude 4 B + longitude 4 B = 12 B per user; 50 million users is 600 MB. Data isn't the problem; the write and query load is. So the store must support geospatial queries, accept fast writes and shard easily: Redis (key is the user id, geo support for radius queries).

**2. Interests / profiles**

- Social login (Facebook, Google, Twitter): after the user authorizes, the auth service pushes a message (Kafka or SQS; login is rare so it doesn't matter which) and enricher workers call each provider's API with the token and save what they get in a profile database. Users also write their own bio.
- Auth DB: MySQL or Postgres. Profile DB: a NoSQL document store (MongoDB, DynamoDB), not for scale but because the provider data is semi-structured with no common schema. Access is by user id only.

**3. When to generate the feed**

- The client shows about 10 profiles and calls the backend when it is about to run out (say near the 8th). Simpler than the server counting what each user has seen.

**4. Feed database** (potentially n x n entries: 50 million squared is 25 x 10^12 in the worst case), so it must shard heavily; access is by user.

- Never store the whole feed as one list in one document: it is unbounded and hits document size limits.
- Use one record per feed item: partition (hash) key user id, sort (range) key created-at, descending, in DynamoDB.
- Trade-off for the item content: store only the candidate user id (cheaper storage, but a profile service call per item at serve time) or embed the candidate profile (no extra call, but duplicated data, stale if the profile changes, and more storage). No single right answer.

**5. Feed generator**

- The feed API puts a message on a queue; a feed generator service finds the nearest users in Redis, loads their profiles, picks the best matches (for example, fetch 50 and keep the best 10) and writes them to the feed database. Asynchronous but must be fast, so scale the workers.

**6. Swipes and matches**

- No separate swipe database: add an `is_interested` attribute to the feed item (null by default, false for left, true for right).
- On a right swipe by A on B: mark A's item; then check B's feed for an entry for A. If it exists and is true, create a match. If B has no entry for A or said no, do nothing.
- A match database (key value, with a unique match id, e.g. a UUID) feeds the messaging service and other features.

**7. Zero repetition**

- Indexing the feed on candidate id would be wasteful. Use a Bloom filter per user in Redis (say about 10 KB each) that records every swiped profile. The generator checks it before adding a candidate to the feed, and updates it on every swipe.
- Cost: false positives mean a few unseen people are skipped, which is fine among a million candidates.

**Exercise from the source:** play with Redis Bloom filters and Redis geospatial radius queries (e.g. all users in a 5 km radius).

**Interview line:** "Proximity comes from Redis geo queries on current locations; profiles from a NoSQL store filled by enrichers after social login; a feed generator writes per-user feed items (user id partition key, created-at sort key) to DynamoDB; swipes are an attribute on the feed item; and a per-user Redis Bloom filter prevents repeats."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| Why Redis for location? | Geo queries, fast writes, shardable; the data is only 600 MB, so load is the issue |
| Why a NoSQL profile store? | Semi-structured provider data with no fixed schema |
| Why not store the feed as one list per user? | Unbounded growth would exceed document size limits |
| Feed table keys? | Partition on user id, sort on created-at |
| Where are swipes stored? | An is\_interested attribute on the feed item |
| How is a match detected? | The other user's feed item for you is also marked interested |
| How to avoid repeats? | A per-user Redis Bloom filter checked by the generator |
| When is the next feed fetched? | The client asks when it's nearly out of profiles |

## Notes

- **Source:** Arpit Bhayani, System Design for Beginners (lesson 30).
- **Updated:** 2026-12-21.

**Next: [Twitter trends](./07-twitter-trends.md)**, stream pipelines and precomputing.

---

[Up one level](./README.md) · [Home](../../README.md)
