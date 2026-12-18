# Session 2: Tool use and RAG in production

**Source:** Applied AI cohort, session 2

**You are here:** cohort deep dive in the [RAG flow](./README.md#the-flow). Best read after [retrieval at scale](./retrieval-at-scale.md).

## How tool use works

The model never runs a tool. It outputs text saying which tool to call and with which arguments, and your code executes it.

- LLMs are text-to-text with a knowledge cutoff. Tools extend them to external systems: proprietary data, post-cutoff facts, math, or running commands.
- You pass the tool definitions (name, description, parameters) with each request. When the model decides a tool is needed, it returns a function call instead of text.
- Your loop intercepts that call, runs the real function, and appends the result to the message history. The next model call uses it.
- The model can return several calls in one turn, so the loop iterates over all of them. How many it returns is up to the model and varies between runs.
- SDKs (Gemini, Claude Agent SDK) hide this loop, but someone's code is still doing it.
- Keep deterministic values (IDs, SKUs, UUIDs) in the agent layer. Models can corrupt a UUID. If a tool must choose from a list, ask for an index (0 to 10) instead of an ID, since small numbers are single tokens.

**Interview line:** "The model only proposes a tool call as text. My code runs it, appends the result to the conversation, and loops until the model answers."

## Tool schema design

The model only sees your tool definition, so the description is a prompt. Write it so a human would not be confused, because then the model will not be either.

- Say what the tool does, what arguments it takes, when to use it, and when not to use it (point to the other tool that handles that case).
- Mark required vs optional arguments. For optional ones, set a default in the prompt or in your business logic (for example, today's date).
- Use enums where possible. Models respect them very reliably.
- Name parameters descriptively (`city`, not `c`).
- Don't over-explain. Long descriptions use context, and too many tools bloat it.
- Give the model today's date in the system prompt (YYYY-MM-DD), because it does not know it.
- Production example: a tool described only as "search for products" was sometimes skipped. Rewriting it as "search for products by name, category or SKU; use only when the user wants to find or filter catalog items" fixed it.

**Demo:** Three weather tools (current, forecast, history) with vague, overlapping descriptions chose the right tool in about 32 of 50 trials (the transcript is slightly ambiguous on this). With tight descriptions that said when to use each (now, future dates, past dates), it was right in 46 of 50.

**Interview line:** "I write tool descriptions as prompts: purpose, arguments, when to use it, when not to, and what is required, with enums for fixed choices."

## Tool errors, parallel calls and retries

Assume every tool call can fail (rate limits, 404, 5xx, timeouts). Decide the failure policy for your use case, because there is no single right answer.

- **Tell the model what to do on error.** Without instructions, it may hallucinate ("London is sunny"). Options: report the error explicitly, stop the process, or ignore the error and answer from its own knowledge (fine for an article on photosynthesis, not for live data).
- **Parallel calls** save time when calls are independent, because they are network calls. You cannot rely on the model to return one at a time, although you can ask.
- **Partial failure:** If a subset fails, choose per use case: retry, break the workflow, continue with partial data, or let the model guess.
  - Comparing 4 cities needs all 4, so retry or fail.
  - A trip planner that books a flight but fails the hotel needs rollback or a halt, never a half-booked trip.
- **Verify completeness in code.** Check which calls actually returned (compare the returned arguments to what you expected), because the model will not tell you a city is missing.
- **Retry in code vs in the loop:**
  - Retrying in your code is cheaper and bounded.
  - Letting the agent retry wastes tokens on a growing context and can loop forever (for example on a typo in a city name), so cap the max steps.
  - Delegating recovery to the model gives up control.
- Read the external API's error codes and rate-limit rules. That retry logic is yours.
- If the model passes an argument that does not exist in the function, you get a runtime error. Catch it and retry.

**Interview line:** "I assume every tool call can fail, I define failure policy per use case, and I validate in code that all expected results came back before continuing."

## Many tools: agents, registries and search

Sending hundreds of tool definitions on every call fills the context window. Three ways to handle it:

- **Split by intent:** An orchestrator classifies the intent and routes to one domain-specific agent. Each agent has only the tools it needs, like microservices. A support agent should not see travel-planning tools or user preferences.
- **Tool registry with search:** Treat tool selection as a search problem. Index tool descriptions (keyword or embedding search, or hierarchical clustering) and load only the relevant ones just in time. Claude's dynamic loading exposes one search tool that returns the best tools. The cost is an extra round trip.
- **One generic agent** needs a lot of business logic and behaves like a monolith. The trade-off between the approaches depends on the use case, and multi-agent patterns come in the next session.

**Interview line:** "Beyond a handful of tools I either route by intent to domain agents or search a tool registry and load only the relevant tool definitions, to protect the context window."

## RAG in short: how the process works

RAG (retrieval-augmented generation) lets the model answer from your own data instead of its memory. The model is not retrained. You fetch the relevant text at query time and put it in the prompt.

1. **Ingest (offline):** Parse documents, split them into chunks, embed each chunk, and store the text, vectors and metadata in a vector DB or index.
2. **Retrieve (per query):** Embed the user query, filter on metadata and permissions, search for the top-k similar chunks, and optionally re-rank them.
3. **Augment:** Put the best chunks into the prompt as context, with an instruction to answer only from them.
4. **Generate:** The LLM writes the answer from that context, ideally citing the chunks it used.

Why it matters: it reduces hallucination, uses fresh and proprietary data, and lets you update knowledge by re-indexing instead of retraining. Most quality problems come from retrieval (bad chunks, wrong order), not from the LLM. The next sections improve step 2.

**Interview line:** "RAG is retrieve, augment, generate: I index chunks offline, fetch the most relevant ones per query, and have the model answer only from them. Retrieval quality decides answer quality."

## Hybrid search and reciprocal rank fusion

Vector search is not a silver bullet. Semantic search handles "how do I reset my password" matching "account recovery steps", but fails on proprietary tokens like an error code `1099_MISC`, which the embedding model has never seen. Keyword search (BM25, Elasticsearch) finds those.

- **Hybrid search:** Run keyword and semantic search in parallel, then merge the two ranked lists.
- **Why order matters:** Models attend most to the start and end of the context and lose the middle, so put the most relevant documents first. Do not just concatenate the lists.
- **Reciprocal rank fusion (RRF):** Each document scores the sum, over the lists it appears in, of 1 / (k + rank). A document near the top of both lists wins, and one that appears in only one list ranks lower.
- **The constant k** (commonly 60, usually 40 to 70) softens the advantage of rank 1 so no single ranker dominates. Tune it against a golden eval set if you have time.
- RRF is only arithmetic (microseconds), with no LLM call.
- **Demo:** For the query "speed fix", the PC optimization document ranked first in both lists and so first overall. "Leaky faucet" and "speed limit" came next through partial matches.

**Interview line:** "I combine BM25 and vector search with reciprocal rank fusion, because keyword search covers proprietary terms and codes that embeddings miss."

## Metadata filtering, RBAC and cross-encoders

### Metadata filtering

- A query like "What was our Q1 2026 revenue?" over all financial reports can hallucinate, because the model cannot tell which quarter each chunk covers. A chunk may not even contain its quarter.
- Fix: at ingestion, extract metadata (year, quarter) for each document and chunk. At query time, an LLM call extracts filter values from the query (for example year 2026, quarter 1) and a plain `WHERE` filter selects the candidates. Only those go to the model.
- This also saves tokens. In the demo the unfiltered context could not answer, and the filtered one returned $15M.
- Choose which attributes are metadata per use case. Metadata is not used for relevance, only for filtering.
- Overlap chunks and put key metadata on every chunk. Summaries are lossy.

### RBAC

- Filter by user permissions first, before search, then rank. Filtering after search can return nothing, or leak sensitive documents into the context.
- Keep access metadata separate from chunk text. Never rely on text for permissions.
- Story from the talk: an unfiltered internal search returned a confidential conversation about hiring the speaker.

### Bi-encoder vs cross-encoder

|  | Bi-encoder (embeddings) | Cross-encoder |
| --- | --- | --- |
| How it works | Query and document embedded separately, compared by cosine similarity | Query and document are scored together, every query token attends to every document token |
| Speed | Fast: documents embedded offline, approximate nearest neighbor search | Slow: one model pass per query-document pair (about 20 ms per pair, 5.5 hours for 1M documents) |
| Quality | Compresses a whole text into one vector, losing nuance | Much better relevance ordering |
| Role | First stage: high recall | Second stage: high precision on a short candidate list |

- Pipeline: metadata filter, then hybrid retrieval, then RRF, then a cross-encoder on the top candidates, then the LLM.
- A cross-encoder can be fine-tuned for your domain (so "fix" means systems, not faucets). An LLM re-ranker also works but costs more tokens and latency than a cross-encoder.
- If RRF already does well on your golden eval set, skip the cross-encoder. Measure with rank-aware metrics (MRR, nDCG).
- Use a similarity threshold (for example 0.75) so irrelevant chunks are not passed to the model.

**Interview line:** "Bi-encoders get recall cheaply, a cross-encoder improves precision on a short list, and I filter on metadata and permissions before any search."

## Query rewriting (HyDE) and semantic caching

### HyDE (hypothetical document embeddings)

- The model writes a hypothetical answer to the query. You embed that answer and search your corpus with it, using the model's own knowledge to supply the vocabulary your corpus likely uses.
- Correctness still comes from your corpus. The generated answer is only a search key.
- Demo: for "How do liquid trees clean smog?", plain search surfaced forests (matching "trees"). With HyDE, the algae document ranked first, because the rewritten text mentioned algae and bioreactors.
- Query rewriting improves recall and precision before the final answer is generated.

### Semantic caching

- Embed the query, store the answer, and on a new query serve the cached answer if a similar query exists above a similarity threshold. This saves LLM cost and latency.
- It suits a stable corpus with repetitive questions (product docs, customer support). Avoid it where answers change or differ per user.
- Normalize queries before caching (fix typos and grammar, extract key entities or intent), and optionally store paraphrases. Normalization is lossy, so use it carefully.
- **Threshold trade-off:** A higher similarity threshold lowers the hit rate but raises accuracy. Plot hit rate against accuracy on your own data and choose the point you can accept. The demo used 2,000 generated queries with paraphrases and near-misses.
- **RBAC:** Per-user permissions break shared caches. A per-user cache is possible but long-tail and costly in storage.
- **Invalidation:** Tracking which cached answers depend on which documents needs an inverted index. A simple TTL (about 15 to 30 minutes) is usually enough.

**Interview line:** "I use HyDE when queries and documents use different vocabulary, and semantic caching only for stable, repetitive content, with the threshold tuned on measured hit rate and accuracy."

## System design: RAG over 10 million documents

**Requirements:** 10M documents of 2 KB, 200 queries per second, 1,000 document updates per day. Correctness comes first (zero hallucination), and eventual consistency within about 15 minutes is acceptable.

### Storage estimate

| Store | Contents | Size |
| --- | --- | --- |
| S3 | Raw documents (source of truth), laid out in prefix folders using the first two characters of the document ID, like git | 20 GB |
| Postgres | About 80M chunks (8 per document) | About 20 GB |
| Qdrant | 80M × 1,536 dimensions × 4 bytes (float32) = 491 GB, times 1.5 overhead | About 700 GB RAM, so it needs a sharded vector DB |
| Elasticsearch | Chunk text with index overhead (20 GB × 1.5) on 3 nodes | 30 GB per node (90 GB total) |

The vector storage alone dominates the design.

### Read path

1. The client calls a streaming API (server-sent events). Stream status messages ("searching", "re-ranking") before the first token, because time to first token can reach 10 seconds.
2. Check authorization and input guardrails (RBAC, banned content, prompt injection) before the cache.
3. Check the Redis semantic cache. If it is down, fall back to the full flow.
4. Run vector and keyword search in parallel (not blocking each other), merge with RRF, optionally cross-encode, and apply the similarity threshold.
5. Pass the context to the LLM, stream the answer, and fill the cache with a TTL.

**Failure handling:** If a retrieval source is down, cascade the error. Falling back to one source lowers accuracy and conflicts with the zero-hallucination goal. LLM rate-limit or timeout failures use retries with exponential backoff and jitter. Output-level checks (hallucination detection) need the full response, which conflicts with streaming. Retrieval and tool errors from earlier apply here too.

### Write path (ingestion)

1. A separate **ingester** reads from S3, extracts text, chunks it, embeds it, and writes to Postgres, the vector DB and Elasticsearch.
2. **Backfill and re-index:** Run many ingesters in parallel, each owning an S3 prefix (assigned via ZooKeeper) so they do not process the same files. The talk estimated 10 seconds per file, which would take 100M seconds on one machine.
3. **Live updates:** S3 events go to a queue (SQS), consumed by the same ingester for one document. At 1,000 updates per day (under one per minute, 5 per minute at a 5x burst), a few instances suffice.
4. **Partial writes:** Mark each document "in progress" in metadata and set it live only once all three stores succeed. On any failure, reprocess the whole document, because the message is still in the queue.
5. **Updates:** Replace the whole document instead of diffing, since chunk boundaries shift. Delete old chunks by `doc_id_chunk_id` and re-ingest.
6. **Deletes:** Hard delete from every store with retries and a dead-letter queue. Tombstones are overkill at this volume.
7. Keep one embedding model for now. Changing models means re-embedding everything.

**Extras that were mentioned:** chunking strategy, top-k, evals for hallucination, logging for observability, and file parsing if inputs are files. For extra safety you can reuse the fact-checking and consistency checks from session 1. Structured data should be flattened to text or queried with plain filters or SQL, and many databases now offer hybrid search.

**Interview line:** "I size the system first: vectors dominate at about 700 GB of RAM, so I would pick a sharded vector DB. Reads filter, then hybrid-search, then re-rank. Writes go through an idempotent, event-driven ingester with a per-document status."

## Interview questions

| Question | Short answer |
| --- | --- |
| Who actually calls the tool? | My code does. The model returns a function name and arguments, and I execute it and append the result to the messages. |
| How do you make tool selection reliable? | Tight descriptions covering when to use and when not to, required vs optional arguments, enums, and few tools per agent. |
| What if one of several parallel tool calls fails? | Decide per use case: retry, fail the workflow, continue with partial data, or let the model guess. Verify in code that every expected result came back. |
| Retry in code or in the agent loop? | Code is cheaper and bounded. An agent retry grows the context and can loop forever, so cap the steps. |
| How do you handle hundreds of tools? | Route by intent to domain agents, or index tool descriptions and load only the relevant ones just in time. |
| Why hybrid search? | Embeddings miss proprietary terms and codes, and keyword search misses paraphrases. Merge them with RRF. |
| How does reciprocal rank fusion work? | Sum 1 / (k + rank) across the lists, with k around 60. Documents high in both lists win. |
| Bi-encoder vs cross-encoder? | Bi-encoders are fast and give recall. Cross-encoders score query and document together, so they are slower but precise, and are used on a short list. |
| What does metadata filtering solve? | It narrows the candidates (year, quarter, permissions) so the model cannot answer from the wrong document, and it saves tokens. |
| Where does RBAC go in RAG? | Before retrieval, as a hard filter on separate metadata. Never rely on text, and never filter after search. |
| What is HyDE? | Generate a hypothetical answer and use it as the search query, to bridge vocabulary gaps. |
| When is semantic caching a bad idea? | When answers change, differ per user, or the threshold is not tuned. Tune the threshold on hit rate against accuracy. |
| How would you size a RAG system? | Compute raw, chunk, vector and index storage. Vectors (chunks × dimensions × bytes × overhead) dominate. |
| How do you keep the index in sync? | Event-driven ingestion (S3 events to a queue), a per-document status, whole-document replacement, retries and a dead-letter queue. |

---

[RAG](./README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
