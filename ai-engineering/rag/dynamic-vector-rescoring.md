# Dynamic vector rescoring: rescoring only the candidates that could still win

**Source:** [Dynamically allocating vector search compute for 4x lower disk I/O](https://turbopuffer.com/blog/dynamic-vector-rescoring), Ben Trent (turbopuffer), 15 December 2026. Found via The Daily Diff (tdd.cat), 2026-12-15.

**Read first:** [Retrieval at scale: product quantization and re-scoring](./retrieval-at-scale.md#33-fixing-too-big-product-quantization-pq), [ANN with IVF or HNSW](./retrieval-at-scale.md#32-fixing-too-slow-ann-with-ivf-or-hnsw)

Compressing vectors lets an index fit in fast memory, but compressed distances are only estimates. So a vector database fetches extra candidates and **rescores** them with the full-precision vectors, which often sit on disk. Most systems rescore a fixed number, such as 10 times k. turbopuffer's post shows that the right number varies by a factor of almost 80 between datasets and by 8 between queries, and replaces the fixed rule with one based on **error bounds**. The result in production: recall stays above 90%, disk I/O falls by up to 4x and end-to-end latency by up to 30%.

## 1. Why vectors get quantized

- A 1024-dimension float32 vector is 4 KB. The post calls that roughly 32 times larger than the information it carries.
- Scoring raw vectors is limited by memory bandwidth. Data that sits higher in the storage hierarchy (registers, cache, DRAM, then NVMe, then object storage) gets about two orders of magnitude more bandwidth.
- **Binary quantization** stores each dimension as one bit, shrinking a vector by up to 32x, so much more of the index stays in fast tiers. The post links this to more than 1,000 QPS on indexes of over 100 billion vectors at 200 ms p99.

turbopuffer's index is a clustered ANN index based on SPFresh: vectors are grouped into clusters under a tree of centroids, clusters are stored contiguously because object storage has high read latency, and hot data is warmed into NVMe and memory caches.

## 2. The cost of being approximate

Quantized distances are approximations, so the system must **overfetch** quantized candidates and then rescore them with full-precision vectors to get the true top k. Rescoring is often the most expensive step.

**Example from the post:** 50M vectors on a 64 GB machine with 32 GB of cache. The quantized index (under 20 GB) fits in memory. The full vectors (over 200 GB) stay on SSD, so **every rescored vector is a 4 KB disk read**.

## 3. How many candidates does a query need?

Vectors rescored to reach 90% recall at top_k = 10, on average:

| Dataset | Vectors rescored |
| --- | --- |
| MSMarco, 50M text vectors ("easy") | about 37 |
| LAION, 1M image vectors with text queries ("hard") | about 2,843, roughly 77x more |

Within MSMarco alone, it varies by query:

| Query percentile | Vectors rescored |
| --- | --- |
| p01 | 12 |
| p50 | 24 |
| p99 | 97 |

**The naive rule** is to rescore k times c. With c = 10 (100 vectors) the p99 query reaches 90% recall, but the median query rescores at least 4x more than it needs. Any fixed c is either too low for hard queries or wasteful for easy ones.

## 4. Dynamic rescoring with error bounds

turbopuffer uses **RaBitQ**, a binary quantization method with theoretical error bounds. At write time it stores a little extra information per vector. At query time that information gives each candidate an estimated distance **and a bound**, so each candidate has a best-case and a worst-case distance.

```mermaid
flowchart TD
    A[Quantized candidates, each with best-case and worst-case distance] --> B[Sort by worst case, take the top k]
    B --> C[Global worst case = largest worst-case distance among those k]
    C --> D{Best case of this candidate at or below the global worst case?}
    D -->|Yes: it could still be in the top k| E[Fetch full vector and rescore]
    D -->|No: it cannot beat the current top k| F[Skip]
    E --> G[Tighten the bound as exact scores arrive, prune more]
```

1. Sort the candidates by worst-case distance and take the top k.
2. The largest worst-case distance among those k is the **global worst case**. At least k candidates are guaranteed (with high confidence) to be at least that close.
3. Rescore only candidates whose **best case** is at or below the global worst case. Any other candidate cannot make the top k, so it is skipped.
4. As exact scores come in, keep pruning, in the same spirit as the MAXSCORE approach turbopuffer uses in its full-text search.

An easy query has tight bounds and few overlapping candidates, so it rescores little. A hard query rescores more. The compute follows the difficulty of each query.

## 5. Results in production

| Where | Result |
| --- | --- |
| Whole platform | Cluster-average disk I/O from about 1.25 GB/s to about 300 MB/s |
| About 20 pinned namespaces in `gcp-us-central1` | p50 latency down almost 30%, even with memory headroom |
| A 750-node customer cluster | Disk I/O pressure down more than 4x |

The gain comes mostly from fewer disk reads, which also leaves more cache for the quantized index. For **pinned namespaces** (reserved compute and NVMe cache for one customer), wasted rescoring uses up cache and I/O and can force extra replicas, so the saving also means a node serves more queries before scaling.

## 6. Limitations

The post has no limitations section. From what it says:

- The bounds hold "with a high degree of confidence", not with certainty.
- The recall target in the benchmarks is 90%, and only two datasets are shown.
- Hard datasets still need far more rescoring (LAION). The method removes waste, not difficulty.
- The "up to" figures come from specific setups (pinned namespaces, one region, one large cluster).
- No RaBitQ parameters, confidence level or per-vector storage overhead are given.

## What this means for an FDE

1. **Know where the full vectors live.** If the quantized index is in memory and full vectors are on SSD or object storage, rescoring is your latency and I/O budget. Ask the vendor or check the config.
2. **Measure rescoring depth per query, not per dataset.** A fixed multiplier tuned on the median under-serves the tail. If the store exposes an oversampling or rescore setting, tune it on p99 recall from your golden set.
3. **Test on the client's real modality.** Text-to-text search can be easy. Cross-modal search (text queries over images) needed about 77x more rescoring in this post.
4. **Use a 90% recall target as a starting point, not a given.** The numbers here are all at 90%. A compliance search may need more, which raises cost.
5. **Watch disk I/O as a cost signal.** Wasted rescoring shows up as I/O and extra replicas before it shows up as recall.

**Interview line:** "Quantization makes the index fit in memory, but you pay it back when you rescore with full vectors from disk. A fixed 10 times k overspends on easy queries, so I prefer error-bound methods like RaBitQ that only rescore candidates that could still reach the top k."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Why rescore at all? | Quantized distances are estimates, so the true top k needs full-precision vectors |
| Why is rescoring expensive? | Full vectors often live on SSD, so each rescored vector is a 4 KB disk read |
| What is wrong with rescoring 10 times k? | Queries differ: MSMarco needs 12 at p01 and 97 at p99, so a fixed rule wastes or misses |
| How does RaBitQ help? | It gives each candidate a best-case and worst-case distance, so candidates that cannot reach the top k are skipped |
| What did it save in production? | Disk I/O from about 1.25 GB/s to 300 MB/s, more than 4x less on a 750-node cluster, and about 30% lower p50 latency on pinned namespaces |

## Sources and changes

- **From the article:** everything above unless marked.
- **Added by me:** the mermaid diagram, the sentences explaining what the global worst case guarantees, why skipped candidates cannot win and why easy queries rescore less, the table layouts, the links to existing notes and the "What this means for an FDE" section.

---

[RAG](./README.md) · [Home](../../README.md)
