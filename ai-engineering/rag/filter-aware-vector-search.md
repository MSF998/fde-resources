# Filter-aware vector search: applying the WHERE clause inside the index

**Source:** [Text, Filters, and Now Vectors in One Postgres Index](https://www.paradedb.com/blog/filter-aware-vector-search), Ming Ying, Ruchir Raj and Walter Woodall (ParadeDB), 19 November 2026. Found via The Daily Diff (tdd.cat), 2026-12-13.

**Read first:** [Retrieval at scale: pre-filter](./retrieval-at-scale.md#2-pre-filter), [ANN with IVF or HNSW](./retrieval-at-scale.md#32-fixing-too-slow-ann-with-ivf-or-hnsw), [product quantization](./retrieval-at-scale.md#33-fixing-too-big-product-quantization-pq)

Real RAG queries almost always carry a filter: this tenant, this author, after this date. Most Postgres vector extensions find vector candidates first and apply the filter afterwards, so a selective filter throws most of the work away, and can also lose recall. ParadeDB's post announces native vector search (version 0.28.0 and later) that stores vectors and filter fields in **one index** and checks the filter before any vector is scored. This is a vendor post, so read the benchmark numbers as the vendor's claims, with the caveats they give themselves.

## 1. The problem: post-filtering wastes work

The post names three pains of heavy pgvector users in production:

| Pain | What happens |
| --- | --- |
| Filtering | Complex `WHERE` clauses slow queries sharply or reduce recall |
| Memory | Large datasets need more memory to build and to search |
| Continuous updates | Heavy writes add maintenance to keep recall and speed |

On filtering, the post says pgvector and other extensions apply filters **after** vector candidates are found. With a filter that keeps 1% of rows (**selectivity** of 1%), only about 1 in 100 scored vectors ends up in the result. The other 99 were scored for nothing. At very selective filters (0.01% or less) the index may not find enough matching neighbours at all, which is where recall drops.

## 2. The mechanism: a bitset checked before scoring

```mermaid
flowchart LR
    F[WHERE clause] --> B[Evaluate filter into a bitset of matching IDs]
    Q[Query vector] --> C[Pick promising clusters]
    C --> S[Scan quantized vectors in those clusters]
    B --> S
    S -->|ID not in bitset: skip, cheap| X[Dropped]
    S -->|ID in bitset| R[Score survivors at full precision]
    R --> T[Top k]
```

1. The filters are evaluated first into a **bitset** of document IDs that match.
2. During the vector search, each candidate's ID is checked against the bitset **before** its vector is loaded or scored.
3. A candidate that fails costs only a bitset lookup.

This works because the vectors and the filter fields live in the same index:

```sql
CREATE INDEX hn_search_idx ON hn_items
USING paradedb (
  id,
  title,
  ("by"::pdb.literal),
  time,
  emb pdb.vector_cosine_ops
);
```

Queries stay plain SQL:

```sql
SELECT id FROM hn_items
WHERE "by" = 'rossdavidh'
ORDER BY emb <=> '[...]'::pdb.vector(1536)
LIMIT 10;
```

The examples use ParadeDB's `pdb.vector` type. The post says it can also index existing pgvector `vector` columns.

## 3. The index underneath: clusters, not a graph

The authors chose a **cluster-based** index over HNSW, inspired by the SPANN and Quake papers, because it is friendlier to disk. HNSW follows scattered graph links, so each hop can be a random disk read when the data is not cached. The post says this is why pgvector users often have to size memory to the whole index. A cluster stores its vectors next to each other, so scanning it is a sequential read.

Search runs in three stages:

| Stage | What happens |
| --- | --- |
| 1. Find promising clusters | Vectors sit under centroids, and centroids are grouped into a hierarchy of clusters over clusters (from Quake), so the top list stays small as data grows |
| 2. Scan clusters and eliminate | Each cluster holds quantized vectors: two layers of 1-bit quantization (the residual from the centroid, then the error of that first layer). Vectors near two clusters are copied into both (from SPANN), which helps recall. **The filter bitset is applied here** |
| 3. Score survivors at full precision | Only the remaining candidates are ranked with full vectors. On 113M MS MARCO vectors, a few hundred reach this step |

**Building the index** needs k-means. ParadeDB uses a streaming k-means that reads vectors in batches instead of holding the training set in memory: an open-source Rust port of SuperKMeans (from CWI) with streaming, cluster balancing and boundary replication added.

## 4. The vendor's numbers

All runs on 8 CPUs and 32 GB RAM in Docker unless noted, top-10 results.

**Filtered search, 28M Hacker News rows:**

| Filter selectivity | Result |
| --- | --- |
| 0.01% text filter | ParadeDB 90.32 QPS at 100% recall. Turbopuffer 23.28 QPS at 99.1%. VectorChord 0.12 QPS at 99.2%. pg_vectorsearch about 0.01 QPS (estimated) at 78% recall, missing the target |
| 0.01% and 0.001% | ParadeDB 3.9x and 5.6x Turbopuffer's throughput, at 100% measured recall |
| Six filters from 10% to 0.001%, three recall targets (18 cases) | ParadeDB reached all 18, VectorChord 16, pg_vectorsearch 3 (best recall on the 0.001% filter: 16.4%) |

**Cohere 10M:** with 1% and 10% filters, filtered queries were about as fast as unfiltered ones at a given recall target. The post says a 1% filter cut VectorChord's throughput by 70x and pg_vectorsearch's by an estimated 92x at a 95% recall target.

**Unfiltered, 113M MS MARCO:** 1.7x Turbopuffer's throughput (95.2% against 94% recall), and 2.0x to 9.5x VectorChord's.

**Index build, 113M vectors, 8 GB `maintenance_work_mem`:** the raw embeddings are about 430 GB. Only ParadeDB built it at default settings. The others ran out of memory (VectorChord needed a lower k-means sampling rate, which the authors say lowers index quality). Build times in minutes: ParadeDB 145.4, pg_vectorsearch 181.6, Turbopuffer 298.3 (including data loading and network), VectorChord 554.1. `shared_buffers` was set to 8 GB so most of the index could not simply sit in cache.

**Caveats the authors state themselves:**
- The comparison with Turbopuffer is not apples to apples: different hardware, network latency in Turbopuffer's cloud, and only ParadeDB has a query-time recall setting. They explicitly do not claim to be faster than Turbopuffer.
- Where a recall target was missed, QPS was estimated from the average query time at the highest recall reached.
- Some VectorChord runs used 64 CPUs, and VectorChord's filtered runs used whichever prefilter mode was faster.

## 5. Limitations

- Vector search is described as ready for **mostly static** data: build the index after loading, add new data rarely. Continuous updates are still in development (planned with SPFresh for cluster rebalancing).
- The post does not discuss pgvector's iterative scans, so it does not compare against the best pgvector configuration for filters.
- Benchmarks are the vendor's own.

## What this means for an FDE

1. **Measure filter selectivity first.** Before choosing a vector store, list the client's typical filters and what share of rows each keeps. Under about 1% is where post-filtering engines struggle.
2. **Test filtered recall, not just unfiltered speed.** Put the real filters in the eval set. A store that looks fast unfiltered can lose most of its recall at 0.01% selectivity.
3. **Ask how the store applies filters:** before scoring (bitset or similar), during search, or after. The answer predicts both latency and recall under filters.
4. **Prefer one index for text, filters and vectors** when hybrid search with filters is the main workload, since it removes a join between systems. Check the write pattern first: this engine is for mostly static data today.
5. **Read vendor benchmarks for their caveats.** Here the authors list several themselves. Re-run on the client's data and hardware before quoting numbers.

**Interview line:** "Post-filtering scores vectors that the WHERE clause will throw away, so at 1% selectivity most of the work is wasted and at very low selectivity recall collapses. I check how the store applies filters and test recall with the client's real filters before choosing it."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is filter selectivity? | The share of rows the filter keeps. 0.01% means 1 row in 10,000 |
| Why is post-filtering slow at 1% selectivity? | About 99 of every 100 scored vectors are discarded afterwards |
| How does ParadeDB avoid that? | It turns the filter into a bitset of IDs and checks each candidate's ID before loading or scoring its vector |
| Why a cluster index instead of HNSW? | Clusters are stored contiguously, so reads from disk are sequential. HNSW hops are random reads when not cached |
| What is the main limitation? | It is ready for mostly static data. Continuous updates are still in development |

## Sources and changes

- **From the article:** everything above unless marked.
- **Added by me:** the mermaid diagram, the table layouts, the remark on why recall drops at very low selectivity, the links to existing notes and the "What this means for an FDE" section. The page also offers "Open in ChatGPT / Claude / Perplexity" links. These are reader features, not part of the content, and were ignored.

---

[RAG](./README.md) · [Home](../../README.md)
