# RAG revision sheet

**You are here:** stage 1 of 9 in the [RAG flow](./README.md#the-flow), a revision aid. Learn from the notes first: [foundations](./notes.md), [when to use RAG](./when-to-use-rag.md), [chunking](./chunking-and-ingestion.md), [retrieval](./retrieval.md), [at scale](./retrieval-at-scale.md), [taxonomy](./taxonomy.md), [GraphRAG](./graphrag.md).

From [my RAG notes](./notes.md) and [cohort session 2](./applied-ai-02-tool-use-and-rag.md). Read the key ideas, then answer each question before opening it.

## Key ideas

**The pipeline**
1. **Ingest (offline):** parse, chunk, embed, store text, vectors and metadata.
2. **Retrieve:** embed the query, filter on permissions and metadata, search for top-k, re-rank.
3. **Augment:** put the best chunks in the prompt and tell the model to answer only from them.
4. **Generate:** answer, ideally with citations.

Most quality problems come from retrieval, not the LLM.

**Chunking** (not too small, not too large; overlap the chunks)

| Strategy | How it splits |
| --- | --- |
| Page | One page, one chunk |
| Delimiter | On a chosen delimiter |
| Recursive character | Tries separators in order: paragraph, line, space, character |
| Proposition | Into self-contained statements |

**Search**
- **Semantic:** matches meaning, misses codes and proprietary terms.
- **Keyword (BM25):** matches exact terms, misses paraphrases.
- **Hybrid:** run both and merge with reciprocal rank fusion, the sum of 1 / (k + rank), with k around 60.
- **Re-ranking:** bi-encoder for recall first, then cross-encoder for precision on a short list.

**Order of the read path:** permissions and metadata filter, hybrid search, RRF, cross-encoder, LLM.

**Types of RAG**

| Type | Idea |
| --- | --- |
| Self RAG | The model decides whether to retrieve, then checks relevance, support and usefulness |
| Corrective RAG | Checks whether what was retrieved is useful before using it |
| Hybrid RAG | Picks the method: none, keyword, semantic or grep |
| Graph RAG | Retrieves over a knowledge graph (for example Neo4j). See [GraphRAG](./graphrag.md) |

**Extras**
- **HyDE:** write a hypothetical answer and search with that.
- **Semantic caching:** reuse the answer to a similar query. Only for stable, repetitive content.

## Test yourself

<details><summary>Why chunk documents at all?</summary>

One vector for a whole document loses detail, so chunking keeps vector quality and avoids losing information.
</details>

<details><summary>Why must queries and documents use the same embedding model?</summary>

Each model has its own vector space, so similarity between vectors from different models means nothing.
</details>

<details><summary>What does cosine similarity measure?</summary>

The angle between two vectors. A small angle means they are close in meaning.
</details>

<details><summary>What is context rot?</summary>

With very many tokens, the model no longer attends well to all of them.
</details>

<details><summary>Why is vector search alone not enough?</summary>

It misses exact tokens such as error codes. Keyword search finds them.
</details>

<details><summary>How does reciprocal rank fusion work?</summary>

Each document scores the sum of 1 / (k + rank) over the lists it appears in. Documents high in both lists win.
</details>

<details><summary>Bi-encoder or cross-encoder?</summary>

A bi-encoder embeds query and document separately: fast, used first for recall. A cross-encoder scores them together: slower and more precise, used on a short list.
</details>

<details><summary>Where does access control go?</summary>

Before search, as a hard filter on metadata. Filtering afterwards can return nothing or leak documents into the context.
</details>

<details><summary>What problem does metadata filtering solve?</summary>

It stops the model answering from the wrong document, such as the wrong quarter's report, and saves tokens.
</details>

<details><summary>When would you use HyDE?</summary>

When queries and documents use different vocabulary.
</details>

<details><summary>When is semantic caching a bad idea?</summary>

When answers change often or differ per user, or the similarity threshold has not been tuned.
</details>

<details><summary>Self RAG and corrective RAG: what does each check?</summary>

Self RAG checks whether to retrieve at all and judges the answer after generation. Corrective RAG judges the retrieved documents before generation.
</details>

<details><summary>How do you keep an index in sync with changing documents?</summary>

Send change events to a queue, re-ingest the whole document, mark it live only when every store succeeds, and use retries with a dead-letter queue.
</details>

<details><summary>What dominates storage in a large RAG system?</summary>

Vectors: chunks × dimensions × bytes, plus overhead. About 700 GB of RAM for 10 million small documents.
</details>

---

[RAG](./README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
