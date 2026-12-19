# Retrieval at scale: filtering, latency, sharding, caching and permissions

**Source:** FDE course, Sept 19 enterprise retrieval session (pre and post filtering, partitioning, hot shards, caching, escalation) by Sameer Dubey, with the advanced RAG sessions by Rutvik Acharya.

**You are here:** stage 5 of 9 in the [RAG flow](./README.md#the-flow). Before this: [retrieval](./retrieval.md). Next: [taxonomy and hierarchical retrieval](./taxonomy.md), then [GraphRAG](./graphrag.md).

## Why this note exists

[Retrieval](./retrieval.md) taught how to find the right chunks. That is enough for a small demo. With millions of documents and many users, three new things go wrong:

| Problem | What you see | Where it is fixed |
| --- | --- | --- |
| **Slow** | An answer that took 150 ms now takes 4 s | Stops 1, 2, 3 and 6 |
| **Wrong** | An old policy version, or two versions at once, answers the question | Stop 4 |
| **Leaky** | A user sees a document they must not see | Stops 1, 2 and 4 |

## The path of one query

Read the note as the journey of one question, for example "how many days of parental leave do I get?" Each box is a section below.

```mermaid
flowchart TD
    Q[Question] --> S1["1. Route and partition: who is asking, which namespace"]
    S1 --> S2["2. Pre-filter: permission, version, date"]
    S2 --> S3["3. Search: find the closest chunks"]
    S3 --> S4["4. Post-filter and guard: old, duplicate, restricted"]
    S4 --> S5["5. Build the prompt within the token budget"]
    S5 --> LLM[LLM answers]
    S6["6. Run it on many machines: shards and cache"] -.supports.-> S3
```

Stop 7 is the classic interview question that uses all of the above.

## 1. Route and partition

- **Why:** searching 100 million chunks for every question is slow, and a US employee must never search India's documents.
- **What:** work out who is asking and which part of the data they need, then search only that part.
- **Where:** first, before any search.

### Routing

Work out who is asking (the **backend's** job, from the login, not an LLM's) and which filters apply (country, year, department, document type). Do it with **rules and regular expressions, not an LLM**, because an LLM adds latency. The frequent queries use known keywords anyway.

### Partitioning (namespaces or tenants)

- **Picture:** one huge library room versus labelled rooms (HR, Finance, Legal). To find a leave policy you walk into the HR room.
- **What it is:** the vector database keeps one index, but every chunk is stored under a **namespace** label, for example `india-2025-hr`. A query names its namespace and only that part is searched. **Tenant** is the same mechanism used for a customer, company or business unit.
- **Example:** 100 million chunks split into 400 namespaces of about 250,000 each. An India HR question searches 250,000 vectors, not 100 million. (Illustrative.)
- **Access:** a US employee's queries may only hit US namespaces, so a mistake in the prompt cannot leak India data. See [permissions](#permissions-and-escalation).

**Choosing the partitions.** Use the queries you really get and the partition sizes. With 100 million chunks:

| Partition plan | Result |
| --- | --- |
| Country x year | Say 13 million chunks in the biggest slice. Most queries still search millions of vectors |
| Country x year x department | Splits into, say, a 12 million and a 1 million slice. The instructor's example: this is more useful, because queries are routed to the slice that matches their department |

A finer split helps because the typical query lands in a **small** partition. Too fine leaves many tiny indexes to maintain. Check the sizes against your own data.

## 2. Pre-filter

- **Why:** to narrow the candidates further, and to remove what must never be returned.
- **What:** metadata conditions applied before or inside the search: tenant, permissions, document type, date, version.
- **Where:** inside the namespace, before or during the search.

**Effect on scale:** with 10 million chunks, a question about product X200 in India may only need the 80,000 chunks with that metadata. Without pre-filtering the search space is all 10 million.

**Namespace or metadata filter?** A namespace is a hard wall chosen before the search, so other rooms are never touched. A metadata filter is a condition checked inside the room, such as `document_type = policy`. Use namespaces for big, stable splits (country, tenant, year) and filters for finer conditions.

**Limit:** you cannot list every condition in advance, so some unwanted chunks get through. That is why there is a [post-filter](#4-post-filter-and-guard).

**The opposite failure: a filter that is too narrow.** A topic filter such as `category = home_loan` also removes a parent document that applies, such as a Secured Loan Policy covering every secured product. The retriever never sees it. Include the parent categories, or boost by category instead of filtering. See [taxonomy and hierarchical retrieval](./taxonomy.md#1-the-problem-a-filter-that-hides-the-answer). Permissions stay hard filters either way. For why chunks carry metadata at all, see [chunking and ingestion](./chunking-and-ingestion.md#4-metadata).

## 3. Search

- **Why:** this is the step that finds the chunks, and the one that slows down and runs out of memory as data grows.
- **What:** the vector database compares the question's vector with stored chunk vectors. Keyword search can run alongside it.
- **Where:** after filtering. The choices here change only **how the database searches**. Chunking, embedding model and LLM stay the same.

**The story in one line:** exact search is correct but too slow and too big at scale. **IVF and HNSW fix "too slow". PQ fixes "too big".**

### 3.1 Exact search (KNN) and why it breaks

**KNN** compares the question with **every** vector, sorts them and takes the top k. Nothing is skipped, so it is the most accurate.

Take 100 million chunks with 768-number vectors (my arithmetic, 4 bytes per number):

| Problem | What it looks like |
| --- | --- |
| **Too slow** | Every question does 100 million comparisons |
| **Too big** | The vectors alone are about 300 GB, and fast search wants them in RAM |

For a few thousand chunks neither matters, so **use exact search**. The rest of this stop is for large corpora.

### 3.2 Fixing "too slow": ANN, with IVF or HNSW

**ANN (approximate nearest neighbour)** looks at only a small fraction of the vectors. You give up a little accuracy (**recall**, the share of the true top results you still find) for a large gain in speed. At ten million documents it can mean tenths of seconds instead of seconds. An **index** is the structure built at ingestion that says which vectors to skip.

**IVF (inverted file index): skip whole groups.**
- **Picture:** a library with sections. For a question about volcanoes you search science and ignore cooking.
- **Build:** group similar vectors into clusters, each with a centre point (**centroid**).
- **Query:** compare the question with the centres, pick the nearest few clusters, search inside those.
- **Example:** 100 million vectors in 10,000 clusters is about 10,000 each. Checking 20 clusters means about 200,000 comparisons plus 10,000 for the centres. (Illustrative.)
- **Catch:** if the best match sits in a cluster you did not check, you miss it.

**HNSW (hierarchical navigable small world): follow links.**
- **Picture:** highway, then main road, then local street. You never visit every street.
- **Build:** link each vector to some near neighbours, in layers. The top layer has few points and long jumps, the bottom has all points and short steps.
- **Query:** start at the top, keep moving to the linked point closest to the question, drop a layer when you cannot get closer.
- **Catch:** the links take extra memory. It makes search **faster, not smaller**.

**Tuning.** Both have settings that trade speed against recall: in IVF how many clusters to check, in HNSW how many links each point has and how wide the search goes. Test on your golden set. For example, checking 5 clusters gives 88% recall in 30 ms and checking 20 gives 96% in 90 ms (illustrative), and you pick the one that meets your target. Defaults are rarely right for your data, and the right setting changes as the corpus grows. The instructor promised the HNSW parameters for a later session.

### 3.3 Fixing "too big": product quantization (PQ)

PQ does **not** decide which vectors to skip. It stores a **smaller copy** of each vector.

- **Picture:** a thumbnail of a photo. Small, a bit blurry, still recognisable.
- **How:** cut the 768 numbers into 96 pieces. For each piece keep only the ID of the closest pattern from a list of 256 learned patterns. One ID is one byte.
- **Result:** about 3,000 bytes become 96, so 300 GB becomes about 10 GB. (My arithmetic, without index overhead.)
- **Catch:** distances are now estimates. A common repair is to fetch the top 100 using the small copies, then **re-score those 100 with the full vectors** kept on disk.

Because it solves a different problem, you **combine** it: **IVF-PQ** uses IVF to choose clusters and PQ to shrink what is inside them.

### 3.4 Which one, when

```mermaid
flowchart TD
    A{Is exact search already fast enough?} -->|Yes: small corpus| K[KNN, exact search]
    A -->|No| B{Do the vectors and graph fit in RAM at a cost you accept?}
    B -->|Yes| H[HNSW]
    B -->|No| C[IVF with PQ, then re-score the shortlist]
```

| | IVF | HNSW | PQ |
| --- | --- | --- | --- |
| Solves | Too slow | Too slow | Too big |
| How | Search a few clusters | Walk a layered graph | Compress each vector |
| Memory | Low extra | High extra | Much lower |
| Use it when | Large corpus, memory matters | You want speed and high recall and have RAM | Vectors no longer fit affordably |

In practice you mostly choose a setting, not write an algorithm. pgvector offers HNSW and IVF indexes, the FAISS library offers IVF-PQ, and managed services may choose for you. The session's rough figure was 85 to 90% or better of exact accuracy at a fraction of the cost, but treat that as a ballpark.

**Interview line:** "Exact search is accurate but does not scale in time or memory. HNSW or IVF cut the number of comparisons, PQ cuts the memory per vector, and I tune them against recall and latency targets."

### 3.5 Hybrid: 20 dense and 20 sparse instead of 100 dense

- **Dense search** is the vector search above (meaning match). **Sparse search** is keyword search such as BM25 (exact-term match).
- **Before:** one dense search for the top 100 chunks.
- **After:** two searches for the top 20 each. Merge the lists (for example with reciprocal rank fusion, see [the ladder](./retrieval.md#3-choosing-a-method-the-retrieval-ladder)). Chunks in both appear once, so you have at most 40.
- **Why it can be faster:** asking an ANN index for 20 results is cheaper than asking for 100, keyword search on an inverted index is cheap, and the merge and re-ranker then see 40 chunks, not 100.
- **Why accuracy holds:** the two miss different things. A chunk one method ranks 30th, the other may rank 3rd. For "error 403 on the payments endpoint", dense returns general authorisation chunks and sparse returns chunks that literally contain "403".
- **Caveats:** 20 and 100 are examples, so tune them. Hybrid does not fix latency by itself. It helps only after the pre-filter has shrunk the search space. The instructor gave the figures, and the explanation is mine.

## 4. Post-filter and guard

- **Why:** the pre-filter cannot predict everything, and a wrong chunk in the prompt becomes a wrong or leaked answer.
- **What:** checks on the returned chunks, plus rules about what goes into the index at all.
- **Where:** after search, before re-ranking and the prompt.

### Post-filter

It removes results after search: duplicates, empty or malformed chunks, restricted documents, and versions that do not match an authoritative document registry. It is simple, but it can leave you with fewer than k results and it must **never be the only permission check**.

His example: a harmless "what are the leave policies?" returns the CXO leave document or restricted ESOP terms, because a pre-filter condition was missing. Post-filtering on a "senior management only" tag catches it. The interview answer is **both**: pre-filter on identity and access, post-filter as a safety net.

```mermaid
flowchart LR
    U[User and query] --> PF[Pre-filter: tenant, permission, version, date]
    PF --> SR[Search: lexical, semantic, hybrid]
    SR --> POF[Post-filter: drop old versions, low scores]
    POF --> RR[Re-rank]
    RR --> LLM[LLM with the top chunks]
```

### Stale documents

- **Problem:** a policy is updated and the new file is uploaded without deleting the old one. Both versions now answer.
- **Fix:** store a version or date in metadata, delete the old version when replaced, or filter to the latest. Some vector databases help you list and manage record IDs (Pinecone does). Others, such as pgvector, need custom logic.
- **When you want both:** "compare the new policy with the old one" needs both. Keep them and tag each with its version.

### Permissions and escalation

A student's support pipeline auto-answered an account-balance question, because a document told the model where to check and an intent classifier missed some tickets.

- **Do not put it in the index** if you want it escalated. The model answered because the chunk was there. If you must keep it, add an explicit "escalate to a human" step to the chunk (chunk enrichment).
- **Put an agent or router in front** that decides whether to call RAG at all. Use a **rule or LLM router**, not a small intent classifier. At 86 to 87 percent accuracy it is wrong about 13 percent of the time, too often for escalation.
- **Permissions are not a prompt.** Enforce them at namespace, tenant, principal (user or group) and metadata level. Do not rely on the model to withhold. Mask sensitive data before indexing.
- **Inconsistent answers for the same ticket:** first fix the prompt with a rubric (score four or five parameters, then combine), instead of asking "escalate or not?" in one step. Then check whether retrieval returns different chunks across runs.

## 5. Build the prompt

- **Why:** too much text costs money and time, and can exceed the budget.
- **What:** join the shortlisted chunks **with their metadata**, so the answer can cite sources.
- **Where:** the last step before the model.

If chunks 1, 7 and 8 come to 11,000 tokens and the budget is 8,000, cut by:

- lowering top-k and dropping the weakest chunks
- keeping the top three as they are and **summarising** the rest
- compressing line by line, not summarising the whole text
- (He mentioned another compression technique but could not recall its name.)

Always monitor the budget. The prompt then goes to a chat template: system instructions, the rendered context, then the question.

## 6. Run it on many machines

- **Why:** 100 million chunks do not fit on one server, and repeated questions waste work.
- **What:** split the index across machines, and cache what you can safely reuse.
- **Where:** around the search step.

### Sharding and hot shards

**Sharding** splits the vector index across nodes. Each shard holds part of the vectors. A query goes to the shards that hold its data.

A **hot shard** is one that receives most of the queries. It becomes the bottleneck while the others idle. Picture every supermarket customer queueing at till 3.

- **Why it happens:** after filtering, the matching records often sit on one shard. If a quarter of questions are about the India travel policy, one shard gets 25% of the traffic.
- **Give it more resources.** He prefers CPUs over GPUs for this, because GPUs add overhead, though a FAISS-style engine can use them. Splitting it into more nodes is extra overhead.
- **Intentional sharding:** put the popular records (say the same 10,000) on a dedicated shard on purpose and give it extra resources. This flows out of pre-filtering.
- **General fixes I would add:** replicate the hot shard, rebalance data, and choose a shard key so related documents do not all land together.
- **Cache frequent questions**, below.

See also the [semantic cache section](./applied-ai-02-tool-use-and-rag.md#query-rewriting-hyde-and-semantic-caching) and the [10 million document design](./applied-ai-02-tool-use-and-rag.md#system-design-rag-over-10-million-documents).

**Interview line:** "A hot shard is skewed traffic on one node. I give it more resources, shard the popular records onto it on purpose, replicate or rebalance, and cache the retrieved chunks with a permission-aware key, so the model still answers per user."

### Caching safely

A cache skips the search for a repeated question. It is a three-step interview trap:

1. "I would cache." But if the user words it differently (`What is the travel reimbursement policy` versus `What is our travel reimbursement policy`), the hash changes and you miss.
2. "I would map similar questions with an LLM." But an LLM adds the overhead you wanted to avoid, and a near match is not an exact match.
3. **His answer: show frequent questions as clickable widgets** (like suggested questions in WhatsApp). The user clicks, so the text is exactly the same. You can also pre-create about ten paraphrases of an important question and hash each to the same entry.

- **Match exactly.** A hit must be an exact key match. Otherwise run the pipeline.
- **Cache the query and the retrieved chunks, not the final answer.** A cached answer about India would be served to a US employee. With cached chunks the model still answers naturally and the permission check still runs.
- **Hash all of these into the key:** tenant ID, user ID, permission version, the resolved question, the validated filters and the corpus version. Change any one and the key changes, so nobody gets another tenant's chunks or chunks from an older corpus.

An alternative raised in class: detect intent and show a stored answer directly. It is cheaper, but fails when the answer depends on country or permission, so use it only for answers that are the same for everyone.

## 7. Put it together: latency grew from 150 ms to 4 s

> "Your RAG system answered in 150 ms with 1 million chunks. It now holds 100 million, and answers take 4 seconds. What do you do?"

The data grew **100 times** and latency about **27 times** (my arithmetic), so the cost is several things worsening together.

| What grows with the corpus (my explanation) | Effect |
| --- | --- |
| Vectors to compare | Exact search grows in proportion, and even ANN gets slower and less accurate |
| Memory | An index that fit in RAM now spills to disk or spans machines |
| Candidates returned | Teams raise top-k to keep recall, which slows re-ranking and the prompt |
| Skewed traffic | Some nodes get most of the queries |

**Core idea: stop searching 100 million chunks for every question.**

| # | Say this | Effect | Detail |
| --- | --- | --- | --- |
| 1 | Route the query with rules | Costs almost nothing, everything depends on it | [Stop 1](#1-route-and-partition) |
| 2 | Partition into namespaces or tenants | A query touches one slice | [Stop 1](#partitioning-namespaces-or-tenants) |
| 3 | Filter by metadata | Shrinks the slice further | [Stop 2](#2-pre-filter) |
| 4 | Hybrid with small candidate sets, after filtering | Fewer candidates to merge and re-rank | [3.5](#35-hybrid-20-dense-and-20-sparse-instead-of-100-dense) |
| 5 | Tune the ANN index | A little recall for a lot of speed | [3.2](#32-fixing-too-slow-ann-with-ivf-or-hnsw) |
| 6 | Do **not** cap the candidates entering the re-ranker | He dislikes it, as it can cut off a good result. Fix the earlier steps instead | |
| 7 | Handle hot shards and cache safely | No single bottleneck, no repeat work | [Stop 6](#6-run-it-on-many-machines) |

Steps 1 to 3 shrink the search (the biggest win), 4 and 5 make each search cheaper, and 6 and 7 protect what you gained.

**What not to say**

- "Add multi-query expansion" or "add a re-ranker": each adds an LLM call or model pass, so latency gets **worse**.
- "Just add pre-filtering": the right start, but not the whole answer. Many candidates fail by stopping there.

Also say you would measure latency per step to see which change helps.

**Interview line:** "I would stop searching the whole corpus. Route the query with rules, search only its namespace, filter by metadata, keep the hybrid candidate sets small, tune the ANN index, then handle hot shards and cache the retrieved chunks. I would not add an LLM step, because every extra call adds latency."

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
| Latency rose from 150 ms to 4 s at 100M chunks. What changes? | Route by rules, partition, filter by metadata, use hybrid only after filtering, tune the ANN index, manage hot shards, cache safely. More LLM calls make it worse |
| What goes into a safe cache key? | Tenant, user, permission version, resolved question, validated filters and corpus version. Cache the chunks, not the answer |
| Why not cache by similar question? | Similar is not exact, and matching with an LLM adds latency. Offer frequent questions as clickable widgets |
| An account question gets auto-answered. Fix? | Keep that content out of the index, route first with an agent or rules, enforce permissions in the data layer, not the prompt |

## Notes

- **Restructured** to follow one query's path (route, pre-filter, search, post-filter, prompt, many machines), with the latency interview question last as a recap. Ideas that were explained two or three times (partitioning, ANN tuning, hot shards) are now explained once.
- **Split from** the former single retrieval note. The search-method material stays in [retrieval](./retrieval.md). KNN and ANN later moved here, because they are about speed at scale.
- **Corrections to what was said.**
  - A hot shard was explained as a node that most queries hit. It can also come from uneven data, so I listed the standard fixes.
  - "ANN accuracy is equal or lower than KNN" is right. The "95% to 90%" figure was loose, so I called it a ballpark.
  - **Cache the answer or the chunks?** An earlier version of this note said to serve a cached answer. The instructor was clear that you cache the query and the chunks, because the answer depends on who asks.
  - **Post-filtering as a permission check.** The instructor presented it as the fix for a leaked document. It works as a safety net, but permissions belong in pre-filtering and the data layer. I kept both.
  - **"Use CPUs, not GPUs."** Which is better depends on the engine (FAISS can use GPUs). I kept his preference as a preference.
  - **"Pinecone gives you log IDs for versioning."** I read this as Pinecone's ability to list record IDs. The transcript was unsure of the name.
- **Gaps in the sources.**
  - A compression technique for the token budget was mentioned but not named.
  - The ANN parameter details (three HNSW variants) were promised for a later session.
  - The earlier recording of this session was partial. The full Sept 19 recording fills the gap.
- **Added by me:** the diagrams, the why/what/where lines, the pictures and step lists for partitioning, IVF, HNSW, PQ, hybrid and hot shards, the arithmetic, the re-scoring step, the product examples, the illustrative numbers, the why-it-slows-down and what-not-to-say lists, the budget-cutting list order and the extra Q&A rows. The 150 ms to 4 s answer is his, in his order, and so is the 12 million and 1 million versus 13 million example.
- **Left out:** attendance and office-hours remarks, the US debt analogy used to explain HyDE, the A/B-testing jobs aside and the discussion of the graph RAG interview, which he deferred.

---

[RAG](./README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
