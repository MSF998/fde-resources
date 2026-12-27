# RAG

Retrieval-augmented generation: answering from your own data.

## The flow

Read in this order. Each note builds on the one before it, and each note opens with a "You are here" line.

```mermaid
flowchart TD
    A["1. Foundations: what RAG is and why"] --> B["2. Decide: do you need RAG?"]
    B --> C["3. Build the index: chunking and ingestion"]
    C --> D["4. Find the right chunks: retrieval"]
    D --> E["5. Run it at scale: filtering, latency, caching, permissions"]
    E --> T["6. Filter without hiding answers: taxonomy"]
    D --> F["7. When relationships matter: GraphRAG"]
    T --> F
    T --> G["8. Measure it: evals"]
    F --> G
    G --> H["9. Run it managed: Bedrock knowledge bases"]
```

| Stage | Open | What it covers |
| --- | --- | --- |
| 1. Foundations | [Notes](./notes.md) | What RAG is and why, the three stages, building blocks, a worked example, types of RAG |
| 1. Foundations | [Revision sheet](./revision.md) | Key ideas and a self-test with hidden answers. Use it to revise, not to learn |
| 2. Decide | [When to use RAG](./when-to-use-rag.md) | The four reasons to retrieve, which retrieval, and when to fine-tune or use long context instead |
| 3. Build the index | [Chunking and ingestion](./chunking-and-ingestion.md) | Chunking strategies, document types, metadata, the loading blueprint |
| 4. Find the chunks | [Retrieval](./retrieval.md) | The pipeline map, how search works (BM25, embeddings, encoders), choosing a method, query enhancement and re-ranking, the experiment grid, agentic search |
| 5. Run at scale | [Retrieval at scale](./retrieval-at-scale.md) | Pre and post filtering, stale documents, token budget, KNN and ANN, the 150 ms to 4 s question, hot shards, safe caching, permissions |
| 6. Taxonomy | [Taxonomy and hierarchical retrieval](./taxonomy.md) | Why a narrow filter hides answers, labelling documents and queries, hard and soft filters, hierarchical retrieval, routing, taxonomy vs ontology vs knowledge graph, how to evaluate it |
| 7. Relationships | [GraphRAG](./graphrag.md) | Knowledge graphs, communities, local and global search, when it pays off |
| 8. Measure | [RAG and agent evals](../evals/rag-and-agent-evals.md) | RAGAS metrics, golden datasets, diagnosing a RAG system |
| 9. Managed | [Bedrock knowledge bases](../cloud/amazon-bedrock/knowledge-bases.md) | Managed RAG on AWS and when to choose it over DIY |
| Cohort deep dive | [Cohort session 2](./applied-ai-02-tool-use-and-rag.md) | Tool use, hybrid search, re-ranking, HyDE, 10 million document design. Read after stage 5 |
| Deep dive | [Context layers: Unity Ontology](./unity-ontology-context-layer.md) | What a context layer is, why Databricks open-sourced its one, and how it differs from RAG over documents. Read after stage 6 |
| Deep dive | [Semantic contracts: Google's supply chain agent](./semantic-contracts-google-supply-chain.md) | Concept-first routing, contracts as versioned code, SQL checked by its syntax tree, math kept in code, one layer served to chat and IDE agents over MCP. Read after the Unity Ontology note |

## Jump to

**Decide**
- [The four reasons to retrieve](./when-to-use-rag.md#step-1-do-you-need-retrieval)
- [Which retrieval?](./when-to-use-rag.md#step-2-which-retrieval)
- [If not retrieval, then what?](./when-to-use-rag.md#step-3-if-not-retrieval-then-what)

**Build the index**
- [Do you need retrieval at all?](./when-to-use-rag.md)
- [Chunking strategies](./chunking-and-ingestion.md#2-chunking-strategies)
- [Metadata](./chunking-and-ingestion.md#4-metadata)
- [The six-step loading blueprint](./chunking-and-ingestion.md#5-the-six-step-loading-blueprint)

**Find the chunks**
- [The retrieval ladder](./retrieval.md#3-choosing-a-method-the-retrieval-ladder)
- [How search works: BM25, embeddings, encoders](./retrieval.md#2-how-search-works)
- [Tuning: the experiment grid](./retrieval.md#5-tuning-it-the-experiment-grid)
- [KNN and ANN](./retrieval-at-scale.md#3-search)

**Run it at scale**
- [Routing, partitioning and pre-filtering](./retrieval-at-scale.md#1-route-and-partition)
- [Post-filtering, stale documents and permissions](./retrieval-at-scale.md#4-post-filter-and-guard)
- [Sharding and hot shards](./retrieval-at-scale.md#sharding-and-hot-shards)
- [Caching safely](./retrieval-at-scale.md#caching-safely)

**Taxonomy**
- [A filter that hides the answer](./taxonomy.md#1-the-problem-a-filter-that-hides-the-answer)
- [Five ways to use a taxonomy](./taxonomy.md#4-five-ways-to-use-a-taxonomy-in-retrieval)
- [Taxonomy vs ontology vs knowledge graph](./taxonomy.md#5-taxonomy-vs-related-ideas)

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

1. When is retrieval the wrong tool, and what do you use instead? See [when to use RAG](./when-to-use-rag.md).
2. Name four chunking strategies and when each one fits. What does semantic chunking compare?
3. What metadata would you store with a chunk, and why does a stale document version matter?
4. Walk the ladder from grep to late interaction. Which stage reranks, and why is it only run on a short list?
5. What is the difference between KNN and ANN, and what do HNSW, IVF and product quantization each trade away?
6. Pre-filtering or post-filtering: which can return fewer than k results, and why?
7. What is a [hot shard](./retrieval-at-scale.md#sharding-and-hot-shards), and how do you relieve it without skipping the LLM?
8. A category filter returns nothing useful though the answer is in the corpus. What happened, and what are the [five ways to use a taxonomy](./taxonomy.md#4-five-ways-to-use-a-taxonomy-in-retrieval)?
9. A question needs facts from several documents, or a summary of the whole corpus. Why does vector RAG fail, and what does [GraphRAG](./graphrag.md#2-how-it-works) change?
10. How do you measure a RAG system? See [evals for RAG](../evals/rag-and-agent-evals.md#the-four-ragas-metrics-what-each-one-compares).

## Revising

Use the [revision sheet](./revision.md), then the interview questions at the end of [cohort session 2](./applied-ai-02-tool-use-and-rag.md#interview-questions).

## Related

- [Ontologies](../ontologies/README.md#the-flow): the step above a taxonomy, and how ontologies guide graph extraction and agents.
- [Evals](../evals/rag-and-agent-evals.md): RAGAS metrics, golden datasets and online scoring for RAG.
- [Observability](../observability/notes.md): tracing the retrieve, re-rank and generate steps.

---

[Up one level](../README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
