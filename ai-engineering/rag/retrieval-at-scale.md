# Retrieval at scale: filtering, latency, sharding, caching and permissions

**Source:** FDE course, Sept 19 enterprise retrieval session (pre and post filtering, partitioning, hot shards, caching, escalation) by Sameer Dubey, with the advanced RAG sessions by Rutvik Acharya.

**You are here:** stage 5 of 8 in the [RAG flow](./README.md#the-flow). Before this: [retrieval](./retrieval.md). Next: [GraphRAG](./graphrag.md), then [evals](../evals/rag-and-agent-evals.md).

The query-time half of RAG, part two: **how to keep retrieval fast, fresh and safe when the corpus is large and shared.** It follows [retrieval](./retrieval.md) (which search method) and precedes [GraphRAG](./graphrag.md).

```mermaid
flowchart LR
    A[Filtering and stale documents] --> B[Prompt rendering and token budget]
    B --> K[KNN and ANN]
    K --> C[Latency question: 150 ms to 4 s]
    C --> D[Sharding and hot shards]
    D --> E[Caching safely]
    E --> F[Escalation and permissions]
```

## Filtering and stale documents

```mermaid
flowchart LR
    U[User and query] --> PF[Pre-filter: tenant, permission, version, date]
    PF --> SR[Search: lexical, semantic, hybrid]
    SR --> POF[Post-filter: drop old versions, low scores]
    POF --> RR[Re-rank]
    RR --> LLM[LLM with the top chunks]
```

- **Pre-filtering** applies metadata conditions before or inside the search: tenant, permissions, document type, date. Use it for anything that must never be returned (permissions) and to narrow the candidates. **Why it matters for scale:** with 10 million chunks, a query about product X200 in India may only need the 80,000 chunks with that metadata. Without pre-filtering the search space is all 10 million.
- **Post-filtering** removes results after search. It is simpler, but it can leave you with fewer than k results and it must never be the only permission check. His example: a harmless "what are the leave policies?" returns the CXO leave document or restricted ESOP terms, because pre-filtering was missing a condition. Post-filtering on a "senior management only" metadata tag catches it. The interview answer is **both**: pre-filter on identity and access, then post-filter as a safety net.
- **Pre-filtering has limits.** You cannot enumerate every condition before searching, so some unwanted chunks get through. That is the reason for the post-filter.
- **What a post-filter checks:** duplicates, empty or malformed chunks, restricted documents, and each document's version against an authoritative document registry.
- **The stale document problem.** A policy is updated and the new file is uploaded without deleting the old one. Both versions now answer queries. Fix it by storing a version or date in metadata, deleting the old version when it is replaced, or filtering to the latest version after retrieval. Some vector databases give you tools to list and manage record IDs (Pinecone does). Others, such as pgvector, need custom logic.
- **When you want both versions:** a question like "compare the new policy with the old one" needs the older document. Keep both and tag each with its version.
- **Why add metadata at all:** see [chunking and ingestion](./chunking-and-ingestion.md#4-metadata).

## Prompt rendering and the token budget

The last step before the model. Combine the shortlisted chunks into one block of text **with their metadata**, so the answer can cite links and sources. Then check the **token budget**. If chunks 1, 7 and 8 come to 11,000 tokens and the budget is 8,000, cut by:

- lowering top-k and dropping the weakest chunks
- keeping the top three as they are and **summarising** the rest
- compressing line by line, not summarising the whole text
- (He mentioned another compression technique but could not recall its name.)

Always monitor the budget. The prompt then goes to a chat template: system instructions, the rendered context, then the user's question.

## Exact versus approximate search: KNN and ANN
*Question this answers: how does the vector database search millions of vectors quickly?* This is the foundation for step 5 of the latency answer below, so read it first.

The search method inside the vector database.

- **KNN (exact):** compare the query with every vector, sort, take the top k. It is the most accurate, because nothing is skipped, but it gets slow and costly as the corpus grows.
- **ANN (approximate):** a smarter search that looks at a small fraction of the vectors and accepts a small drop in accuracy for a large gain in speed and memory. At ten million documents it can mean seconds versus tenths of seconds.

| Index | How it works | Strength | Risk |
| --- | --- | --- | --- |
| HNSW (hierarchical navigable small world) | Builds layers of vectors, sparse at the top, dense at the bottom. Start at the top, jump to the nearest point, move down a layer, repeat | Very fast, strong recall | Uses a lot of memory. The nearest region can be missed |
| IVF (inverted file index) | Cluster the vectors first. At query time find the nearest cluster centres (centroids) and search only those clusters | Fast, simple | If two clusters are close, the answer may sit in a cluster you skipped |
| Product quantization (PQ) | Compress each vector into a shorter code | Smaller memory, faster | Lower accuracy |

Tune the number of layers, clusters and clusters probed against your own recall and latency targets. The session's rough figure was 85 to 90% or better of exact accuracy at a fraction of the cost, but treat that as a ballpark: real recall depends on the settings.

### The three index types in plain words

All three answer the same question: how do I avoid comparing the query with every vector? They use different tricks. (The pictures and numbers below are my explanation, not from the session.)

#### HNSW: a map with highways and local roads

- **Name:** hierarchical navigable small world. Think "a layered graph".
- **Picture:** travelling to a street in a distant city. You take a highway (few stops, big jumps) to the right region, then main roads, then local streets to the exact door. You never visit every street.
- **How it works:** every vector is a point linked to a handful of its nearest neighbours. The points are stacked in layers. The top layer holds only a few points with long links, and the bottom layer holds all of them with short links. A query enters at the top, hops to whichever linked point is closest to the query, and when it cannot get closer drops one layer down and repeats. At the bottom it has landed next to the true neighbours.
- **Settings you tune:** how many links each point has, and how wide the search is at build time and at query time. Wider means better recall and slower answers.
- **Strength and risk:** very fast with good recall, which is why it is the common default. But the links are stored in memory on top of the vectors, so it needs a lot of RAM. And a greedy walk can stop at a point that is close but not the closest.

#### IVF: a library with sections

- **Name:** inverted file index.
- **Picture:** a library sorted into sections (cooking, history, science). Given a question about volcanoes you go to the science and geography sections and ignore the rest.
- **How it works:**
  1. **Build:** group all vectors into clusters (say 1,000) so that similar vectors sit together. Each cluster has a centre point, the **centroid**.
  2. **Query:** compare the query only with the 1,000 centroids, pick the few nearest (say 10), and search only the vectors in those clusters.
- **Settings you tune:** how many clusters to make, and how many to check per query (often called nprobe). Checking more clusters means better recall and slower answers.
- **Strength and risk:** simple, fast and cheaper on memory than HNSW. The risk is the boundary: if the query lies between two clusters, the best match may sit in a cluster you skipped.
- **Example:** 10 million vectors in 1,000 clusters is about 10,000 per cluster. Checking 10 clusters means comparing about 100,000 vectors, a hundred times fewer than the full 10 million. (Illustrative numbers.)

#### Product quantization (PQ): a compressed copy

- **Picture:** storing a photo as a small thumbnail so a million photos fit on the disk. You lose detail but keep the gist.
- **What it solves:** a different problem from the other two. HNSW and IVF decide **where to look**. PQ makes **each vector smaller**, so more fit in memory and each comparison is quicker.
- **How it works:**
  1. Cut each vector into pieces, for example a 768-number vector into 96 pieces of 8 numbers.
  2. For each piece position, learn a small **codebook** of typical patterns (say 256).
  3. Replace each piece with the number of its closest pattern (one byte).
  4. The vector is now 96 bytes instead of about 3,000. Distances are estimated from the codes.
- **Strength and risk:** about 30 times smaller (illustrative), so a corpus that needed many machines may fit in far fewer. The cost is accuracy, because the stored vector is only an approximation.
- **Often combined:** IVF decides which clusters to look in, and PQ compresses the vectors inside them (written IVF-PQ). A common pattern for very large corpora.

#### Which one to pick

| Situation | Reasonable first choice |
| --- | --- |
| Enough RAM, want speed and high recall | HNSW |
| Large corpus, memory is tight | IVF, or IVF with PQ |
| Huge corpus, cost is the main issue | PQ (compression) combined with IVF |
| Not sure | Start with the vector database's default, measure recall and latency, then change one setting at a time |

This table is a rule of thumb of mine. Always confirm with recall and latency on your own data.

**Interview line:** "Exact search is the accuracy ceiling but does not scale. ANN indexes like HNSW trade a point or two of recall for large speed and memory savings, and I tune them against recall and latency targets."

## Interview question: latency grew from 150 ms to 4 s as chunks went from 1M to 100M

### The question in plain words

> "Your RAG system answered in 150 ms when it held 1 million chunks. The company grew, it now holds 100 million chunks, and answers take 4 seconds. What do you do?"

Know the numbers first: the data grew **100 times**, and latency grew about **27 times** (150 ms to 4,000 ms). Latency did not grow in step with the data, which tells you the cost is not one thing. It is several things that all get worse together. (The 27 times is my arithmetic.)

### Why it gets slow (my explanation, not from the session)

| What grows with the corpus | Effect |
| --- | --- |
| Vectors to compare | Each query has more candidates to score. Exact search grows in direct proportion, and even ANN gets slower and less accurate |
| Memory | An index that fit in RAM on one machine may now spill to disk or span machines, and disk is far slower than RAM |
| Candidates returned | To keep recall, teams raise top-k, which makes re-ranking and prompt building slower too |
| Skewed traffic | Some nodes get most of the queries (hot shards) |

**The core idea of the answer: stop searching 100 million chunks for every query.** Each step below either shrinks the part of the corpus a query touches, or makes each search cheaper.

### What not to say

- "Add multi-query expansion" or "add a re-ranker": each adds an LLM call or a model pass, so latency gets **worse**.
- "Just add pre-filtering": the right start, but it is one of seven steps, so it is not the whole answer. Many candidates fail by stopping there.

### The answer, step by step

```mermaid
flowchart TD
    Q[Query] --> R["1. Query router: who is asking, which filters apply"]
    R --> NS["2. Partition: choose the namespace or tenant"]
    NS --> MF["3. Metadata filter inside the namespace"]
    MF --> HY["4. Hybrid search with small candidate sets"]
    HY --> ANN["5. Tuned ANN index"]
    ANN --> HS["7a. Hot shard management"]
    HS --> CA["7b. Safe caching"]
```

Steps 1 to 3 **shrink the search space** (the biggest win). Steps 4 and 5 **make each search cheaper**. Steps 6 and 7 **protect what you gained**.

| # | Step | What you do | Why it cuts latency |
| --- | --- | --- | --- |
| 1 | **Query routing** | Work out who is asking (the **backend's** job, from the login, not an LLM's) and which filters apply (country, year, department, document type). Use **rules and regular expressions, not an LLM**, because an LLM adds latency | Costs almost nothing, and everything after it depends on it. Frequent queries use known keywords anyway |
| 2 | **Partitioning (namespaces or tenants)** | Keep one large index but split it into namespaces such as India x 2025 x HR. A query searches only its namespace | A query touches one slice, not 100 million |
| 3 | **Metadata filtering** | Inside the namespace, apply the filters the router chose (for example "policy documents on parental leave") | Shrinks the slice further |
| 4 | **Hybrid retrieval, only after pre-filtering** | Take 20 dense and 20 sparse candidates and combine them, instead of 100 dense (see [what this means](#what-take-20-dense-and-20-sparse-instead-of-100-dense-means)) | Fewer candidates to merge and re-rank. On its own, hybrid does not fix latency, it only helps accuracy |
| 5 | **ANN index tuning** | HNSW and IVF have parameters, and HNSW has several variants | Trades a little recall for a large speed gain. The detail was promised for a later session. See [KNN and ANN](#exact-versus-approximate-search-knn-and-ann) |
| 6 | **Do not cap the candidates** entering the re-ranker | Keep the cap off | He dislikes it, because a cap can cut off a good result. Fix the earlier steps instead |
| 7 | **Hot shards and caching** | Covered in the next two sections | Stops one node becoming the bottleneck, and skips repeat work |

### Terms in plain words

These are the steps people find hardest. Each has a picture, an example and what to remember.

#### Partitioning (namespaces or tenants), step 2

- **Picture:** a library with one huge room versus a library with labelled rooms (HR, Finance, Legal). To find a leave policy you walk into the HR room, not search every shelf.
- **What it is:** the vector database keeps one index, but every chunk is stored under a **namespace** label, for example `india-2025-hr`. A query names its namespace and the database searches only that part. The word **tenant** means the same mechanism used for a customer, company or business unit.
- **Example:** 100 million chunks are split into 400 namespaces of about 250,000 chunks each. An India HR question searches 250,000 vectors, not 100 million. (Illustrative numbers.)
- **Namespace versus metadata filter:** a namespace is a hard wall chosen before the search, so the other rooms are never touched. A metadata filter (step 3) is a condition checked inside the room, such as `document_type = policy`. Use namespaces for the big, stable splits (country, tenant, year) and filters for finer conditions.
- **Why it also matters for security:** a US employee's queries are only allowed to hit US namespaces, so a mistake in the prompt cannot leak India data.
- **Remember:** the router (step 1) picks the namespace from the user's login and query. The partitions should follow the queries you really get.

#### ANN index tuning, step 5

- **Picture:** finding a book. Exact search reads every title in the library. Approximate search uses the signs on the shelves, which gets you to the right area very fast, but you might walk past a book that was filed oddly.
- **What it is:** **ANN** (approximate nearest neighbour) is the search method inside the vector database. It skips most vectors and accepts that it may very occasionally miss the true best match. An index such as **HNSW** (a layered graph of vectors) or **IVF** (vectors grouped into clusters) makes this work. Full explanation in [KNN and ANN](#exact-versus-approximate-search-knn-and-ann).
- **What "tuning" means:** these indexes have settings that trade speed against recall. In HNSW, for example, you choose how many neighbours each point links to and how wide the search goes at query time. In IVF you choose how many clusters exist and how many of them to check. Wider search means better recall and slower answers.
- **Example:** you test on your golden set. Checking 5 clusters gives 88% recall in 30 ms. Checking 20 clusters gives 96% recall in 90 ms. You pick the setting that meets your recall target at the latency you can afford. (Illustrative numbers.)
- **Remember:** the defaults are rarely tuned for your data, and the right setting changes as the corpus grows. The instructor promised the HNSW detail for a later session, so the exact parameters are not in these notes.

#### Hot shards and caching, step 7

- **Picture:** a supermarket where every customer queues at till 3 while tills 1, 2 and 4 are empty. That one busy till is the **hot shard**.
- **Shard:** at 100 million chunks the index no longer fits on one machine, so it is cut into pieces (**shards**) on different machines. A query goes to the shards that hold its data.
- **Why one becomes hot:** after filtering, the matching records often sit on a single shard. If a quarter of all questions are about the India travel policy, one shard gets 25% of the traffic while the others idle. That shard sets your slowest latency.
- **Fixes:** give that shard more CPU, put the popular records on a dedicated shard on purpose, replicate it, or rebalance the data. Details in [the next section](#scaling-sharding-and-hot-shards).
- **Caching:** store the result of a repeated question so the second time skips the search. In RAG you cache the **question and the retrieved chunks**, never the final answer, and the cache key must include the user, tenant and permissions so nobody gets someone else's data. Details in [caching safely](#caching-safely).
- **Remember:** hot shards are a **traffic** problem (uneven load), and caching is the cheapest cure for repeated traffic. They sit together in step 7 for that reason.

#### What "take 20 dense and 20 sparse instead of 100 dense" means

- **Dense search** is the vector search: it returns the chunks whose embeddings are closest to the query (meaning match).
- **Sparse search** is keyword search such as BM25: it returns the chunks that share the query's words (exact-term match).
- **Before:** one search, dense only, asked for the top 100 chunks.
- **After:** two searches, each asked for only the top 20: 20 from dense and 20 from sparse. You merge the two lists (for example with reciprocal rank fusion, see [the ladder](./retrieval.md#3-choosing-a-method-the-retrieval-ladder)) and keep the best few. After removing chunks that appear in both lists you have at most 40.
- **Why it can be faster:** asking an ANN index for 20 results is cheaper than asking for 100, because it checks fewer candidates. The keyword search runs on an inverted index and is cheap. Then the merge and the re-ranker see 40 chunks, not 100.
- **Why accuracy does not collapse:** the two methods fail in different ways (dense misses exact codes, sparse misses paraphrases). A chunk that one method ranks 30th, the other may rank 3rd, so the union of two short lists often holds the right chunk.
- **Worked example:** the query is "error 403 on the payments endpoint". Dense top 20 brings chunks about authorisation problems in general. Sparse top 20 brings the chunks that literally contain "403". The merged list puts the chunks that mention 403 and payments near the top.
- **Caveats:** the numbers 20 and 100 are an example, not a rule, so tune them on your golden set. Hybrid does not fix latency by itself. It only works as part of the plan, after the pre-filter has already shrunk the search space. This explanation is mine, and the instructor gave only the 20 and 100 figures.

### A worked example of steps 2 and 3 (partition sizes)

Choose partitions from the queries you really get and from the partition sizes. Suppose you have 100 million chunks.

| Partition plan | Result |
| --- | --- |
| Country x year | Say 13 million chunks in the biggest slice. Most queries search a slice that still has millions of vectors |
| Country x year x department | Splits into, say, a 12 million and a 1 million slice. The instructor's example: this is more useful than one 13 million country x year slice, because queries are routed to the slice that matches their department |

The finer split is more useful because the typical query lands in a **small** partition. The sizes here are illustrative. Check them against your own data, because a partition that is too fine leaves you with many tiny indexes to maintain.

**A tenant is also about access.** A US employee must not be allowed to read the India namespace. So partitioning gives you two things at once: speed and permission boundaries. See [permissions](#keeping-the-wrong-answer-out-escalation-and-permissions).

### How to say it in an interview

1. Name the problem: the data grew 100 times, so a single search over everything is the cost.
2. Say you will shrink what each query searches: route, partition, filter.
3. Make each search cheaper: small hybrid candidate sets, a tuned ANN index.
4. Protect it: handle hot shards, cache chunks safely.
5. Say what you would **not** do (more LLM calls, or a capped re-ranker), and that you would measure latency per step to see which one helps.

**Interview line:** "I would stop searching the whole corpus. Route the query with rules, search only its namespace, filter by metadata, keep the hybrid candidate sets small, tune the ANN index, then handle hot shards and cache the retrieved chunks. I would not add an LLM step, because every extra call adds latency."

## Scaling: sharding and hot shards

A hundred million documents cannot sit on one server, so the vector index is split across nodes (**sharding**). Each shard holds part of the vectors.

**A hot shard** happens when most queries land on the same shard. That node becomes the bottleneck, and the rest idle. It is a favourite scaling question in enterprise RAG interviews.

Ideas discussed:

- **Give the hot shard more resources.** Add CPUs to the shard that most queries hit. He prefers CPUs over GPUs for this, because GPUs add overhead, though a FAISS-style engine can use them. Splitting the shard into more nodes is extra overhead.
- **Why would queries hit one shard if you search all of them?** Because after pre-filtering, the matching records live on one shard. If 25 percent of questions (for example the travel policy in India) are answered by the same 10,000 records, **put those records on a shard on purpose** and give it extra resources. This is **intentional sharding**. Everything flows out of pre-filtering.
- **Cache frequent questions safely**, next section.

Common general fixes I would add: replicate the hot shard, rebalance data across shards, and choose the shard key so related documents do not all land together. See also the [semantic cache section](./applied-ai-02-tool-use-and-rag.md#query-rewriting-hyde-and-semantic-caching) and the [10 million document design](./applied-ai-02-tool-use-and-rag.md#system-design-rag-over-10-million-documents).

**Interview line:** "A hot shard is skewed traffic on one node. I give it more resources, shard the popular records onto it on purpose, replicate or rebalance, and cache the retrieved chunks with a permission-aware key, so the model still answers per user."

## Caching safely

A three-step interview trap, and the reason this is more than "add a cache":

1. "I would cache." Then: what if the user words the question differently (`What is the travel reimbursement policy` versus `What is our travel reimbursement policy`)? The hash changes and you miss.
2. "I would map similar questions with an LLM." Then: an LLM adds the overhead you wanted to avoid, and a near match is not an exact match.
3. **His answer: show the frequent questions as clickable widgets** (like the suggested questions in WhatsApp chats). The user clicks instead of typing, so the cached question is exactly the same text. You can also pre-create about ten paraphrases of an important question and hash each one to the same entry.

**Match exactly, not approximately.** A hit must be an exact key match. Otherwise it is a miss and you run the pipeline.

**What to cache: the query and the retrieved chunks, not the final answer.** If you cache the answer, a US employee asking about India gets the cached India answer. Caching chunks lets the model still answer in a fresh, natural tone, and the permission check still runs. But even this is wrong if the key is only the question. **Hash all of these together:** tenant ID, user ID, permission version, the resolved question, the validated filters, and the corpus version. Change any of them and the key changes, so a user never gets another tenant's chunks, or chunks from an older corpus. A tenant ID is like a namespace ID.

An alternative raised in class: detect intent and show a stored answer directly. It is cheaper, but it fails when the answer depends on country or permission, so use it only for questions whose answer is the same for everyone.

## Keeping the wrong answer out: escalation and permissions

A student's customer-support pipeline auto-answered an account-balance question because a document told the model where to check, and an intent classifier missed some tickets.

- **Do not put it in the index** if you want it escalated. The model answered because the chunk was there. If you must keep such a document, add an explicit "escalate to a human" step to it (chunk enrichment).
- **Put an agent or router in front** that decides whether to call RAG at all. Use a **rule or LLM router**, not a small trained intent classifier. A classifier at 86 to 87 percent accuracy is wrong about 13 percent of the time, which is too often for escalation.
- **Permissions are not a prompt.** Enforce them at namespace, tenant, principal (user or group) and metadata level. Do not rely on the model to withhold. Mask sensitive data before it is indexed.
- **Inconsistent answers for the same ticket** (answers flip between runs): first fix the prompt. Break the decision into a rubric (assess four or five parameters, score each, then combine the scores), instead of asking "escalate or not?" in one step. Then check whether retrieval returns different chunks across runs.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Pre-filter or post-filter? | Pre-filter for permissions and narrowing. Post-filter for cleanup like old versions. Never rely on post-filtering for security |
| How do you stop old policy versions appearing? | Version metadata, delete the old record on replacement, or filter to the latest. Keep both only if comparison is needed |
| What is a hot shard and how do you handle it? | Most queries hit one shard. Add resources to it, shard the popular records onto it on purpose, replicate or rebalance, and cache chunks safely |
| KNN vs ANN? | KNN compares with every vector. ANN checks a small part for speed, at a small accuracy cost |
| Why still call the LLM for a cached question? | The answer depends on tenant, permission, version and country, and the model gives a natural reply |
| What does pre-filtering do for scale? | Cuts the search space, for example from 10 million chunks to 80,000 for one product and country |
| Why post-filter if you pre-filtered? | You cannot predict every condition. Post-filter drops duplicates, old versions and restricted chunks |
| Latency rose from 150 ms to 4 s at 100M chunks. What changes? | Route the query by rules, partition into namespaces, filter by metadata, use hybrid only after filtering, tune the ANN index, manage hot shards, cache safely. More LLM calls make it worse |
| What goes into a safe cache key? | Tenant, user, permission version, resolved question, validated filters and corpus version. Cache the chunks, not the answer |
| Why not cache by similar question? | Similar is not exact, and matching with an LLM adds latency. Offer frequent questions as clickable widgets |
| An account question gets auto-answered. Fix? | Keep that content out of the index, route first with an agent or rules, enforce permissions in the data layer, not the prompt |

## Notes

- **KNN and ANN moved here** from the retrieval note, because ANN is about speed at scale and the latency answer depends on it. Corrections: "ANN accuracy is equal or lower than KNN" is right, and the "95% to 90%" figure was loose, so I called it a ballpark. The ANN parameter details (three HNSW variants, parameters) were promised for a later session and are not included. The plain-words section on HNSW, IVF and PQ, with its pictures, step lists and illustrative numbers, is my addition from standard knowledge.
- **Split from** the former single retrieval note. The search-method material stays in [retrieval](./retrieval.md).
- **Corrections to what was said.**
  - A hot shard was explained as a node that most queries hit. It can also come from uneven data, so I listed the standard fixes.
- **Gaps in the sources.**
  - A compression technique for the token budget was mentioned but not named in the session, so I did not name it.
  - The earlier recording of this session was partial. The full Sept 19 recording fills the gap.
- **Added from the Sept 19 session, with corrections:**
  - **Cache the answer or the chunks?** The earlier text here said to serve a cached answer. The instructor was clear that you cache the **query and the chunks**, never the final answer, because the answer depends on who asks. I corrected the earlier text.
  - **Post-filtering as a permission check.** The instructor presented post-filtering as the fix for a restricted document leaking. That works as a safety net, but permissions belong in pre-filtering and in the data layer. I kept both and said so.
  - **"Use CPUs, not GPUs."** A hot shard is a resource issue. Which is better depends on the engine (FAISS can use GPUs). I kept his preference as a preference.
  - **"Pinecone gives you log IDs for versioning."** I read this as Pinecone's ability to list record IDs, which helps you find old versions. The transcript was unsure of the name.
  - **Added by me:** the scaling diagram, the table of steps, the budget-cutting list order, and the extra Q&A rows. The 150 ms to 4 s answer is his, in his order. I added the plain-words restatement, the 100 times versus 27 times arithmetic, the why-it-slows-down table, the what-not-to-say list, the step table with its reasons and the plain-words explainer with its analogies and illustrative numbers, the illustrative partition sizes (the 13 million versus 12 million and 1 million example is his, the rest is mine).
  - **Left out:** attendance and office-hours remarks, the US debt analogy used to explain HyDE, the A/B-testing jobs aside, and the discussion of the graph RAG interview, which he deferred.

---

[RAG](./README.md) · [Home](../../README.md)
