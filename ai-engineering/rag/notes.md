# RAG foundations: what it is, why it exists, how it flows

**Source:** FDE course, technical session 16 and the Week 1 Tech session 2 (the leave-policy example). Types of RAG are expanded from the original papers, see Notes.

**You are here:** stage 1 of 8 in the [RAG flow](./README.md#the-flow). Next: [when to use RAG](./when-to-use-rag.md), then [chunking and ingestion](./chunking-and-ingestion.md).

An LLM only knows what it was trained on and what is in its prompt. RAG (retrieval-augmented generation) fetches the relevant pieces of **your** data at question time and puts them in the prompt, so the model answers from them. This note builds the picture in order: the problem, the three stages, the building blocks, then the variants.

```mermaid
flowchart TD
    A["1. The problem: private data, limited context"] --> B["2. The three stages: ingest, retrieve, generate"]
    B --> C["3. Building blocks: chunks, embeddings, similarity"]
    C --> D["4. A worked example: company leave policy"]
    D --> E["5. Types of RAG: self, corrective, hybrid, graph"]
    E --> F["6. Where each part is covered in depth"]
```

## 1. The problem RAG solves

- **The model does not know your data.** Asked "How many days of leave can I take under my company policy?", it has never seen your policy.
- **You cannot paste everything in.** A 7,000 page document does not fit the context window. If it did fit, quality would still drop: with very many tokens the model attends less well to all of them (called **context rot**), and every token costs money and time.
- **Attention is why this matters.** In a transformer each token attends to every other token in the context, so more tokens means more to attend over and a weaker focus on the part that counts. The **context window** is the number of tokens the model can attend to at once.

The fix is to put in only the few pages that matter. That is retrieval. See [foundations](../foundations/notes.md#7-context-engineering-rag-and-tool-calls) for context engineering, and [why retrieve at all](./when-to-use-rag.md#why-not-just-use-a-bigger-context-window) for the long-context argument.

## 2. The three stages

| Stage | When | What happens |
| --- | --- | --- |
| **Ingestion** | Offline, ahead of time | Parse the documents, split them into chunks, turn each chunk into an embedding, store the vectors with the text and metadata in a vector database |
| **Retrieval** | At question time | Turn the question into a vector with the same embedding model, find the most similar chunks, optionally filter and re-rank |
| **Generation** | At question time | Give the model the question plus the retrieved chunks and tell it to answer from them, ideally with citations |

The name: **retrieval** because you fetch the chunk, **augmented** because the prompt now carries it, **generation** because the model writes the reply. A tool call such as a web search is another way to add context. Most quality problems come from retrieval and ingestion, not from the LLM.

## 3. Building blocks

### Chunks
A chunk is one piece of a document, sized so that it carries one idea. The reasons:
- A single vector for a whole document loses detail, and a long input loses information.
- A chunk that is too small lacks context. One that is too large mixes topics and dilutes the vector.

Common strategies: page (one page, one chunk), delimiter (split on a chosen character), recursive character (try paragraph, then line, then space, then single character), and proposition (self-contained statements). Overlap between neighbouring chunks keeps ideas that straddle a boundary. The full treatment, with document types, metadata and the loading blueprint, is in [chunking and ingestion](./chunking-and-ingestion.md#2-chunking-strategies).

### Embeddings
An **embedding model** turns text (a word, sentence or chunk) into a vector of numbers that captures its meaning, so texts with similar meaning sit close together. The model only produces vectors. A **vector database** stores them and searches them.

- Use the **same embedding model** for the chunks and for the question. Each model has its own vector space, so vectors from different models cannot be compared.
- A single vector per chunk is a lossy summary of that chunk. The detail on dimensions and token-level alternatives is in [retrieval fundamentals](./retrieval.md#22-embeddings).

### Similarity
The usual measure is **cosine similarity**: the angle between two vectors. A small angle means similar meaning. (Dot product and Euclidean distance are alternatives. Cosine is the common default.) Searching by it is covered in [retrieval](./retrieval.md#3-choosing-a-method-the-retrieval-ladder), including keyword search (BM25), hybrid search and re-ranking.

## 4. Worked example: company leave policy

Used in Week 1 to show why RAG exists.

1. **Problem:** "How many days of leave can I take as per my company policy?" The policy is 7,000 pages.
2. **Ingest:** each page is a chunk. An embedding model turns each page into a vector, and the vectors go into a vector database.
3. **Retrieve:** the question becomes a query vector. The retriever finds the most similar vector, say page 5000.
4. **Generate:** the question plus page 5000 go to the LLM, which answers from that page.

```mermaid
flowchart LR
    P[7,000 page policy] --> C[Chunk: one page each]
    C --> E1[Embed each chunk]
    E1 --> V[(Vector database)]
    Q[Question] --> E2[Embed with the same model]
    E2 --> S[Find the most similar chunk]
    V --> S
    S --> L[LLM: question plus page 5000]
    L --> A[Answer]
```

## 5. Types of RAG

Plain RAG always retrieves once and generates. The variants add a decision or a check:

| Type | Idea | Where the check happens |
| --- | --- | --- |
| **Naive (basic) RAG** | Retrieve once, then generate | None |
| **Self RAG** | The model decides **whether** to retrieve, then judges whether what it retrieved is relevant, whether its answer is supported by it, and whether the answer is useful | Before retrieval and after generation |
| **Corrective RAG** | A grader scores the retrieved documents. If they are poor it discards them or searches elsewhere (for example the web) before generating | After retrieval, before generation |
| **Hybrid RAG** | Picks the method per query: no retrieval, keyword search, semantic search, or grep | At routing, see [the retrieval ladder](./retrieval.md#3-choosing-a-method-the-retrieval-ladder) |
| **Graph RAG** | Retrieves over a knowledge graph of entities and relationships (for example in Neo4j), good for multi-hop and whole-corpus questions | At index time and query time, see [GraphRAG](./graphrag.md) |

Pick by the failure you see, not by name. If the model answers when it should not retrieve, look at self RAG or a router. If it answers from the wrong chunks, add a retrieval grader. If answers need facts joined across documents, consider GraphRAG.

## 6. Where to go next

| You want to know | Open |
| --- | --- |
| How to prepare documents, chunk them and attach metadata | [Chunking and ingestion](./chunking-and-ingestion.md) |
| How to find the right chunks (keyword, semantic, hybrid, re-ranking) | [Retrieval](./retrieval.md) |
| How to keep it fast, fresh and permission-safe at scale | [Retrieval at scale](./retrieval-at-scale.md) |
| How to answer relationship and whole-corpus questions | [GraphRAG](./graphrag.md) |
| How to measure a RAG system | [RAG and agent evals](../evals/rag-and-agent-evals.md) |

**Interview line:** "RAG fetches the relevant chunks of private data at question time and puts them in the prompt. I ingest offline (parse, chunk, embed, store with metadata), retrieve with the same embedding model plus filters and re-ranking, and have the model answer only from the retrieved text, with citations."

## Common mistakes

- Thinking the **embedding model stores** the vectors. The vector database stores them.
- Embedding the question with a **different model** from the chunks.
- Treating **chunk size** as a fixed number instead of something to test.
- Blaming the LLM when the **retrieved chunks** are wrong.
- Reaching for a fancier RAG variant before measuring where the failures are.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is RAG? | Fetch relevant chunks of your data at question time and give them to the model so it answers from them |
| Why not paste the whole document in? | It may not fit, costs more, and quality drops as the context grows (context rot) |
| Name the three stages | Ingestion (offline), retrieval, generation |
| Why chunk? | One vector per large document loses detail, and chunks keep each vector about one idea |
| Why the same embedding model for both sides? | Different models have different vector spaces, so their vectors cannot be compared |
| What does cosine similarity measure? | The angle between two vectors. Small angle, similar meaning |
| Self RAG vs corrective RAG? | Self RAG decides whether to retrieve and judges its own answer. Corrective RAG grades the retrieved documents before generation |
| When use Graph RAG? | When the data has real relationships, or questions need facts joined across documents or a summary of the whole corpus |

## Notes

- **Rewritten from** a short bullet outline of session 16 and the Week 1 example. The bullet form was hard to learn from, so it is now a sequence: problem, stages, building blocks, example, variants, pointers.
- **Corrections to the old outline.**
  - It said the embedding model "stores it in a vector DB". The embedding model only produces vectors. The vector database stores and searches them.
  - It defined an embedding as the representation of "a word". Embeddings are usually of chunks or sentences.
  - It said "the retrieval step is carried out using cosine similarity". Cosine is the common default, not the only measure.
  - The recursive splitter separators were listed as newline, "separator" and "character", which was muddled. The order is paragraph, line, space, character.
  - "Context rot" was worded as the model not attending to other tokens. It is a degradation of attention quality as the context grows, not a hard cutoff.
- **Added by me:** the variant table beyond the bullets. Self RAG and corrective RAG are from the Self-RAG (Asai et al., 2023) and Corrective RAG (Yan et al., 2024) papers as I know them, and I did not re-check them for this note. Also added: naive RAG, the two diagrams, common mistakes, the Q&A and the pointers.
- **Moved out:** chunking detail and retrieval detail now live in the deeper notes linked above.

---

[RAG](./README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
