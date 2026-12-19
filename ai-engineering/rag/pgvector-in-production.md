# pgvector in production: index choice, model lock-in, thresholds and silent decay

**Source:** [pgvector in Production: What Nobody Tells You](https://xahidex.com/blog/pgvector-in-production), Jahidul Islam (xahidex.com), 12 August 2026. Found via The Daily Diff (tdd.cat), 2026-12-18.

**Read first:** [Retrieval at scale: ANN with IVF or HNSW](./retrieval-at-scale.md#32-fixing-too-slow-ann-with-ivf-or-hnsw), [Two-stage search and re-ranking](./retrieval.md#42-two-stage-search-and-re-ranking), [Chunking and ingestion: metadata](./chunking-and-ingestion.md#4-metadata)

pgvector puts vector search inside Postgres, so a RAG system can live in the database the client already runs. The article collects lessons from running it in production on several projects, including a RAG assistant on the author's own site. The main finding: the hard parts are not the first query. They are index choice, being locked to one embedding model, picking a similarity threshold, multi-tenant security on Supabase, and recall that decays without throwing a single error.

## 1. The index decision

pgvector has two index types. The theory is in [retrieval at scale](./retrieval-at-scale.md#32-fixing-too-slow-ann-with-ivf-or-hnsw). The article adds the operational detail.

| | IVFFlat | HNSW |
| --- | --- | --- |
| How it works | k-means clusters, centroids fixed at build time | Multi-layer proximity graph |
| Build settings | `lists` (start near the square root of the row count, so about 1000 lists for 1 million rows) | `m = 16`, `ef_construction = 128` (changing them needs a rebuild) |
| Query setting | `SET LOCAL ivfflat.probes = 10;` | `SET LOCAL hnsw.ef_search = 100;` |
| Weak spot | Bulk inserts after the build silently lower recall, because the centroids no longer fit the data. `REINDEX` after big imports | Handles live inserts better. Deletes and updates still leave dead entries (see section 6) |

The author now uses HNSW by default.

```sql
CREATE INDEX ON document_chunks
  USING hnsw (embedding vector_cosine_ops)
  WITH (m = 16, ef_construction = 128);
```

The article's decision table:

| Situation | Choice |
| --- | --- |
| Mostly reads, rare updates | IVFFlat or HNSW |
| Frequent inserts or updates | HNSW |
| Dataset under 50k vectors | No index (sequential scan is competitive) |
| Need 100% recall within a bounded partition | No index (parallel sequential scan) |

The last two rows are worth remembering: an index is a trade of recall for speed, and below about 50k vectors you may not need to make that trade at all.

## 2. Embedding model lock-in

The embedding dimension is fixed in three places: the column type (`vector(1536)`), the index, and every stored row. Changing model usually means a new column, re-embedding the whole corpus, rebuilding the index and changing the queries.

- Never mix embeddings from two models in one index, even when the dimensions match. Each model has its own vector space, so distances between them mean nothing.
- **Mitigation:** store a `model_id` on every chunk from day one. Two models can then run side by side during a gradual cutover. It costs storage.
- Models named in the article: `text-embedding-3-small` (1536 dimensions) and `text-embedding-3-large` (3072).

## 3. Similarity thresholds have to be calibrated

The `<=>` operator returns cosine **distance**, from 0 to 2. The author converts it with `similarity = 1 - distance`.

- A 0.75 threshold taken from tutorials returned tangential results.
- Raising it to 0.85 improved precision but gave **empty results** for niche queries.
- There is no universal cutoff. Log the scores next to user feedback (clicks, thumbs up, ignored results) and calibrate on a few hundred real interactions.

The author retrieves 8 to 12 candidates and re-ranks them lightly before generation.

## 4. Two-pass retrieval

```mermaid
flowchart LR
    Q[Query embedding] --> P1[Pass 1: pgvector, threshold 0.70, 25 candidates]
    P1 --> P2[Pass 2: re-rank with a cross-encoder, keyword overlap or a small LLM call]
    P2 --> P3[Pass 3: top 8 to the LLM]
```

The first pass casts a wide net with a low threshold. The second pass orders the candidates more carefully. The author's point is that **the two-pass structure matters more than which re-ranker you use**. This is the same idea as [two-stage search](./retrieval.md#42-two-stage-search-and-re-ranking), with concrete numbers.

## 5. Supabase specifics

- **Row level security (RLS) and functions.** An RPC function marked `SECURITY DEFINER` runs with the owner's rights and **bypasses RLS**. In a multi-tenant app that can return another tenant's chunks. `SECURITY INVOKER` respects RLS. Check every function copied from a tutorial.
- **Connection pooling.** Supavisor in transaction mode suits short queries. Long bulk embedding jobs (the example is 10,000 rows) should use the direct connection on port 5432. Production queries use the pooled port, 6543.
- **The production `match_documents` function** takes `query_embedding`, `match_threshold` (default 0.78), `match_count` (default 10) and an optional `filter_source`. It returns chunk ID, document ID, content, similarity and metadata, and is marked `STABLE` and `SECURITY INVOKER`.

## 6. Schema

Two tables:

| Table | Columns that matter |
| --- | --- |
| `documents` | `source`, `external_id`, `title`, `metadata` (JSONB), timestamps |
| `document_chunks` | `chunk_index`, `content`, `token_count` (for context budgeting), `embedding vector(1536) NOT NULL`, `model_id`, and `UNIQUE (document_id, chunk_index)` |

Indexes: HNSW on `embedding` with `vector_cosine_ops`, plus B-tree indexes on `document_id` and `source` for filters.

## 7. Observability: recall decays silently

Recall loss throws no error, so monitoring matters more than error handling.

| Signal | What it tells you | Fix |
| --- | --- | --- |
| Index cache hit ratio (from `pg_statio_user_indexes`, for embedding indexes) | Healthy is above 95%. Lower means the index does not fit in shared buffers | A larger instance, or quantization (mentioned only briefly) |
| Rate of empty results after the threshold | A sudden rise points to a model change, content drift or an index that needs a rebuild | Investigate, recalibrate, rebuild |
| Bloat in the HNSW graph | Deletes and updates leave dead entries, recall degrades over time | `REINDEX INDEX CONCURRENTLY document_chunks_embedding_idx;` in a low-traffic window, outside a transaction |

## 8. When not to use pgvector

The author names three cases:

1. Hundreds of millions of vectors with sub-10 ms latency targets. A dedicated system such as Qdrant or Weaviate may fit better.
2. Multi-region active-active deployments with per-tenant isolation, which fit Postgres replication poorly.
3. Products whose core is the embedding pipeline itself.

For a website RAG assistant, in-app semantic search or internal document retrieval, the author considers pgvector the right choice.

**Limits of the article:** it gives no benchmark data, latency or memory figures beyond the cache hit threshold, and does not cover pgvector's iterative index scans or its quantization options.

## What this means for an FDE

1. **Start in the client's Postgres.** If the corpus is internal documents or app search, pgvector avoids a new system to secure and run. Name the three exit conditions above in the design doc so the client knows when to move.
2. **Skip the index for small corpora.** Under about 50k vectors, measure a sequential scan first. Exact results remove a whole class of recall bugs.
3. **Add `model_id` in the first migration.** It is cheap on day one and expensive after the client asks for a better model.
4. **Never ship a tutorial threshold.** Log similarity scores with feedback from the pilot and pick the threshold from that data. Track the empty-result rate per day.
5. **Audit every `SECURITY DEFINER` function** before a multi-tenant go-live. A cross-tenant leak is the fastest way to lose a client.
6. **Put index health on the dashboard:** cache hit ratio, empty-result rate and a scheduled `REINDEX CONCURRENTLY` after bulk imports or heavy deletes.

**Interview line:** "I default to pgvector with HNSW when the client already runs Postgres, version the embedding model in the schema, calibrate the threshold on real feedback, and monitor recall signals, because index decay never raises an error."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| IVFFlat or HNSW for a corpus with frequent writes? | HNSW. IVFFlat centroids are fixed at build time, so new data lowers recall until a `REINDEX` |
| When is no index the right answer? | Under about 50k vectors, or when you need 100% recall inside a bounded partition |
| Why store `model_id` on each chunk? | Vectors from different models are not comparable. The column lets two models run side by side during a migration |
| What is wrong with a 0.75 threshold? | Nothing universal: it was too loose for the author, and 0.85 gave empty results. Calibrate on real queries and feedback |
| How can a Supabase RAG app leak across tenants? | A `SECURITY DEFINER` search function bypasses row level security. Use `SECURITY INVOKER` |
| How do you notice recall decay? | Index cache hit ratio under 95%, a rising empty-result rate and bloat after deletes. No error is raised |

## Sources and changes

- **From the article:** everything above unless marked.
- **Added by me:** the comparison table layout in section 1, the `CREATE INDEX` statement assembled from the article's quoted lines, the mermaid diagram, the links to existing notes, and the "What this means for an FDE" section.

---

[RAG](./README.md) · [Home](../../README.md)
