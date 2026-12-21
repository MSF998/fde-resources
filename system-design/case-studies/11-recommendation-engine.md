# Case study: Recommendation engine

**You are here:** case study 11 of 12 in the [system design path](../README.md#the-path). Before: [Fraud detection](./10-fraud-detection.md). Next: [Web crawler](./12-web-crawler.md).

**Diagram: Recommendation engine**

```mermaid
flowchart LR
    Src[(Orders, products, users)] --> Sp[Spark jobs]
    Sp --> S3[(S3)]
    S3 --> ML[Cluster items and users]
    ML --> G[(Graph database)]
    ML --> Gen[Generator]
    G --> Gen
    Gen --> Rec[(Per user list)]
    API[Recommendation API] --> Rec
    API -->|list used up| Gen
```

**Reuse:** precompute what is too slow to compute on request.

**Start naive:** recommend the most popular items to everyone. Simple, but not personal (it may suggest something already bought or far outside the user's price range). Personalization needs ML.

**Two ideas, and a good feed blends both**

- Content filtering (exploitation): show items similar to what the user already consumed (more books like Atomic Habits, songs like the one playing). Works well in niche use cases.
- Collaborative filtering (exploration): show what similar users liked, even if unlike anything the user has consumed. This is how new things (shows, books, products) get discovered. The ratio of exploration to exploitation depends on the product.

**Content filtering pipeline**

1. Spark jobs read the product and order databases, filter out poor items (e.g. rating below 3) and write to S3. Everything lands in one place on S3.
2. A clustering job (Spark plus MLlib; K-means or similar) groups products by features (title, description, type tokens).
3. Serve: given a product, find its cluster (the model is loaded from S3 by the recommendation service) and pick items from it, optionally dropping what the user already bought. Alternatively precompute similar items.

- Similarity: represent each item as a vector in n-dimensional space (one dimension per feature, e.g. word tokens). Cosine similarity is the cosine of the angle between two vectors: near 1 for close items, near 0 for unrelated ones. Euclidean distance is another common measure. More dimensions are not always better; dimensionality reduction is used.

**Collaborative filtering pipeline**

1. Cluster users instead of items: from order history, browsing history and user data on S3. Two users are similar if they buy or browse similar things, in some aspect (user clusters overlap: a person can sit in a books cluster with one user and an electronics cluster with another).
2. Load the user clusters and the orders into a graph database (Neo4j, Dgraph). The question 'items bought by users similar to me that I haven't bought' is a classic graph query (find the missing edge); graph databases are built for this and are a practical use of them, though usually overkill elsewhere.
3. Pick candidates: a cluster can have thousands of users, so choose a few at random, or the top most similar by score (using the similarity score), or the whole cluster if it is small.
4. Rank: for each candidate item predict the rating or likelihood this user would give it (for example a weighted average of similar users' ratings), sort in descending order.

**Serving**

- Recommendations are expensive to compute, so a recommendation generator runs continuously (reading from the graph database) and writes a precomputed list per user into a key-value recommendation database. The recommendation API just reads it, so the home page shows 10 instantly.
- When the list is exhausted, the front end sends an event (Kafka) that makes the generator produce more asynchronously.

**Exercise from the source:** draw the whole architecture on paper; learn clustering (solve a Kaggle clustering problem) and collaborative filtering (a Kaggle problem); set up Neo4j locally with random users and orders and write the query 'items I haven't bought but my similar users have'.

**Interview line:** "I blend content filtering (clustered items) with collaborative filtering (clustered users plus a graph query for what similar users bought that I haven't). Spark and MLlib build the clusters from data on S3; a generator precomputes ranked recommendations per user into a key-value store, so serving is a lookup."

**Quick Q&A**

| Question | Answer |
| --- | --- |
| Exploitation vs exploration? | Show more of what the user likes vs surface something new |
| Content vs collaborative filtering? | Similar items vs what similar users liked |
| What is cosine similarity? | Cosine of the angle between two feature vectors; closer to 1 means more similar |
| Why a graph database? | Easy to ask 'what did similar users buy that I didn't' |
| How to choose among many similar users? | Random sample, top similar by score, or all if few |
| How to rank candidates? | Predict the user's rating for each and sort descending |
| Why precompute recommendations? | On-the-fly computation is too expensive and slow |
| When are more generated? | When the front end signals the list is exhausted |

## Notes

- **Source:** Arpit Bhayani, System Design for Beginners (lesson 35).
- **Updated:** 2026-12-21.

**Next: [Web crawler](./12-web-crawler.md)**, everything together.

---

[Up one level](./README.md) · [Home](../../README.md)
