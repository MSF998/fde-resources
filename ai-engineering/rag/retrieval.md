# Retrieval: choosing, scaling and filtering search

**Source:** FDE course, advanced RAG retrieval sessions (retrieval options, KNN vs ANN, pre and post filtering and re-ranking) and the biomedical RAG practice project. Instructors Rutvik Acharya and Sameer Dubey.

The query-time half of RAG. This note builds on [chunking and ingestion](./chunking-and-ingestion.md). The basics of hybrid search, reciprocal rank fusion, metadata filtering, cross-encoders, HyDE and semantic caching are in [cohort session 2](./applied-ai-02-tool-use-and-rag.md) and are only summarised here.

## The retrieval ladder

```mermaid
flowchart TD
    Q[Query] --> A{Do you know the exact term?}
    A -->|Yes: error code, ID, model number| G[Keyword: grep or lexical BM25]
    A -->|No| B{Wording may differ from the documents?}
    B -->|Yes| S[Semantic: bi-encoder embeddings]
    B -->|Unsure| H[Hybrid: lexical and semantic, merged with RRF]
    G --> R[Re-rank the top candidates: cross-encoder]
    S --> R
    H --> R
    R --> L[Top few to the LLM]
```

| Method | What it does | Use when | Watch out |
| --- | --- | --- | --- |
| Grep (exact match) | Literal search, like Ctrl-F | You know the exact string and it is in the corpus | No ranking intelligence, and token-hungry at scale |
| Lexical (BM25, TF-IDF) | Keyword search that weights rare words | Error codes, names, identifiers | Misses paraphrases |
| Semantic (bi-encoder) | Query and document embedded separately, compared by cosine | Meaning matters more than wording | Near neighbours in meaning: `403`, `401` and `429` look alike |
| Hybrid | Run lexical and semantic, merge the lists with reciprocal rank fusion (RRF) | You do not know which fits the query | Default 50/50 weights are rarely right |
| Cross-encoder | Scores query and document together, so each query token attends to each document token | Re-ranking a short candidate list | Slow, and not always better than RRF. Measure |
| Late interaction | One embedding per token, matched token to token | Highest-accuracy re-ranking on a small candidate set | Storage and latency balloon |

**Worked case from the session.** For the query "error 403 on the payments endpoint", grep or lexical search is the natural start, because the term is exact. Hybrid is not wrong, but semantic search alone would surface 401 and 429 errors that mean something different. A strong design is hybrid, then a cross-encoder on the top results.

**Tune the weights.** Reciprocal rank fusion defaults to equal weight. That is like a 0.5 threshold in a classifier: rarely the right number. If your corpus is keyword heavy, give lexical more weight. Decide it from an offline eval, or ask an LLM to classify each query as keyword heavy or meaning heavy first.

**Accuracy and latency, roughly.** Bi-encoder: fastest, least accurate. Cross-encoder: slower, more accurate. Late interaction: more accurate than a bi-encoder but heavier in latency and storage. The session also listed "early interaction" as a separate item: it is another name for the cross-encoder, where query and document interact from the first layer. There is no universal winner. Experiment on your corpus.

**Interview line:** "I start from the query: keyword for exact terms, semantic for paraphrase, hybrid when I do not know, then re-rank a short list. I tune the weights on an eval set, not the defaults."

## Two-stage search

1. **Stage one, recall:** a cheap bi-encoder or lexical search over millions of documents returns a few hundred candidates.
2. **Stage two, precision:** a slower, more accurate cross-encoder re-orders those candidates and the top few go to the LLM.

Why re-rank? It is a second chance: the candidate got through the first filter, so it may be good, and the re-ranker looks at it together with the query. Do not run the cross-encoder on the whole corpus, because it is far too slow. Some teams cap how many candidates enter the re-ranker, but the instructor disliked that, since it can cut off a good result.

**Large or hierarchical chunks.** When chunks are big parents, scoring the whole parent against the query is noisy. The usual approach is to re-rank at the child level and then return the parent. (The transcript breaks off here, so this is the standard pattern, not the instructor's exact words.)

## KNN and ANN

The search method inside the vector database.

- **KNN (exact):** compare the query with every vector, sort, take the top k. It is the most accurate, because nothing is skipped, but it gets slow and costly as the corpus grows.
- **ANN (approximate):** a smarter search that looks at a small fraction of the vectors and accepts a small drop in accuracy for a large gain in speed and memory. At ten million documents it can mean seconds versus tenths of seconds.

| Index | How it works | Strength | Risk |
| --- | --- | --- | --- |
| HNSW (hierarchical navigable small world) | Builds layers of vectors, sparse at the top, dense at the bottom. Start at the top, jump to the nearest point, move down a layer, repeat | Very fast, strong recall | Uses a lot of memory. The nearest region can be missed |
| IVF (inverted file index) | Cluster the vectors first. At query time find the nearest cluster centres (centroids) and search only those clusters | Fast, simple | If two clusters are close, the answer may sit in a cluster you skipped |
| Product quantization (PQ) | Compress each vector into a shorter code | Smaller memory, faster | Lower accuracy |

Tune the number of layers, clusters and clusters probed against your own recall and latency targets. The session's rough figure was 85 to 90% or better of exact accuracy at a fraction of the cost, but treat that as a ballpark: real recall depends on the settings.

**Interview line:** "Exact search is the accuracy ceiling but does not scale. ANN indexes like HNSW trade a point or two of recall for large speed and memory savings, and I tune them against recall and latency targets."

## Filtering and stale documents

```mermaid
flowchart LR
    U[User and query] --> PF[Pre-filter: tenant, permission, version, date]
    PF --> SR[Search: lexical, semantic, hybrid]
    SR --> POF[Post-filter: drop old versions, low scores]
    POF --> RR[Re-rank]
    RR --> LLM[LLM with the top chunks]
```

- **Pre-filtering** applies metadata conditions before or inside the search: tenant, permissions, document type, date. Use it for anything that must never be returned (permissions) and to narrow the candidates.
- **Post-filtering** removes results after search. It is simpler, but it can leave you with fewer than k results and it must never be the only permission check.
- **The stale document problem.** A policy is updated and the new file is uploaded without deleting the old one. Both versions now answer queries. Fix it by storing a version or date in metadata, deleting the old version when it is replaced, or filtering to the latest version after retrieval. Some vector databases give you tools to list and manage record IDs (Pinecone does). Others, such as pgvector, need custom logic.
- **When you want both versions:** a question like "compare the new policy with the old one" needs the older document. Keep both and tag each with its version.
- **Why add metadata at all:** see [chunking and ingestion](./chunking-and-ingestion.md#5-metadata).

## Scaling: sharding and hot shards

A hundred million documents cannot sit on one server, so the vector index is split across nodes (**sharding**). Each shard holds part of the vectors.

**A hot shard** happens when most queries land on the same shard. That node becomes the bottleneck, and the rest idle. It is a favourite scaling question in enterprise RAG interviews.

Ideas discussed:

- **Cache frequent questions.** Many users ask the same things ("what is the leave policy?"). Hash the normalised question and serve the cached answer, which also takes the load off the hot shard.
- **Suggest the question.** Offer popular questions as a widget or autofill in the chat, so people click instead of typing a variant.
- **Map variants to the same chunks.** For the top questions, create ten paraphrases and point them all at the same chunks.
- **Still call the model.** Even for a known question, send the cached chunks and the question to the LLM. The answer depends on who is asking (tenant, permission, country, document version), and the model gives a natural, non-robotic reply. Serving a fixed answer risks showing a US employee the wrong country's policy.

Common general fixes I would add: replicate the hot shard, rebalance data across shards, and choose the shard key so related documents do not all land together. See also the [semantic cache section](./applied-ai-02-tool-use-and-rag.md#query-rewriting-hyde-and-semantic-caching) and the [10 million document design](./applied-ai-02-tool-use-and-rag.md#system-design-rag-over-10-million-documents).

**Interview line:** "A hot shard is skewed traffic on one node. I cache and suggest frequent questions, replicate or rebalance that shard, and still call the model so the answer respects permissions and version."

## Practice project: biomedical question answering

An exercise from the course. A Hugging Face biomedical dataset with about 40,000 document rows and roughly 4,700 question and answer rows (the answered ones form your golden set). Build a chatbot that answers with citations. Five parts, graded equally:

1. **Retrieval:** BM25 plus dense vector search (hybrid), with query expansion, where an LLM rewrites the query a few ways. Record the retrieved passage IDs and scores.
2. **User interface:** ask a question, show the original and expanded queries, the top 10 from each method in a collapsible section, and the final answer with citations. If the answer is not in the documents, the model must refuse instead of guessing.
3. **Offline evaluation:** compare retrieval variants (lexical, semantic, cross-encoder and combinations) on about 100 queries, not all of them, and use the best for the demo.
4. **Score retrieval and answers:** traditional retrieval metrics plus an LLM judge, then try two or three queries yourself and note where it fails. See [evals](../evals/evals.md).
5. **System design:** a diagram of your own architecture that you can explain in an interview.

Demos were five to eight minutes each, individually or in groups. Hosting it (Netlify, Railway) is optional but good for a portfolio. Knowledge graphs were suggested as an extension.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| When would you use lexical over semantic search? | Exact identifiers, codes and names that embeddings do not represent well |
| Why not use only semantic search for error 403? | It also returns neighbouring errors (401, 429) that mean something else |
| What is hybrid search and what is wrong with default weights? | Lexical plus semantic merged with RRF. Equal weights are rarely right, so tune them on an eval set |
| Bi-encoder vs cross-encoder? | Bi-encoder embeds separately and is fast. Cross-encoder scores the pair together and is accurate but slow, so use it on a short list |
| What is late interaction? | One embedding per token, matched token to token. More accurate than a bi-encoder but heavy on storage and latency |
| KNN vs ANN? | KNN compares with every vector. ANN checks a small part for speed, at a small accuracy cost |
| How does HNSW work? | Layered graph: start at a sparse top layer and move to the nearest points, layer by layer |
| How does IVF work? | Cluster the vectors, find the nearest centroids and search only those clusters |
| Pre-filter or post-filter? | Pre-filter for permissions and narrowing. Post-filter for cleanup like old versions. Never rely on post-filtering for security |
| How do you stop old policy versions appearing? | Version metadata, delete the old record on replacement, or filter to the latest. Keep both only if comparison is needed |
| What is a hot shard and how do you handle it? | Most queries hit one shard. Cache or suggest frequent questions, replicate or rebalance, still call the LLM |
| Why still call the LLM for a cached question? | The answer depends on tenant, permission, version and country, and the model gives a natural reply |

## Notes

- **Merged from** the advance session (retrieval options), the advanced chunking and evals session (KNN and ANN, the practice project) and the pre and post filtering and re-ranking session.
- **Corrections to what was said.**
  - The session listed bi-encoder, cross-encoder, "early interaction" and "late interaction" as four items. Early interaction is the cross-encoder, so there are three methods.
  - "ANN accuracy is equal or lower than KNN" is right. The "95% to 90%" figure was loose, so I called it a ballpark.
  - A student asked whether HNSW and LLM tree-based chunking are the same. They are not: HNSW is a vector index for search, the tree is a way to create chunks.
  - A hot shard was explained as a node that most queries hit. It can also come from uneven data, so I listed the standard fixes.
- **Added by me:** the ladder diagram, the filtering diagram, the filtering and re-ranking explanation beyond the transcript, the general hot shard fixes, and the Q&A.
- **Gaps in the sources.**
  - The pre and post filtering session is only partly recorded. It starts mid-session and covers stale documents, re-ranking and hot shards. The earlier parts (the filtering scenarios, the re-ranking steps and the three ways to improve) are missing, and some lines are garbled, so I did not guess them.
  - The ANN parameter details (three HNSW variants, parameters) were promised for the next session and are not included.
- **Left out:** career advice for a backend developer, the poll about building a toy vector database, logistics and reminders.

---

[RAG](./README.md) · [Home](../../README.md)
