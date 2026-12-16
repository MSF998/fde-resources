# RAG

Retrieval-augmented generation: answering from your own data.

## The flow

Read in this order. Each note builds on the one before it.

```mermaid
flowchart TD
    A["1. Foundations: what RAG is and why"] --> B["2. Build the index: chunking and ingestion"]
    B --> C["3. Find the right chunks: retrieval"]
    C --> D["4. Run it at scale: filtering, latency, caching, permissions"]
    C --> E["5. When relationships matter: GraphRAG"]
    D --> F["6. Measure it: evals"]
    E --> F
    F --> G["7. Run it managed: Bedrock knowledge bases"]
```

| Stage | Open | What it covers |
| --- | --- | --- |
| 1. Foundations | [Revision sheet](./revision.md) | Start here: key ideas and self-test with hidden answers |
| 1. Foundations | [Notes](./notes.md) | What RAG is and why, the three stages, building blocks, a worked example, types of RAG |
| 2. Build the index | [Chunking and ingestion](./chunking-and-ingestion.md) | Do you need retrieval, chunking strategies, document types, metadata, the six-step loading blueprint |
| 3. Find the chunks | [Retrieval](./retrieval.md) | Pipeline overview, query enhancement, the retrieval ladder, BM25, encoders, embeddings, the experiment grid, re-ranking, KNN and ANN |
| 4. Run at scale | [Retrieval at scale](./retrieval-at-scale.md) | Pre and post filtering, stale documents, token budget, the 150 ms to 4 s question, hot shards, safe caching, permissions |
| 5. Relationships | [GraphRAG](./graphrag.md) | Knowledge graphs, communities, local and global search, when it pays off |
| 6. Measure | [RAG and agent evals](../evals/rag-and-agent-evals.md) | RAGAS metrics, golden datasets, diagnosing a RAG system |
| 7. Managed | [Bedrock knowledge bases](../cloud/amazon-bedrock/knowledge-bases.md) | Managed RAG on AWS and when to choose it over DIY |
| Cohort deep dive | [Cohort session 2](./applied-ai-02-tool-use-and-rag.md) | Tool use, hybrid search, re-ranking, HyDE, 10 million document design |

## Jump to

**Build the index**
- [Do you need retrieval at all?](./chunking-and-ingestion.md#1-do-you-need-retrieval-at-all)
- [Chunking strategies](./chunking-and-ingestion.md#3-chunking-strategies)
- [Metadata](./chunking-and-ingestion.md#5-metadata)
- [The six-step loading blueprint](./chunking-and-ingestion.md#6-the-six-step-loading-blueprint)

**Find the chunks**
- [The retrieval ladder](./retrieval.md#the-retrieval-ladder)
- [Why retrieve, BM25, encoders and the experiment grid](./retrieval.md#retrieval-fundamentals-why-retrieve-how-bm25-scores-how-the-encoders-differ)
- [KNN and ANN](./retrieval.md#knn-and-ann)

**Run it at scale**
- [Filtering and stale documents](./retrieval-at-scale.md#filtering-and-stale-documents)
- [Sharding and hot shards](./retrieval-at-scale.md#scaling-sharding-and-hot-shards)
- [Caching safely](./retrieval-at-scale.md#caching-safely)

**Relationships**
- [Indexing: build the graph](./graphrag.md#2-how-it-works)
- [When to use GraphRAG](./graphrag.md#4-when-to-use-it)

**Cohort session 2**
- [How tool use works](./applied-ai-02-tool-use-and-rag.md#how-tool-use-works)
- [RAG in short: how the process works](./applied-ai-02-tool-use-and-rag.md#rag-in-short-how-the-process-works)
- [Hybrid search and reciprocal rank fusion](./applied-ai-02-tool-use-and-rag.md#hybrid-search-and-reciprocal-rank-fusion)
- [Metadata filtering, RBAC and cross-encoders](./applied-ai-02-tool-use-and-rag.md#metadata-filtering-rbac-and-cross-encoders)
- [Query rewriting (HyDE) and semantic caching](./applied-ai-02-tool-use-and-rag.md#query-rewriting-hyde-and-semantic-caching)
- [System design: RAG over 10 million documents](./applied-ai-02-tool-use-and-rag.md#system-design-rag-over-10-million-documents)
- [Interview questions](./applied-ai-02-tool-use-and-rag.md#interview-questions)

## Check yourself

Answer from memory, then open the notes.

1. When is retrieval the wrong tool, and what do you use instead?
2. Name four chunking strategies and when each one fits. What does semantic chunking compare?
3. What metadata would you store with a chunk, and why does a stale document version matter?
4. Walk the ladder from grep to late interaction. Which stage reranks, and why is it only run on a short list?
5. What is the difference between KNN and ANN, and what do HNSW, IVF and product quantization each trade away?
6. Pre-filtering or post-filtering: which can return fewer than k results, and why?
7. What is a [hot shard](./retrieval-at-scale.md#scaling-sharding-and-hot-shards), and how do you relieve it without skipping the LLM?
8. A question needs facts from several documents, or a summary of the whole corpus. Why does vector RAG fail, and what does [GraphRAG](./graphrag.md#2-how-it-works) change?
9. How do you measure a RAG system? See [evals for RAG](../evals/rag-and-agent-evals.md#the-four-ragas-metrics-what-each-one-compares).

## Revising

Use the [revision sheet](./revision.md), then the interview questions at the end of [cohort session 2](./applied-ai-02-tool-use-and-rag.md#interview-questions).

## Related

- [Evals](../evals/rag-and-agent-evals.md): RAGAS metrics, golden datasets and online scoring for RAG.
- [Observability](../observability/notes.md): tracing the retrieve, re-rank and generate steps.

---

[Up one level](../README.md) · [Home](../../README.md)
