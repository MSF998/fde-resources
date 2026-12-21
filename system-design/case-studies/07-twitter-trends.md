# Case study: Twitter trends

**You are here:** case study 7 of 12 in the [system design path](../README.md#the-path). Before: [Tinder-style feed](./06-tinder-feed.md). Next: [URL shortener](./08-url-shortener.md).

**Diagram: Twitter trends**

```mermaid
flowchart LR
    Tw[Tweets] --> K[[Kafka]]
    K --> N[Fetch news links and cluster]
    N --> ES[(Elasticsearch clusters)]
    K --> Cl[Clean and tag entities]
    Cl --> Ct[(Counts per time window)]
    Ct --> Rank[Score and rank]
    Rank --> Job[Periodic enrich job]
    ES --> Job
    Job --> Tr[(Trends table)]
    API[Trends API] --> Tr
```

**Reuse:** do the heavy work in the background and serve a precomputed table.

**Problem:** the trends page shows trending topics and entities (not just hashtags). Clicking a trend shows a representative image and top articles from reliable sources. The point: a simple-looking feature hides many components; build it one piece at a time from input to output.

**A. Input: tweets into Kafka**

- About 350,000 tweets per minute. Ingestion must be asynchronous: the API stores the tweet in the tweets database (sharded by user id, so a user's timeline stays on one shard and cross-shard queries are minimized) and publishes an event to Kafka (high write throughput and durability).

**B. Path 1: news clusters (the content behind a trend)**

1. Filter tweets that link to approved news sources (and replies or comments on them). Extract the URLs and push them to another Kafka topic.
2. Fetch each URL's page (title, image, body) and store it in a key-value database: URL, tweets that share it, and metadata.
3. Cluster the articles and tweets with any suitable algorithm (supervised or unsupervised, e.g. TF-IDF vectors; the source treats the algorithm as data science, out of scope). A predefined topic taxonomy (sports, cricket, politics...) exists, while clusters capture fine-grained events (a specific series). Rank clusters by recency as well as size, since recent events matter more.
4. Store each cluster in Elasticsearch: top n articles, a reference image, keywords and top tweet links. Elasticsearch because the queries are text-search style (e.g. 'cricket' returns the clusters for several different matches).
5. A news clustering service exposes an API over Elasticsearch.

**C. Path 2: what is trending (entities)**

1. A second consumer on the tweets Kafka drops low-quality and gameable tweets (plain replies, sensitive content, repeated tweets by one user, spam scripts) and writes clean tweets to another topic. Physically this can be one Kafka cluster with two topics.
2. Tag each clean tweet with domain and entity (domain: cricket; entity: a series or a person). Done with named entity recognition (NLP that spots places, people and so on) plus WordNet (a linked network of words) to map to real-world entities.
3. Aggregate counts per entity per time window in a key-value store.
4. A scorer and ranker continuously scores entities, merges duplicates (two spellings of one name) and ranks by popularity. The output is the candidate entities database.

**D. Serving**

- Reads must be cheap, so precompute. A periodic job (every 5 to 10 minutes) takes the top candidate entities, enriches each through the news clustering service (image, articles, keywords) and writes the finished trend data to a trends database. The trends API just reads that table. The write path is heavy and background; the read path is optimized.

**Exercise from the source:** draw the full diagram on paper; then pick a news clustering problem on Kaggle and solve it, since clustering is the new part here.

**Interview line:** "Tweets go through Kafka; one branch clusters news links into Elasticsearch, the other cleans tweets, tags entities with NER and counts them per time window; a scorer ranks candidates; a periodic job enriches the top ones and writes them to a precomputed trends table that the API reads."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| Why Kafka for input? | High write throughput and durability for 350,000 tweets per minute |
| Why Elasticsearch for clusters? | Search-style queries over cluster text, keywords and metadata |
| How are clusters ranked? | By recency as well as size |
| Why filter tweets before trend scoring? | To keep out spam and make it hard to game |
| How are entities extracted? | Named entity recognition with WordNet mapping |
| Why a precomputed trends table? | The read path stays fast; heavy work runs in the background |
| Why entities, not hashtags? | Many hashtags can refer to one entity, which can be merged and ranked as one |

## Notes

- **Source:** Arpit Bhayani, System Design for Beginners (lesson 31).
- **Updated:** 2026-12-21.

**Next: [URL shortener](./08-url-shortener.md)**, unique ids at scale.

---

[Up one level](./README.md) · [Home](../../README.md)
