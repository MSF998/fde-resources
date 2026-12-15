# Chunking and ingestion: getting documents into a vector database

**Source:** FDE course, technical sessions on advanced RAG: chunking and evals, parsing and chunking, and the retrieval recap. Instructors Sameer Dubey and Rutvik Acharya.

Retrieval can only find what ingestion put in. This note covers the offline half of RAG: when to retrieve at all, how to split documents, how to parse tables and images, what metadata to attach, and the fixed set of steps that loads everything into a vector database. For the query-time half see [retrieval](./retrieval.md). For the basic pipeline see the [RAG notes](./notes.md#key-concepts).

## The ingestion pipeline

```mermaid
flowchart LR
    S[Sources: S3, buckets, files] --> P[1. Parse to text and doc IDs]
    P --> DM[2. Document metadata]
    DM --> C[3. Chunk]
    C --> CM[4. Chunk metadata]
    CM --> E[5. Embed]
    E --> O[6. Organise: id, vector, metadata]
    O --> V[(Upsert into the vector DB index)]
```

## 1. Do you need retrieval at all?

Decide this before chunking anything. The session's quiz gave the pattern.

| Situation | Best approach | Why |
| --- | --- | --- |
| Answer from private, current documents, with evidence for every claim | RAG with citations | Retrieval is what lets you say where each fact came from |
| Look up an exact item, such as "model XJ9 under 4,000" | Lexical (keyword) search | A model number cannot be embedded meaningfully. You want a Ctrl-F |
| Different words for the same idea ("charging thingy" vs "USB-C power adapter") | Semantic search | It matches meaning, not spelling |
| Answers are right but the tone keeps drifting, even with longer prompts | Fine-tuning | Tone and style are behaviour. RAG adds knowledge, not style |
| A 600-page agreement defines a term on page 18, changes it on page 241 and adds an exception on page 577 | Long context | Missing any one page changes the answer, so bring all the connected parts |

**Interview line:** "I pick the approach from the question: RAG for private cited knowledge, keyword search for exact identifiers, semantic search for paraphrases, fine-tuning for behaviour and long context when pages depend on each other."

## 2. Why chunk

- **The context window is limited.** Stuffing whole PDFs into the prompt costs tokens and causes [context rot](../foundations/notes.md#the-context-window-and-context-rot), where quality drops as the input grows.
- **One vector per big document is an average.** A query about one topic matches a document that is mostly about something else, and other documents about similar topics compete with it.
- **Small, self-contained chunks give pointed search.** The best chunk is one idea, long enough to make sense on its own.

**Is chunking still needed?** The two instructors disagreed on emphasis. Rutvik called chunking a relic of small context windows and noted you can pass a whole document to an LLM and have it build a hierarchy or tree (the PageIndex idea). Sameer taught chunking in depth. Both are right: large context windows make whole-document approaches possible, but they cost more per query, suffer context rot and lose precision. Chunking stays the default, and tree-based indexes are an option when documents are long and structured.

## 3. Chunking strategies

Ordered from simplest to best. The example numbers are from the session's demo article.

| Strategy | How it splits | Strength | Weakness |
| --- | --- | --- | --- |
| Fixed size | Every N characters or tokens (the demo made 21 chunks of about 200 characters) | Trivial, predictable | Cuts mid-word and mid-idea. Hurts embeddings and retrieval |
| Token based | Every N tokens | Matches how the model counts, so chunks fit the context limit | Same problem as fixed size: ignores meaning |
| Paragraph | One chunk per paragraph (25 chunks, uneven) | Paragraphs usually hold one idea | A topic spanning paragraphs is split. A very long paragraph is one huge chunk |
| Recursive | Tries a hierarchy of separators: headers, paragraphs, sentences, then characters | Respects structure, good default | You do not know how deep documents go at scale |
| Header based | One chunk per section under H1 to H6 (19 chunks) | Matches how technical documents are written | Fails when files are PDFs or Word documents with no clean headers |
| Sliding window | Fixed windows that overlap, usually 10 to 25% | Keeps continuity across the boundary | Does not guarantee nothing is lost. It is still a fixed cut |
| Semantic | Compare consecutive sentences with embeddings. Start a new chunk when similarity falls below a threshold | Chunks follow topics | Compute heavy (a pair comparison per sentence). Sequential, so a later sentence is only compared with its neighbour |
| LLM based | Ask an LLM to find the boundaries, or build a tree of sections | Cleanest, most meaningful chunks. Can also produce tags and metadata | Costs money and time. Documents change, so you must keep it fresh |

**How semantic chunking works.** Embed each sentence. Keep adding sentences to the current chunk while the cosine similarity stays above a threshold. When it drops, close the chunk and start the next. There is no right threshold. Start high (0.85 to 0.9) and test on your own data.

**Hierarchical (parent and child).** Split into small child chunks for precise search, but keep the larger parent section. Search the children, then give the model the parent so it sees the full context.

**How to choose.** There is no single best strategy, and the session's own phrase, "no strategy survives production", means just that: something always breaks on real documents. Try several strategies on an offline eval set and keep the one with the best retrieval metrics (see [evals for RAG](../evals/evals.md#evals-for-rag-and-agents)). Realistic starting points are recursive or header based, semantic, LLM based, and sliding window in some cases.

**Interview answer to "which chunking strategy?"** Start with why you chunk (limited context, one vector per idea). Name five to seven strategies. Say two or three are strong candidates for the document type, and that you will test them on an offline set and keep the best.

## 4. Document types

- **Policy documents** hold rules that can sit on one page and refer to other pages. Chunking them blindly misses rules. Chunk by section or subject, and give the whole section.
- **Code** is not a problem. Modern embedding models understand it.
- **Tables and images** need extraction first. Use a good parsing or OCR service, such as LlamaParse from LlamaIndex, or a vision-based document model such as ColPali. Then check the output yourself. Writing your own parser for every PDF layout is not worth the effort.
- Plan to spend more time on parsing quality than on the chunking trick.

## 5. Metadata

- **Document level:** title, source, type, date, version, owner, access group.
- **Chunk level:** section heading, page number, position, summary or tags.
- **How to create it:** with deterministic code (regular expressions), with an LLM, or both. Use the LLM in one place, not twice for the same field.
- **Why it matters:** without metadata you cannot filter by quarter, version or permission, and you cannot chunk by structure. See [metadata filtering](./applied-ai-02-tool-use-and-rag.md#metadata-filtering-rbac-and-cross-encoders).
- **Stale versions:** if a policy is updated and you upload the new file without deleting the old one, both versions answer queries. Keep a version or date in metadata and delete or filter the old one. See [retrieval](./retrieval.md#filtering-and-stale-documents).

## 6. The six-step loading blueprint

A fixed sequence that works for any vector database. Do the same steps every time and your data stays organised.

| Step | What you do |
| --- | --- |
| 1. Connect | Connect to the vector database, for example Pinecone with a serverless spec |
| 2. Index | List the indexes. If yours is missing, create it with a name, a dimension and a metric |
| 3. Define documents | Read and parse every source into one place. Give each document an ID and its full text. Add document metadata |
| 4. Chunk | Split each document and add chunk metadata |
| 5. Embed | Convert each chunk's text to a vector with the embedding model |
| 6. Organise and upsert | Build records of ID, vector and metadata, then write them to the index |

By the end of step 4 every item should have an ID, text and metadata. If you deviate from this shape you will lose track of your data.

The dimension of the index must equal the output size of the embedding model. The session's example used 384, with cosine as the metric.

```python
# Illustrative, with the Pinecone client
if index_name not in [i.name for i in pc.list_indexes()]:
    pc.create_index(name=index_name, dimension=384, metric="cosine",
                    spec=ServerlessSpec(cloud="aws", region="us-east-1"))

index.upsert(vectors=[
    {"id": "doc1-chunk0",
     "values": embedding,                       # list of 384 floats
     "metadata": {"text": chunk_text, "doc_id": "doc1", "version": 3}},
])
```

**Where the text lives differs by database.** Pinecone expects the chunk text inside the metadata. Chroma keeps text outside the metadata. The matching scores you see come from the database itself, so do not worry about the first test values.

## Misconceptions

| Wrong idea | Better idea |
| --- | --- |
| "More overlap means nothing is lost" | Overlap gives continuity at the cut. It does not stop information from being split |
| "Fixed size is bad because it makes too many or too few chunks" | The problem is that it ignores meaning and can cut a word in half |
| "Semantic chunking is always best" | It is compute heavy, and without good boundaries it can still produce odd chunks |
| "Chunk once, then forget it" | Test chunking against an eval set, and re-chunk when documents change |
| "Embedding handles tables and images" | They must be parsed to text first |

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Why chunk documents? | The context window is limited, long inputs rot, and one vector per big document is an average that matches poorly |
| What is wrong with fixed size chunking? | It ignores meaning and can cut mid-word, which harms embeddings |
| What does sliding window solve? | Continuity across chunk boundaries, with an overlap of about 10 to 25% |
| How does recursive chunking work? | It tries separators in order: headers, paragraphs, sentences, characters |
| When does header based chunking fail? | When documents (PDF, Word) do not follow a clean header structure |
| How does semantic chunking decide where to cut? | It compares consecutive sentences and starts a new chunk when similarity drops below a threshold |
| What is the trade-off of LLM based chunking? | Better chunks, but cost and latency, and it must be redone as documents change |
| How do you handle tables and images? | Extract them with a parsing or OCR service first, then embed the text |
| What are the loading steps? | Connect, create the index, define documents, chunk, embed, organise and upsert |
| Which search for an exact model number? | Lexical, because identifiers do not embed well |
| Which approach for drifting tone? | Fine-tuning, not more retrieval |
| How do you pick a chunking strategy? | Test candidates on an offline eval set and keep the best |

## Notes

- **Merged from** three sessions: advanced chunking and evals (chunking types, quiz), advanced RAG parsing and chunking intro (quiz recap, six-step blueprint) and the start of the pre and post filtering session (recap of metadata and chunking). The two instructors' views on chunking are in the section on whether it is still needed.
- **Corrections to what was said.**
  - "No chunking strategy survives production" was also said next to a recommendation to use curated chunking per document type. I wrote it as "no single strategy fits every document".
  - The quiz answer that sliding window means "no information is lost" was corrected in the session itself. I kept the corrected version.
  - The session described semantic chunking as comparing words. The usual and clearer practice is to compare sentences.
  - The parsing model was named "Coal Pali" in the transcript. I read it as ColPali, which is a vision-based document retriever, not a plain OCR model. Check before using it.
  - "Rejects" in the transcript is regular expressions.
- **Added by me:** the approach table (from the quiz answers), the strategy table's strengths and weaknesses, the pipeline diagram, the code sketch, the misconceptions table and the interview answer (the interview answer is the instructor's advice, reworded).
- **Gaps in the sources:**
  - The session on the eight document types, and the five chunk enrichment rules, are not among these transcripts. Notes on both were shared during the sessions.
  - The blueprint was announced as six steps but only five were described. The sixth is the upsert.
  - The recap lists the steps in a slightly different order (metadata and chunking before embedding). The order here follows the first session.
  - The "Netflix" case study, where an LLM picks which filters to apply, was only shown briefly. Links were shared in the session.
- **Left out:** quiz logistics, requests to attend office hours, and general encouragement to practise.

---

[RAG](./README.md) · [Home](../../README.md)
