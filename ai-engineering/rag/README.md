# RAG

Retrieval-augmented generation: answering from your own data.

## Index

| Open | What it covers |
| --- | --- |
| [Revision sheet](./revision.md) | Start here: key ideas and self-test with hidden answers |
| [Notes](./notes.md) | Types of RAG, chunking, embeddings, retrieval |
| [Cohort session 2](./applied-ai-02-tool-use-and-rag.md) | Tool use, hybrid search, re-ranking, HyDE, system design |
| [Chunking and ingestion](./chunking-and-ingestion.md) | Do you need retrieval, chunking strategies, document types, metadata, the six-step loading blueprint |
| [Retrieval](./retrieval.md) | The retrieval ladder, why retrieve, BM25 internals, bi-encoder vs cross-encoder, embeddings and MRL, the experiment grid, two-stage search, KNN and ANN, filtering, stale documents, sharding, a practice project |
| [Bedrock knowledge bases](../cloud/amazon-bedrock/knowledge-bases.md) | Managed RAG on AWS and when to choose it over DIY |

## Jump to: chunking, ingestion and retrieval

- [Do you need retrieval at all?](./chunking-and-ingestion.md#1-do-you-need-retrieval-at-all)
- [Chunking strategies](./chunking-and-ingestion.md#3-chunking-strategies)
- [Metadata](./chunking-and-ingestion.md#5-metadata)
- [The six-step loading blueprint](./chunking-and-ingestion.md#6-the-six-step-loading-blueprint)
- [The retrieval ladder](./retrieval.md#the-retrieval-ladder)
- [Why retrieve, BM25, encoders and the experiment grid](./retrieval.md#retrieval-fundamentals-why-retrieve-how-bm25-scores-how-the-encoders-differ)
- [KNN and ANN](./retrieval.md#knn-and-ann)
- [Filtering and stale documents](./retrieval.md#filtering-and-stale-documents)
- [Sharding and hot shards](./retrieval.md#scaling-sharding-and-hot-shards)

## Jump to: cohort session 2

- [How tool use works](./applied-ai-02-tool-use-and-rag.md#how-tool-use-works)
- [Tool schema design](./applied-ai-02-tool-use-and-rag.md#tool-schema-design)
- [Tool errors, parallel calls and retries](./applied-ai-02-tool-use-and-rag.md#tool-errors-parallel-calls-and-retries)
- [Many tools: agents, registries and search](./applied-ai-02-tool-use-and-rag.md#many-tools-agents-registries-and-search)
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
7. What is a hot shard, and how do you relieve it without skipping the LLM?
8. How do you measure a RAG system? See [evals for RAG](../evals/rag-and-agent-evals.md#the-four-ragas-metrics-what-each-one-compares).

## Revising

Use the [revision sheet](./revision.md), then the interview questions at the end of [cohort session 2](./applied-ai-02-tool-use-and-rag.md#interview-questions).

## Related

- [Evals](../evals/rag-and-agent-evals.md): RAGAS metrics, golden datasets and online scoring for RAG.
- [Observability](../observability/notes.md): tracing the retrieve, re-rank and generate steps.

---

[Up one level](../README.md) · [Home](../../README.md)
