# Retrieval at scale: filtering, latency, sharding, caching and permissions

**Source:** FDE course, Sept 19 enterprise retrieval session (pre and post filtering, partitioning, hot shards, caching, escalation) by Sameer Dubey, with the advanced RAG sessions by Rutvik Acharya.

**You are here:** stage 5 of 8 in the [RAG flow](./README.md#the-flow). Before this: [retrieval](./retrieval.md). Next: [GraphRAG](./graphrag.md), then [evals](../evals/rag-and-agent-evals.md).

The query-time half of RAG, part two: **how to keep retrieval fast, fresh and safe when the corpus is large and shared.** It follows [retrieval](./retrieval.md) (which search method) and precedes [GraphRAG](./graphrag.md).

```mermaid
flowchart LR
    A[Filtering and stale documents] --> B[Prompt rendering and token budget]
    B --> C[Latency question: 150 ms to 4 s]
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

## Interview question: latency grew from 150 ms to 4 s as chunks went from 1M to 100M

A very common question, and many people fail it. "Add pre-filtering" is the right start but not enough, and "add multi-query expansion" or a reranker makes latency **worse**, since every extra LLM call or model pass adds time. His full answer, in order:

```mermaid
flowchart TD
    Q[Query] --> R["Query router: who is asking, which filters apply"]
    R --> NS["Partition: choose the namespace or tenant"]
    NS --> MF["Metadata filter inside the namespace"]
    MF --> HY["Hybrid search with small candidate sets"]
    HY --> ANN["Tuned ANN index"]
    ANN --> HS["Hot shard management"]
    HS --> CA["Safe caching"]
```

1. **Query routing.** Work out who is asking (this is the **backend's** job from the login, not an LLM's), and which filters apply (country, year, department, document type). Do it with **rules and regular expressions, not an LLM**, because an LLM adds latency. The frequent queries use known keywords anyway.
2. **Partitioning (namespaces, also called tenants).** Keep one large index but split it into namespaces such as India x 2025 x HR. A query searches only its namespace. Choose the partitions from the queries you really get and the partition sizes. If country x year x department gives a 12 million and a 1 million chunk split, it is more useful than a 13 million country x year partition. A **tenant** is also about **access**: a US employee must not be allowed to read the India namespace. See [permissions](#keeping-the-wrong-answer-out-escalation-and-permissions).
3. **Metadata filtering** inside the namespace, chosen by the router (for example "policy documents on parental leave").
4. **Hybrid retrieval, but only with pre-filtering.** Instead of 100 dense chunks, take 20 dense and 20 sparse and combine them. On its own, hybrid does not fix latency, it only helps accuracy.
5. **ANN index settings.** HNSW and IVF have parameters, and HNSW has several variants. The detail was promised for a later session.
6. **Do not** cap the candidates that enter the re-ranker. He dislikes it. It can cut off a good result.
7. **Hot shards** and **caching**, below.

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
| Why still call the LLM for a cached question? | The answer depends on tenant, permission, version and country, and the model gives a natural reply |
| What does pre-filtering do for scale? | Cuts the search space, for example from 10 million chunks to 80,000 for one product and country |
| Why post-filter if you pre-filtered? | You cannot predict every condition. Post-filter drops duplicates, old versions and restricted chunks |
| Latency rose from 150 ms to 4 s at 100M chunks. What changes? | Route the query by rules, partition into namespaces, filter by metadata, use hybrid only after filtering, tune the ANN index, manage hot shards, cache safely. More LLM calls make it worse |
| What goes into a safe cache key? | Tenant, user, permission version, resolved question, validated filters and corpus version. Cache the chunks, not the answer |
| Why not cache by similar question? | Similar is not exact, and matching with an LLM adds latency. Offer frequent questions as clickable widgets |
| An account question gets auto-answered. Fix? | Keep that content out of the index, route first with an agent or rules, enforce permissions in the data layer, not the prompt |

## Notes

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
  - **Added by me:** the scaling diagram, the table of steps, the budget-cutting list order, and the extra Q&A rows. The 150 ms to 4 s answer is his, arranged in his order.
  - **Left out:** attendance and office-hours remarks, the US debt analogy used to explain HyDE, the A/B-testing jobs aside, and the discussion of the graph RAG interview, which he deferred.

---

[RAG](./README.md) · [Home](../../README.md)
