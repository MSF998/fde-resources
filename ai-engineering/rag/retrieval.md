# Retrieval: choosing the search method

**Source:** FDE course, the Aug 31 and Sept 4 fundamentals sessions (why retrieve, BM25, encoders, embeddings, experiment grid), the advanced RAG retrieval sessions (retrieval options, KNN vs ANN, query enhancement, re-ranking) and the biomedical RAG practice project. Instructors Rutvik Acharya and Sameer Dubey.

**You are here:** stage 4 of 8 in the [RAG flow](./README.md#the-flow). Before this: [chunking and ingestion](./chunking-and-ingestion.md). Next: [retrieval at scale](./retrieval-at-scale.md).

The query-time half of RAG, part one: **which search method to use and how to tune it.** It builds on [chunking and ingestion](./chunking-and-ingestion.md) and leads to [retrieval at scale](./retrieval-at-scale.md) (filtering, latency, sharding, caching, permissions) and [GraphRAG](./graphrag.md) (when relationships matter). The basics of hybrid search, reciprocal rank fusion, cross-encoders and HyDE are also in [cohort session 2](./applied-ai-02-tool-use-and-rag.md).

```mermaid
flowchart LR
    A[Pipeline overview] --> B[Query enhancement]
    B --> C[Retrieval ladder]
    C --> D[Fundamentals: BM25, encoders, embeddings, grid]
    D --> E[Two-stage search]
    E --> F[KNN and ANN]
```

## The retrieval pipeline end to end

From the Sept 19 session. Know this sequence and what each step is for, because interview questions about enterprise RAG are almost always about one of its steps.

```mermaid
flowchart LR
    Q[Query] --> QE["1. Query enhancement: multi-query expansion or HyDE"]
    QE --> PRE["2a. Pre-filter: namespace and metadata"]
    PRE --> RET["2b. Retrieve: dense or hybrid"]
    RET --> POST["2c. Post-filter: duplicates, old versions, restricted chunks"]
    POST --> RR["2d. Re-rank"]
    RR --> CB["3. Prompt rendering: build the context within the token budget"]
    CB --> LLM[LLM]
```

| Step | What it does |
| --- | --- |
| Query enhancement | Fixes a short or vague query before search |
| Pre-filter | Shrinks the search space using metadata (country, product, tenant) |
| Retrieve | Dense search, or hybrid dense plus sparse |
| Post-filter | Removes what should not be shown: duplicates, empty chunks, old versions, restricted documents |
| Re-rank | Gives the shortlist a second, more careful ordering |
| Prompt rendering | Joins chunks and their metadata into one block, and checks the token budget |

Pre-filtering runs **before** retrieval and post-filtering **after** it (both are covered in [retrieval at scale](./retrieval-at-scale.md#filtering-and-stale-documents)). They are separate steps, not one combined step. A pipeline does not always need every step, but you should be able to say why you dropped one.

Practice advice he repeated: build one simple pipeline, then change one thing in chunking and watch latency, cost and quality move. Chunking is learned by running it.

## Query enhancement: multi-query expansion and HyDE

A real query is often short ("my X200 arrived damaged in India, can I return it after opening the packaging?" is good, "this got damaged" is not), so it may not retrieve the right chunks.

**Multi-query expansion (MQE).** Ask an LLM for two or three versions of the query, run each, and merge the result lists with reciprocal rank fusion (RRF). A document found by several versions rises to the top, and one found by none drops out. The RRF maths comes in a later session. The summary in [cohort session 2](./applied-ai-02-tool-use-and-rag.md) explains the idea.

**The point interviewers test: expand with a rubric, not "just an LLM".** A candidate who said "I will expand the query using an LLM" lost the interview, because the follow-up was how. Your system prompt is the rubric. It should:

- preserve identifiers, dates, geography, department and document type, and never invent new ones
- make the versions cover different angles, with no version holding part of another
- limit the number of versions and the time spent, and use a small fast model, not a reasoning model
- keep the original question for the final relevance check

The rubric depends on the business. Run a sample of about a thousand real queries through the pipeline and design the rubric from what you see. Then **compare MQE and HyDE separately before combining them.**

**HyDE (hypothetical document embeddings).** The LLM writes a short generic **answer**, you embed that answer, and you search with it. It works because an answer sits closer in embedding space to the policy text than a short question does, even when the model does not know your private data. Tell the model to answer like a generalist ("fundamentalist"), not to guess specifics, so it does not hallucinate details like "you cannot open the packaging". He also mixes the two (expand, and write a hypothetical answer for each).

**Apply it to every query.** The model cannot tell a good query from a bad one without seeing the documents. If you want a skip rule, put it in the rubric, for example "if the query already has product, date and problem, keep it as it is".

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

**Hybrid with a weight (alpha).** One way to combine is a weighted score. Take each document's dense score and sparse (BM25) score and compute `final = alpha x dense + (1 - alpha) x sparse`, with alpha 0.6 meaning 60 percent weight on dense. Rank by the final score. Choose alpha by A/B testing: try 0.5, 0.6 and 0.7 and keep the one with the best precision and recall. This helps most where users use exact terms, such as lawyers. Dense and sparse scores are on different scales, so normalise them first (my addition). RRF, above, avoids this by using ranks, not scores.

**Accuracy and latency, roughly.** Bi-encoder: fastest, least accurate. Cross-encoder: slower, more accurate. Late interaction: more accurate than a bi-encoder but heavier in latency and storage. The session also listed "early interaction" as a separate item: it is another name for the cross-encoder, where query and document interact from the first layer. There is no universal winner. Experiment on your corpus.

**Interview line:** "I start from the query: keyword for exact terms, semantic for paraphrase, hybrid when I do not know, then re-rank a short list. I tune the weights on an eval set, not the defaults."

## Retrieval fundamentals: why retrieve, how BM25 scores, how the encoders differ

Material from Rutvik's Aug 31 and Sept 4 sessions. It sits under the ladder above and explains the reasons behind each rung.

### Why retrieve when context windows are huge?

"Why not put all 10,000 documents into a 1M to 2M token window?" is a standard interview question. Reasons:

| Reason | What it means |
| --- | --- |
| Noise and hallucination | Irrelevant text competes with the relevant text |
| Lost in the middle | Models use the start and end of a long prompt better than the middle. Students called it the "dumb zone" at roughly 40 to 60% of the window |
| Quality drops before the window is full | Even when it fits, accuracy degrades. Coding harnesses compress context well before the limit |
| Cost and latency | You pay for every input token on every call, and a bigger prompt is slower |
| Context poisoning | One wrong or stale passage can steer the whole answer |
| Scale | Enterprises hold millions of documents, which no window holds |
| Grounding | You need to say where an answer came from, and to protect IP, which "everything in the prompt" cannot do |

Historic point: early models had 4k to 8k windows (late 2022 to early 2023), and RAG began as the workaround.

**Alternatives he named** (not covered in depth): Karpathy's "LLM Wiki" (build summaries and relationships ahead of time, so the first search is not over raw documents, like a pre-built knowledge graph), and PageIndex (avoid chunking for long documents). His view: chunking is "a relic of the small-context-window age", so avoid it in the final stage. Retrieve a few chunks, then pass the whole parent document. Coding agents such as Claude Code and Codex retrieve with grep, so retrieval is wider than vector search.

### BM25: what sits inside the score

BM25 ("Best Matching 25", the 25 is the inventor's attempt number, not a parameter) ranks documents by keywords. Three ideas:

| Part | Meaning | Why |
| --- | --- | --- |
| Term frequency (TF) with **saturation** | More occurrences help, but with diminishing returns | A word said 20 times is not 20 times more relevant |
| Inverse document frequency (IDF) | Rare words across the corpus count more, common words (the, is) count less | Rare terms discriminate. Roughly log of corpus size over the number of documents containing the word |
| Length normalisation (parameter b) | Long documents get no free advantage | A word twice in 50 words beats 100 times in a huge file |

- **Inverted index:** build a map from each word to the documents containing it. A lookup then needs no full scan, which is why BM25 is fast.
- **Tokenizer:** BM25 splits on spaces or characters. It has no trained sub-word tokenizer like an LLM, so "Apple" stays one word. It does not match "class" with "classes" unless you add stemming (my note).
- **Score range:** BM25 has no fixed range (roughly 0 to 5 or 10). Embedding similarity sits in 0 to 1 or -1 to 1. Do not add the raw numbers. Use ranks (RRF) or normalise first.
- **If BM25 scores zero** for every document, the semantic ranking decides the fused result.
- **Grep vs BM25:** grep is a literal or regex match with no ranking and a full scan. BM25 adds TF, IDF, saturation and an index.
- **Rule of thumb from the session:** BM25 alone is a baseline that is hard to beat. In his runs it often beat semantic-only and grep-only. A hybrid pipeline should always include it.

### Bi-encoder, cross-encoder and late interaction

| | Bi-encoder | Cross-encoder (early interaction) | Late interaction (ColBERT style) |
| --- | --- | --- | --- |
| What is embedded | One vector per document, and one for the query, made separately | Query and document passed through the model together | One vector per **token**, query and document separately |
| How it scores | Cosine similarity | The model outputs a score directly (no cosine) | Match each query token to its best document token, then sum |
| Documents pre-computed? | Yes | No, scored at query time | Yes, but many vectors per document |
| Accuracy | Lowest of the three | Usually best | Usually between, close to the cross-encoder |
| Latency | Fastest | Slowest on large sets | Middle |
| Storage | Smallest | None | Much larger |

**Why the bi-encoder loses accuracy.** Query and document are embedded independently, so neither can adjust to the other. A token's meaning depends on the tokens around it ("bank" as finance or river), and a cross-encoder lets the query and document tokens attend to each other from the first layer. A single vector for a long document is also lossy: it squeezes hundreds of tokens into one point.

**How to use them.** Do not run a cross-encoder or late-interaction model on the whole corpus. Run the cheap bi-encoder or BM25 to get the top 100 to 500, then re-rank those. He warned that a cross-encoder is "not a free lunch": in some of his projects it did not help, or hurt. Measure. His personal leaning was late interaction over a small shortlist, but studies tend to show early interaction slightly ahead. Choose by experiment.

All three are built on BERT-style encoders. They differ in how embeddings are made and how similarity is computed.

### Embeddings: dimensions, MRL and the vector space

- A vector's **dimension** (64, 128, 512, 768, 1024) is its length. The numbers are not labelled categories ("finance", "sport"). They are a learned representation that only means something relative to the others.
- Models differ in vocabulary, architecture, maximum sequence length, dimension count and training domain (general, medical, finance). A model trained on general web text can fail on a small domain-specific set. Query and documents must use the **same** model and dimension.
- **Matryoshka (MRL)** models are trained so that the first 64, 256, 512 and so on dimensions are each a good embedding on their own, like nested dolls. It is **not** cutting off the tail of a normal vector, which loses information unevenly. The trade-off is simple: smaller dimension gives lower latency and storage and a small accuracy drop. Example from the class: 1024 dimensions at 92% accuracy and 2 s, 768 at 91.4% and 1.8 s. You decide whether the loss is acceptable. PCA is a different, after-the-fact method.
- Embedding compute: a normal model embeds a whole document into one vector, because per-token vectors multiply storage and compute.

### Choosing and tuning: the experiment grid

There is no general answer, because queries differ. The method:

1. Build a golden set (100 queries with the correct documents or answers is enough to start).
2. List the decisions: embedding model, dimension, retrieval method (grep, lexical, semantic, hybrid, plus cross-encoder), fusion weights (50/50, 40/60, 30/70, 10/90), top-k.
3. Run every combination. For retrieval-only comparison **do not call the LLM**. Just check whether the right documents are in the top k. It is cheap.
4. Change **one** thing at a time and keep the rest fixed.
5. Weigh accuracy against latency and cost. His demo grid (100 queries, 15 combinations) showed lexical alone almost as good as the fanciest stack. If the stack adds seconds for a tiny gain, it is not worth it.
6. Start simple: any decent embedding model from the MTEB leaderboard, hybrid search, no cross-encoder. Iterate when evals show where it fails.

**Query classification.** Ask a frontier LLM whether a query is keyword heavy or meaning heavy, then pick the weights. Also usable: query rewriting and expansion (two or three variants). The risk: the LLM gets "enthusiastic" and changes the meaning, so keep the prompt tight and test it. Whatever the LLM says, confirm on the golden set.

**Metrics for retrieval.**

| Metric | Meaning |
| --- | --- |
| Hit at k | Share of queries where a correct document is in the top k. Hit at 1 asks if the very top result is right |
| MRR | Mean of 1 divided by the rank of the first correct result |
| Recall at k, precision at k, NDCG | Coverage, purity and rank-weighted quality of the top k |

Optimise for hit at N from the start (N might be 1, 10 or 20), not as a last step. You almost never reach 100%, so you tune from, say, 60% to 70%.

**Merging results from several sources.** If one source (for example the knowledge base) has all the right keywords, it can take every top-10 slot and crowd out the others. A fix he suggested: take the top results **per source** first, then merge them. Also, one pipeline tuned for every corpus risks regressions. Parameters tuned on one data set rarely transfer, so keep per-dataset configuration.

### Agentic search and multi-hop questions

- **Agentic search** gives the LLM retrieval tools in a loop (search, read, search again), as a coding agent does with grep. It costs latency and tokens, and it shines where one search is not enough.
- A **hop** means looking across documents. In a multi-hop benchmark (about 2,500 questions whose evidence spans several documents; each row has a query, answer, question type such as comparison, and an evidence list) the answer needs documents joined together.
- His demo ran BM25 with a small local model and showed the reasoning chain, streamed answer and evidence. The assignment: build a RAG pipeline on that data set using the retrieval algorithms, and compare them with and without query classification.
- **Graph RAG** (his short answer): build a knowledge graph of entities and relationships from the corpus, so retrieval can **walk** relationships instead of nearest-neighbour matching. Use it when documents hold real dependencies (reporting lines, organisations, billing links). Not for technical documentation where each page stands alone. You still need normal retrieval to choose where to start in a million documents, and its quality depends on how well the graph is built. The full topic was deferred, so see [GraphRAG](./graphrag.md) for the fuller note.

### Diagnosing a bad RAG answer, the short version

Check, in order: is the answer relevant to the query, are the retrieved documents relevant, and did the LLM stick to those documents? Query rewriting that is too ambitious can also break retrieval. Put an evaluator on each stage. See [RAG and agent evals](../evals/rag-and-agent-evals.md).

## Two-stage search

1. **Stage one, recall:** a cheap bi-encoder or lexical search over millions of documents returns a few hundred candidates.
2. **Stage two, precision:** a slower, more accurate cross-encoder re-orders those candidates and the top few go to the LLM.

Why re-rank? It is a second chance: the candidate got through the first filter, so it may be good, and the re-ranker looks at it together with the query. Do not run the cross-encoder on the whole corpus, because it is far too slow. Some teams cap how many candidates enter the re-ranker, but the instructor disliked that, since it can cut off a good result.

**Re-ranking with parent and child chunks.** Do not re-rank whole parents, because a big chunk dilutes the signal. The instructor's method:

1. Retrieve children (C12 from parent 1, C32 from parent 3). The parents they belong to are the candidates.
2. Split each candidate parent again into small pieces (C11, C12, C13 and C31, C32, C33) and re-rank those pieces against the query. Do not re-rank the whole parent document.
3. Re-order the parents by where their best piece lands. If C32 now outranks C12, parent 3 moves above parent 1.
4. Pass the parents, in the new order, to the LLM.

Parent 2 never appears because none of its children were shortlisted. Some teams re-rank only the pieces and stop. He prefers carrying the order back to the parents. To avoid re-chunking at query time, **store each parent already split into its pieces** (for example in Postgres), so a retrieved parent lets you fetch its pieces directly.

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
| Name the steps of a retrieval pipeline | Query enhancement, pre-filter, retrieve (dense or hybrid), post-filter, re-rank, prompt rendering within the token budget |
| How do you expand a query without damaging it? | Multi-query expansion with a rubric: keep identifiers, dates and geography, limit the count, use a small model, compare against the original |
| What is HyDE and why does it work? | Embed a generic generated answer instead of the question. An answer is closer in embedding space to the target text |
| How do you re-rank when chunks are parents? | Re-rank their small pieces, then order the parents by their best piece |
| Why not stuff everything into a 1M-token window? | Noise, lost in the middle, quality drop before the limit, cost, latency, poisoning, and no way to cite or protect sources |
| Why does BM25 saturate term frequency? | Repeating a word 20 times does not make a document 20 times more relevant |
| What does IDF do? | Down-weights words that appear in many documents and up-weights rare ones |
| Why is a cross-encoder more accurate than a bi-encoder? | Query and document tokens attend to each other, instead of being embedded separately into single vectors |
| Why not run a cross-encoder on everything? | It scores each pair at query time, so it is too slow. Shortlist first |
| What is hit at k? | The share of queries where a correct document appears in the top k |
| What is Matryoshka (MRL)? | Embeddings trained so smaller prefixes (64, 256, 768) each work well, so you trade accuracy for latency by choosing a size |
| How do you pick retrieval settings? | Golden set, grid of options, change one thing at a time, compare hit at k without calling the LLM, then weigh accuracy against latency and cost |

## Notes

- **Merged from** the advance session (retrieval options), the Aug 31 and Sept 4 fundamentals sessions, the advanced chunking and evals session (KNN and ANN, the practice project) and the query-enhancement and re-ranking parts of the Sept 19 session. The filtering, latency, sharding, caching and permissions parts moved to [retrieval at scale](./retrieval-at-scale.md).
- **Corrections to what was said.**
  - The session listed bi-encoder, cross-encoder, "early interaction" and "late interaction" as four items. Early interaction is the cross-encoder, so there are three methods.
  - "ANN accuracy is equal or lower than KNN" is right. The "95% to 90%" figure was loose, so I called it a ballpark.
  - A student asked whether HNSW and LLM tree-based chunking are the same. They are not: HNSW is a vector index for search, the tree is a way to create chunks.
- **Added by me:** the ladder diagram, the re-ranking explanation beyond the transcript and the Q&A.
- **Gaps in the sources.**
  - The ANN parameter details (three HNSW variants, parameters) and the RRF mathematics were promised for later sessions and are not included.
- **Added from the Sept 19 session, with corrections:**
  - **"Expand the query with a rubric, not an LLM."** A rubric is the instructions you give the LLM, so the model is still doing the expansion. I wrote it that way.
  - **Hybrid by alpha.** The earlier text used RRF only. The session also showed a weighted score with alpha, and I added score normalisation.
- **Added from Rutvik's Aug 31 and Sept 4 sessions, with corrections:**
  - **Cross-encoder scoring.** Asked whether a cross-encoder ends in a classifier, he answered that it takes a "maximum similarity". That describes **late interaction** (MaxSim: best document token per query token). A cross-encoder outputs a relevance score from a single pass over the pair. I wrote it that way.
  - **BM25 "no range".** True of the raw score, so I added the advice to normalise or use ranks.
  - **IDF formula.** He described "log of n over DF, where DF is the length of the document". Document frequency is the **number of documents containing the term**, not a length. I corrected it.
  - **Matryoshka.** A student called it slicing. He corrected that it is trained so each size is optimal. He also called plain dimension reduction "quantization". Quantization shrinks the number precision, not the dimension count. I kept only the MRL explanation.
  - **"Early interaction"** is again the cross-encoder, as noted above.
  - **Alpha vs RRF.** He described RRF as "a weight". RRF itself uses ranks. The weights belong to a weighted variant. I kept both ideas separate.
  - **Added by me:** the why-not-long-context table, the three-way encoder comparison table (including the late-interaction formula), the metric definitions (hit at k, MRR), the per-source merge note, and the grid steps. The accuracy ordering is his, with his own caveat that it depends on the corpus.
  - **Left out:** token types, caching prices and rate limits (put in [RAG and agent evals](../evals/rag-and-agent-evals.md)), the quiz answers, the LLM Wiki homework detail (he gave no content), and a student's custom "semantic gravity" score, which he did not endorse.
- **Left out:** career advice for a backend developer, the poll about building a toy vector database, logistics and reminders.

---

[RAG](./README.md) · [Home](../../README.md)
