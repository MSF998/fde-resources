# Vector search without an index: scanning quantized codes instead of building HNSW

**Source:** [Vector search without a vector index: quantized codecs in ClickHouse](https://clickhouse.com/blog/vector-search-without-a-vector-index-quantized-codecs-in-clickhouse), Shankar Iyer and Zheguang Zhao (ClickHouse), 17 December 2026. Found via The Daily Diff (tdd.cat), 2026-12-17.

**Read first:** [Retrieval at scale: exact search and why it breaks](./retrieval-at-scale.md#31-exact-search-knn-and-why-it-breaks), [ANN with IVF or HNSW](./retrieval-at-scale.md#32-fixing-too-slow-ann-with-ivf-or-hnsw), [product quantization](./retrieval-at-scale.md#33-fixing-too-big-product-quantization-pq)

HNSW gives the fastest single lookup, but its graph must be built and rebuilt as data is inserted and merged, and its random memory access misses the CPU cache often. ClickHouse's experimental **quantized codecs** take a different route: at insert time each embedding also gets a small code (52 bytes instead of 1,536), and a query scans the codes, keeps a shortlist and rescores it with the full vectors. There is no index to build. On their benchmarks HNSW stayed fastest per query, but the codecs were close to plain inserts in ingestion cost, much smaller on disk and 3.7x faster than an exact scan on 10 million vectors.

## 1. How it works

```mermaid
flowchart LR
    W[INSERT] --> V[Full vector to vec.bin]
    W --> Q[52-byte code to vec.quantized.bin]
    S[Query with SQL filters] --> F[Apply filters]
    F --> C[Scan codes, estimate distances, keep LIMIT x multiplier]
    C --> R[Read full vectors for the shortlist only, exact cosine]
    R --> T[Top k]
```

Two steps per query:

1. **Shortlist:** apply the SQL filters, scan the compact codes and estimate distances. With `LIMIT 10` and a fetch multiplier of 5, keep up to 50 candidates.
2. **Rescore:** read the full embeddings for those candidates only, compute exact cosine distance and return the top 10.

ClickHouse offers two options: `QBit`, where each query chooses how many bits to read, and the `Quantized` codec, where the encoding is fixed in the column definition. The article focuses on `Quantized`:

```sql
SET enable_quantized_codec = 1;
CREATE TABLE hackernews (
  id UInt32, title String, type LowCardinality(String), post_score Int32,
  vec Array(Float32) CODEC(Quantized('rabitq', 384))
) ENGINE = MergeTree ORDER BY id;
```

Queries are ordinary SQL with two settings:

```sql
SELECT id, title, cosineDistance(vec, reference_vec) AS distance
FROM hackernews ORDER BY distance LIMIT 10
SETTINGS vector_search_use_quantized_codes = 1,
         vector_search_index_fetch_multiplier = 5;
```

## 2. How RaBitQ fits 384 dimensions into 52 bytes

1. **Rotate** each vector with a random transform. Rotation keeps cosine distance the same but spreads values more evenly across coordinates, so the sign of each coordinate carries more information.
2. **Keep the sign bits:** one bit per coordinate (1 for non-negative, 0 for negative). 384 bits is 48 bytes.
3. **Add a 4-byte correction factor** per vector.
4. **Compare codes with bit counting** (popcount), which is much cheaper than multiplying floats dimension by dimension.

52 bytes is about one thirtieth of the 1,536-byte Float32 vector.

## 3. The numbers

Setup: AWS m6i.8xlarge (32 vCPUs, 128 GiB), ClickHouse 26.11, 300,000 Hacker News posts with 384-dimension all-MiniLM-L6-v2 embeddings. A second dataset is LAION with 10 million 768-dimension BFloat16 image vectors.

**Top 10, one reference post:**

| Method | Median | Recall@10 |
| --- | --- | --- |
| Exact scan | 314.9 ms | 10 of 10 |
| RaBitQ x5 | 52.0 ms | 10 of 10 |
| HNSW x1 | 9.5 ms | 10 of 10 |

**Top 100 (warm median):**

| Method | Hacker News 300k | LAION 10M |
| --- | --- | --- |
| Exact | 122.0 ms, 100% | 560.3 ms, 100% |
| RaBitQ x1 | 43.9 ms, 68% | 82.4 ms, 67.97% |
| RaBitQ x5 | 152.3 ms, 94.87% | 152.3 ms, 97.07% (3.7x faster than exact) |
| RaBitQ x20 | 159.6 ms, 99.93% | |
| HNSW x1 | 23.9 ms, 93.63% | |
| HNSW x10 with exact rescoring | 125.5 ms, 98.83% | |

**With a filter** (stories with at least 50 points, 2,531 posts pass): top 10 all reached full recall (exact 315.0 ms, RaBitQ 50.9 ms, HNSW 11.8 to 18.3 ms). At top 100, RaBitQ x5 kept 99.63% recall in 156.1 ms because it filters **before** scanning codes, while HNSW had to fetch 800 candidates and then filter: 501.2 ms for 97.1% recall.

**Storage after merging 300,000 posts:**

| Format | Part size | Extra structure |
| --- | --- | --- |
| Plain Float32 | 419.13 MB | none |
| RaBitQ codec | 480.99 MB | 15.60 MB of codes |
| Product quantization codec | 480.18 MB | 14.79 MB of codes |
| HNSW | 623.97 MB | 204.84 MB of index |

**Ingestion (median of three):**

| Operation | Plain | RaBitQ | Product | HNSW |
| --- | --- | --- | --- | --- |
| Insert 299,000 posts | 1.61 s | 2.32 s | 20.12 s | 23.56 s |
| Insert 1,000 more | 22.5 ms | 26.2 ms | 1.90 s | 36.4 ms |
| Merge two parts | 1.65 s | 2.04 s | 21.03 s | 23.54 s |

Product quantization is slow to ingest because it trains a codebook.

**During live ingestion** (12 batches of 1,000 posts): median query latency was 114.9 ms exact, 33.7 ms RaBitQ x5 and 10.1 ms HNSW during inserts, and 111.0, 31.1 and 15.1 ms during merges. Every method found the new post on the first check in 12 of 12 searches.

## 4. Choosing a codec

Hacker News, multiplier 5, top 100:

| Codec | Code per row | Median | Recall@100 |
| --- | --- | --- | --- |
| RaBitQ | 52 B | 152.3 ms | 94.87% |
| TurboQuant | 100 B | 159.0 ms | 97.90% |
| int8 | 388 B | 182.7 ms | 97.93% |
| Product | 48 B | 158.2 ms | 97.37% |
| Prefix int8 (96 dims) | 100 B | 156.2 ms | 81.53% |

On LAION, recall was 97.07% for RaBitQ, 98.00% for TurboQuant, 100% for int8 and 99.67% for Product, at 152.3, 209.3, 604.7 and 249.3 ms.

The authors' advice:

1. Start with `rabitq` and a fetch multiplier of 5.
2. Tune the multiplier against your recall target, with the filters you expect in production.
3. If the shortlist is too expensive, try a longer code (`turboquant` at 100 bytes or `int8` at 388).
4. Try `prefix` only for Matryoshka-trained embeddings, and confirm a short prefix is enough.
5. Use `product` only when its gain is proven, given its training cost on every insert and merge.
6. Use a quantized scan when data arrives continuously and the targets are met. Use HNSW when query latency matters most and data changes less often.

## 5. Limitations

- Recall depends on the multiplier: 68% at x1 for top 100.
- At small scale an exact scan can win: 122 ms against 152 ms for top 100 on 300,000 posts.
- HNSW is still about 5x faster for a single top-10 lookup.
- The codecs are experimental and need the `enable_quantized_codec` setting.
- One hardware setup and two datasets, run by the vendor.

## What this means for an FDE

1. **Ask how often the data changes before choosing an index.** For a log, ticket or event stream that is inserted constantly, index maintenance can cost more than the queries. A code scan keeps ingestion close to plain inserts.
2. **Consider the client's analytics database first.** If they already run ClickHouse, vector search can sit next to the SQL filters on the same table, with no extra system.
3. **Filters change the winner.** Filter-first code scans kept recall at a selective filter where HNSW had to overfetch 800 candidates.
4. **Tune the multiplier on the golden set** at the k you actually use. x1 is too low, and x5 to x20 is where recall reaches 95 to 99.9% here.
5. **Do not assume an index beats a scan.** At 300,000 rows the exact scan was faster than the codec for top 100. Measure at the client's size.

**Interview line:** "HNSW wins on single-query latency, but it costs storage and rebuild time on every insert and merge. For data that streams in all day, I would scan 52-byte RaBitQ codes with SQL filters applied first and rescore a shortlist, then tune the multiplier on recall."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is a quantized codec here? | A compact code stored next to each embedding at insert time, scanned at query time instead of an index |
| How does RaBitQ make 52 bytes from 384 floats? | Random rotation, one sign bit per dimension (48 bytes) and a 4-byte correction factor |
| What is the fetch multiplier? | How many candidates to shortlist per result: LIMIT 10 with x5 rescores 50 |
| When does HNSW win? | Lowest query latency (9.5 ms against 52 ms for top 10) when data changes rarely |
| When does the codec win? | Continuous ingestion (2.32 s insert against 23.56 s for HNSW) and selective filters |
| Why avoid product quantization here? | Codebook training made inserts and merges about 10x slower than RaBitQ |

## Sources and changes

- **From the article:** everything above unless marked.
- **Added by me:** the mermaid diagram, the table layouts, the explanation of why HNSW was slower with the filter (filter after fetching versus filter before scanning, inferred from the "HNSW x800 then filter" setup), the links to existing notes and the "What this means for an FDE" section. The search SQL is shortened: the article defines `reference_vec` from an existing post in a `WITH` clause.

---

[RAG](./README.md) · [Home](../../README.md)
