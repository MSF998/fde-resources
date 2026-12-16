# Retrieval: choosing, tuning and speeding up search

**Source:** FDE course, the Aug 31 and Sept 4 fundamentals sessions (why retrieve, BM25, encoders, embeddings, experiment grid), the advanced RAG retrieval sessions (retrieval options, KNN vs ANN, query enhancement, re-ranking) and the biomedical RAG practice project. Instructors Rutvik Acharya and Sameer Dubey.

**You are here:** stage 4 of 8 in the [RAG flow](./README.md#the-flow). Before this: [chunking and ingestion](./chunking-and-ingestion.md). Next: [retrieval at scale](./retrieval-at-scale.md).

The query-time half of RAG, part one: **how to find the right chunks.** Filtering, latency, sharding, caching and permissions are in [retrieval at scale](./retrieval-at-scale.md). Relationship questions are in [GraphRAG](./graphrag.md). The basics of hybrid search, RRF, cross-encoders and HyDE are also in [cohort session 2](./applied-ai-02-tool-use-and-rag.md).

**Read this first (five lines).**
1. Keyword search (BM25) finds exact terms. Semantic search (embeddings) finds meaning. Hybrid uses both.
2. A bi-encoder is fast and rough. A cross-encoder is slow and accurate, so use it only on a short list.
3. Query enhancement fixes weak questions. Re-ranking fixes weak ordering. ANN indexes make search fast.
4. Nothing here has one right answer. Test every choice on a golden set.
5. If the question needs facts joined across documents, see [GraphRAG](./graphrag.md).

```mermaid
flowchart LR
    A["1. The map"] --> B["2. How search works"]
    B --> C["3. Choosing a method"]
    C --> D["4. Making results better"]
    D --> E["5. Making search fast"]
    E --> F["6. Tuning it"]
    F --> G["7. Beyond one search"]
```

## 1. The map: the retrieval pipeline end to end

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

| Step | What it does | Covered in |
| --- | --- | --- |
| Query enhancement | Fixes a short or vague query before search | [4.1](#41-query-enhancement-multi-query-expansion-and-hyde) |
| Pre-filter | Shrinks the search space using metadata (country, product, tenant) | [Retrieval at scale](./retrieval-at-scale.md#filtering-and-stale-documents) |
| Retrieve | Dense search, or hybrid dense plus sparse | [2](#2-how-search-works), [3](#3-choosing-a-method-the-retrieval-ladder), [5](#5-making-search-fast-knn-and-ann) |
| Post-filter | Removes what should not be shown: duplicates, empty chunks, old versions, restricted documents | [Retrieval at scale](./retrieval-at-scale.md#filtering-and-stale-documents) |
| Re-rank | Gives the shortlist a second, more careful ordering | [4.2](#42-two-stage-search-and-re-ranking) |
| Prompt rendering | Joins chunks and their metadata into one block, and checks the token budget | [Retrieval at scale](./retrieval-at-scale.md#prompt-rendering-and-the-token-budget) |

Pre-filtering runs **before** retrieval and post-filtering **after** it (both are covered in [retrieval at scale](./retrieval-at-scale.md#filtering-and-stale-documents)). They are separate steps, not one combined step. A pipeline does not always need every step, but you should be able to say why you dropped one.

**Practice advice he repeated:** build one simple pipeline, then change one thing in chunking and watch latency, cost and quality move. Chunking is learned by running it.

## 2. How search works

*Question this answers: what is happening inside each kind of search?* Learn the parts first (keyword, embeddings, the three encoder types), then section 3 shows how to choose between them.

### 2.1 Keyword search: grep and BM25

**Question this answers: how does keyword search score documents?** BM25 ("Best Matching 25", the 25 is the inventor's attempt number, not a parameter) ranks documents by keywords. Three ideas:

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

### 2.2 Embeddings

**Question this answers: what is an embedding, and how big should it be?**

Every semantic search in this note rests on one idea: turn text into numbers, so that a computer can measure how close two pieces of text are in **meaning**.

#### What an embedding is

An **embedding** is a list of numbers (a **vector**) that stands for a piece of text: a word, a sentence or a whole chunk. An **embedding model** produces it. Texts with similar meaning get vectors that are close together, and texts with different meaning get vectors that are far apart.

A toy example with three numbers (real models use hundreds):

| Text | Embedding (made-up) |
| --- | --- |
| "Apple stock rose 5%" | [0.12, 0.45, 0.88] |
| "Shares of the tech company went up" | [0.15, 0.41, 0.84] |
| "How to bake an apple pie" | [0.91, 0.07, 0.10] |

The first two share no words but their numbers are close, so they are close in meaning. The third shares the word "apple" with the first but its numbers are far away. That is why embeddings find meaning where keyword search finds only matching letters.

**What do the numbers mean?** Not categories. Dimension 1 is not "finance" and dimension 2 is not "sport". Each number is a learned value that only means something together with all the others. The instructor's picture: you are described by your age, city, job, hobbies and friends all at once, and no single fact is "you". In the same way, a vector is a point in a space with hundreds of axes (a **latent space**), and position in that space carries the meaning. Humans can only draw two or three axes, but the maths works the same in 768.

#### How the vector is made (simplified)

1. The text is split into **tokens** by the model's tokenizer.
2. A transformer encoder (BERT-style, no decoder) reads all the tokens together, so each token's meaning is adjusted by its neighbours ("bank" in "river bank" differs from "bank" in "bank loan").
3. The token outputs are combined (pooled) into **one vector for the whole text**. This is the standard bi-encoder setup. See [2.3](#23-bi-encoder-cross-encoder-and-late-interaction) for the alternative of keeping one vector per token. Step 3 and the pooling detail are my simplification of the standard design, not something the session spelled out.

The rules that follow from this:
- **Chunks and the query must use the same model**, so they sit in the same space. A 512-number vector from model A cannot be compared with a 768-number vector from model B, and two models with the same size still have different spaces.
- **A vector is a lossy summary.** Squeezing 500 tokens into one point loses detail. This is one reason chunk size matters (see [chunking](./chunking-and-ingestion.md#1-why-chunk)).

#### How closeness is measured

The usual measure is **cosine similarity**: the angle between two vectors, from -1 to 1, where 1 means pointing the same way (same meaning). It ignores vector length and compares direction. Dot product and Euclidean distance are alternatives, and many models are trained for one of them, so use the one the model recommends. With normalised vectors, cosine and dot product give the same ranking.

#### What differs between embedding models

| Property | What it means | Why you care |
| --- | --- | --- |
| **Dimensions** | Length of the vector (64, 128, 512, 768, 1024, and more) | More can capture more nuance, but costs storage and search time |
| **Maximum sequence length** | The most tokens the model reads at once | Text beyond it is cut off and never embedded. Chunks must fit (this truncation point is my addition) |
| **Vocabulary and tokenizer** | Which words and word pieces the model knows | Affects rare words, other languages and codes |
| **Training domain** | General web text, or medical, legal, finance, code | A general model can fail on a small, specialised data set |
| **Architecture** | The encoder design and size | Affects quality, speed and cost |
| **Languages** | Which languages it was trained on | A mostly English model can be weak on Hindi or Punjabi text |

There are tens of thousands of embedding models on Hugging Face. **How to pick:** start with any decent model near the top of the MTEB leaderboard for your language and domain, then compare two or three on your own golden set (see [section 6](#6-tuning-it-the-experiment-grid)). Do not choose by leaderboard rank alone.

#### How many dimensions?

More dimensions means more storage and slower search. A rough size (my arithmetic, not from the session): each number takes 4 bytes, so a 768-dimension vector is about 3 KB. Ten million chunks is about 30 GB for the raw vectors, before any index overhead. At 256 dimensions the same corpus is about 10 GB. See the sizing in [cohort session 2](./applied-ai-02-tool-use-and-rag.md#system-design-rag-over-10-million-documents).

**Matryoshka (MRL) models** are trained so that the first 64, 256, 512 and so on dimensions are each a good embedding on their own, like nested dolls. Smaller sizes are not an afterthought. Each size was optimised so it loses as little as possible. This is **not** cutting off the tail of an ordinary vector, which would drop information unevenly, because in a normal model no dimension is "more important" than another. PCA is a different method that reduces dimensions after the model is trained.

The decision is a trade-off you measure. Class example:

| Dimensions | Accuracy | Latency |
| --- | --- | --- |
| 1024 | 92% | 2 s |
| 768 | 91.4% | 1.8 s |

You decide whether 0.6 points of accuracy is worth the saving. Try smaller sizes until the accuracy dip hurts.

**Why one vector per document, not per token?** A normal model gives one vector per text because per-token vectors multiply storage and compute (500 tokens means 500 vectors). Late interaction models do keep per-token vectors, which is why they are accurate but heavy. See 2.3.

#### Common mistakes

- Embedding the query with a different model from the chunks.
- Assuming each dimension has a human meaning.
- Ignoring the maximum sequence length, so the end of long chunks is silently lost.
- Picking the biggest dimension size by default instead of testing a smaller one.
- Expecting embeddings to match exact codes or IDs. They capture meaning, not spelling. Use [keyword search](#21-keyword-search-grep-and-bm25) for those.

**Interview line:** "An embedding model maps text to a vector so that similar meaning means nearby points. I use the same model for chunks and queries, pick dimensions by measuring accuracy against latency and storage, and use Matryoshka models when I want to trade size for speed without retraining."

### 2.3 Bi-encoder, cross-encoder and late interaction

**Question this answers: why is one model more accurate than another, and what does it cost?**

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

## 3. Choosing a method: the retrieval ladder

*Question this answers: given a query, which search method do I use?*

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

## 4. Making results better

*Question this answers: how do I improve what the search returns, before and after it runs?*

### 4.1 Query enhancement: multi-query expansion and HyDE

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

### 4.2 Two-stage search and re-ranking

1. **Stage one, recall:** a cheap bi-encoder or lexical search over millions of documents returns a few hundred candidates.
2. **Stage two, precision:** a slower, more accurate cross-encoder re-orders those candidates and the top few go to the LLM.

Why re-rank? It is a second chance: the candidate got through the first filter, so it may be good, and the re-ranker looks at it together with the query. Do not run the cross-encoder on the whole corpus, because it is far too slow. Some teams cap how many candidates enter the re-ranker, but the instructor disliked that, since it can cut off a good result.

**Re-ranking with parent and child chunks.** Do not re-rank whole parents, because a big chunk dilutes the signal. The instructor's method:

1. Retrieve children (C12 from parent 1, C32 from parent 3). The parents they belong to are the candidates.
2. Split each candidate parent again into small pieces (C11, C12, C13 and C31, C32, C33) and re-rank those pieces against the query. Do not re-rank the whole parent document.
3. Re-order the parents by where their best piece lands. If C32 now outranks C12, parent 3 moves above parent 1.
4. Pass the parents, in the new order, to the LLM.

Parent 2 never appears because none of its children were shortlisted. Some teams re-rank only the pieces and stop. He prefers carrying the order back to the parents. To avoid re-chunking at query time, **store each parent already split into its pieces** (for example in Postgres), so a retrieved parent lets you fetch its pieces directly.

## 5. Making search fast: KNN and ANN

*Question this answers: how does the vector database search millions of vectors quickly?*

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

## 6. Tuning it: the experiment grid

*Question this answers: how do I pick settings, and know they work?* For how to score a whole RAG system see [RAG and agent evals](../evals/rag-and-agent-evals.md).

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

## 7. Beyond one search: agentic search and multi-hop

*Question this answers: what if a single search is not enough?*

- **Agentic search** gives the LLM retrieval tools in a loop (search, read, search again), as a coding agent does with grep. It costs latency and tokens, and it shines where one search is not enough.
- A **hop** means looking across documents. In a multi-hop benchmark (about 2,500 questions whose evidence spans several documents; each row has a query, answer, question type such as comparison, and an evidence list) the answer needs documents joined together.
- His demo ran BM25 with a small local model and showed the reasoning chain, streamed answer and evidence. The assignment: build a RAG pipeline on that data set using the retrieval algorithms, and compare them with and without query classification.
- **Graph RAG** (his short answer): build a knowledge graph of entities and relationships from the corpus, so retrieval can **walk** relationships instead of nearest-neighbour matching. Use it when documents hold real dependencies (reporting lines, organisations, billing links). Not for technical documentation where each page stands alone. You still need normal retrieval to choose where to start in a million documents, and its quality depends on how well the graph is built. The full topic was deferred, so see [GraphRAG](./graphrag.md) for the fuller note.

## 8. Practice project: biomedical question answering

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
| Why does BM25 saturate term frequency? | Repeating a word 20 times does not make a document 20 times more relevant |
| What does IDF do? | Down-weights words that appear in many documents and up-weights rare ones |
| Why is a cross-encoder more accurate than a bi-encoder? | Query and document tokens attend to each other, instead of being embedded separately into single vectors |
| Why not run a cross-encoder on everything? | It scores each pair at query time, so it is too slow. Shortlist first |
| What is hit at k? | The share of queries where a correct document appears in the top k |
| What is Matryoshka (MRL)? | Embeddings trained so smaller prefixes (64, 256, 768) each work well, so you trade accuracy for latency by choosing a size |
| How do you pick retrieval settings? | Golden set, grid of options, change one thing at a time, compare hit at k without calling the LLM, then weigh accuracy against latency and cost |

## Notes

- **Reordered** into learning order (map, how search works, choosing, improving, speeding up, tuning, beyond one search). The long-context argument moved to [when to use RAG](./when-to-use-rag.md#why-not-just-use-a-bigger-context-window), and the short diagnosis was replaced by a link to the evals note.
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
  - **Expanded section 2.2 (embeddings).** The class explanation (dimensions are not categories, latent space, same model for both sides, MRL and the 1024 vs 768 example, one vector per document) is kept. I added the toy three-number example, the how-it-is-made steps, the similarity-measure comparison, the model-properties table, the storage arithmetic (4 bytes per number) and the common mistakes. These are standard knowledge, not from the session, and the toy numbers are made up.
  - **Added by me:** the three-way encoder comparison table (including the late-interaction formula), the metric definitions (hit at k, MRR), the per-source merge note, and the grid steps. The accuracy ordering is his, with his own caveat that it depends on the corpus.
  - **Left out:** token types, caching prices and rate limits (put in [RAG and agent evals](../evals/rag-and-agent-evals.md)), the quiz answers, the LLM Wiki homework detail (he gave no content), and a student's custom "semantic gravity" score, which he did not endorse.
- **Left out:** career advice for a backend developer, the poll about building a toy vector database, logistics and reminders.

---

[RAG](./README.md) · [Home](../../README.md)
