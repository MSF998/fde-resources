# Chunking and ingestion: getting documents into a vector database

**Source:** FDE course, technical sessions on advanced RAG: chunking and evals, parsing and chunking, and the retrieval recap. Instructors Sameer Dubey and Rutvik Acharya.

**Flow:** stage 2 of the [RAG flow](./README.md#the-flow). Comes after [notes](./notes.md), leads to [retrieval](./retrieval.md).

Retrieval can only find what ingestion put in. This note covers the offline half of RAG: when to retrieve at all, how to split documents, how to parse tables and images, what metadata to attach, and the fixed set of steps that loads everything into a vector database. For the query-time half see [retrieval](./retrieval.md). For the basic pipeline see the [RAG notes](./notes.md#3-building-blocks).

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

**Two terms in the table.**
- **RAG with citations:** retrieval-augmented generation where the answer points back to the source of each claim (document, page or chunk). Because the chunks were retrieved, the system knows where they came from. A model answering from memory cannot give that receipt.
- **Semantic search:** search by meaning, not matching letters. Text becomes embeddings and the closest vectors win, so "charging thingy" finds "USB-C power adapter". It is the wrong tool for an exact identifier like "XJ9", which has no meaning to embed. See [retrieval](./retrieval.md#the-retrieval-ladder).

**Interview line:** "I pick the approach from the question: RAG for private cited knowledge, keyword search for exact identifiers, semantic search for paraphrases, fine-tuning for behaviour and long context when pages depend on each other."

### The retrieval decision framework

From the Sept 15 session. An FDE is expected to say **when not to build RAG**. Interviewers often ask a question where RAG is the wrong answer, and candidates start explaining re-ranking. Work down these steps in order, and give the same list to an agent as a system prompt so it can decide whether to call the retrieval tool, a web search or nothing.

```mermaid
flowchart TD
    Q[Question arrives] --> A{Can the model answer from its own knowledge, with a low cost of being wrong?}
    A -->|yes| N[Answer directly, no retrieval]
    A -->|no| B{Which reason applies?}
    B --> B1[High cost of a mistake]
    B --> B2[News cycle: facts change often]
    B --> B3[Internet gap: private data]
    B --> B4[Receipt requirement: user needs sources]
    B1 --> R[Use retrieval]
    B2 --> R
    B3 --> R
    B4 --> R
    R --> T{Which kind of retrieval?}
    T -->|exact ID or error code| L[Lexical search, BM25]
    T -->|filters on structured data| S[SQL or structured lookup]
    T -->|user does not know the term| SE[Semantic search]
    T -->|natural question over documents| RAG[RAG]
```

**Four reasons to retrieve** (the instructor's own labels):

| Reason | Meaning |
| --- | --- |
| Cost of a mistake | Hallucination alone is not the point. If a wrong answer is expensive (a wrong medical or policy answer posted on LinkedIn), feed the model real sources |
| News cycle | Facts changed this morning. This calls for retrieval, but not necessarily RAG: a news API or web search is often better |
| Internet gap | The information is private to the company (annual reports, legal documents, policies). If it is public, a web search may be enough |
| Receipt requirement | The user wants sources or quotes, so the model cannot answer from its training |

**Which retrieval, once you have decided to retrieve:**

| Pattern (the instructor's nickname) | Example | Use |
| --- | --- | --- |
| Barcode | A part number, error code or unique ID | Lexical search (Ctrl-F, Elasticsearch, BM25), not embeddings. An identifier has no meaning to embed. If you mix BM25 with semantic search you are doing hybrid search, which is a different design |
| Price tag | "Shoes under 5,000 available in 24 hours" | Structured data with filters: SQL, JSON or a dictionary. RAG can imitate it with metadata filtering, but not as well |
| Tip of the tongue | "That charger thingy" (the user does not know "AC adapter") | Semantic search. Modern embedding models split rare words into sub-word pieces, so they cope with slang |
| Question format | "How do I reset my password?" over a policy | RAG |

**If not retrieval, then what?**

| Option | Use it when | The instructor's scenarios |
| --- | --- | --- |
| Fine-tuning | Behaviour is the problem | **Token tax:** every question retrieves 50 chunks or 200,000 words, so you pay for the same facts again and again. **Voice drift:** the answer starts to sound like the blunt policy documents in the context. **Instruction overload:** the documents hold 20 to 200 sequential rules and the model skips some. **New skill gap:** the model was never trained on the skill (his example was conversing in Vedic Sanskrit) |
| Long context | The answer needs the whole document | **Summary problem:** "summarise all of these". **Connect the dots:** a fact on page 2 contradicts one on page 200. **Bad chunks:** Excel files and long tables, where a code interpreter is better than ingesting the data. **Vibe search:** "which emails have negative sentiment" needs the model to read each email, not match topics |

Do not use fine-tuning to "own" facts that change. The instructor's own caveat: if documents change overnight, neither RAG nor fine-tuning fits. Use an API, web search or a file-system agent.

**How long context is used in practice.** Organise the documents as a **knowledge graph**, or as a **folder tree**: one folder per document, sub-folders per heading, a `content.txt` at the leaf, and a **summary** at each level. An agent with a shell (bash or CMD, the "harness") reads the top summaries and descends only where the answer may be. This is what coding agents do, and it saved tokens in his own agents.

**Interview line:** "Before RAG I ask four things: how costly is a wrong answer, does the information change, is it private, and do users need sources. Then I choose between lexical, structured, semantic or RAG, and I consider fine-tuning for behaviour and long context when the whole document matters."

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

**How the splitters actually work.**

- **Fixed size with limits.** Split the text by line, then merge neighbouring lines while the result stays under an **upper limit** (for example 300 characters). A good design also has a **lower limit** (for example 150) so you do not leave tiny chunks. If two lines together exceed the upper limit, split the second line again by sentence (full stops, then commas) and keep merging.
- **Overlap.** Each chunk should start with the tail of the previous one, so a sentence cut at the boundary appears in both. Without overlap, chunk 2 begins mid-thought.
- **Recursive character splitter (LangChain).** Tries the biggest separators first (blank line, then newline, then space, then single characters). It splits, then merges parts up to the size limit, and only goes to a smaller separator for a part that is still too big. It does not give up easily. LangChain's version has **no minimum chunk size**, so if you need one, write it yourself. This is a reason the instructor leaned towards custom splitters.
- **Semantic splitter.** Split into sentences, embed them, add a sentence to the current chunk while it is similar enough to the chunk so far and the size limit is not breached, otherwise start a new chunk. LangChain and LlamaIndex have versions. A hand-written one lets you change the logic.
- **LlamaIndex** also offers sentence, token and semantic splitters, and is strong at parsing files.

**Hierarchical (parent and child).** Split into small child chunks for precise search, but keep the larger parent section. Search the children, then give the model the parent so it sees the full context.

**How to choose.** There is no single best strategy, and the session's own phrase, "no strategy survives production", means just that: something always breaks on real documents. Try several strategies on an offline eval set and keep the one with the best retrieval metrics (see [evals for RAG](../evals/rag-and-agent-evals.md)). Realistic starting points are recursive or header based, semantic, LLM based, and sliding window in some cases.

**Interview answer to "which chunking strategy?"** Start with why you chunk (limited context, one vector per idea). Name five to seven strategies. Say two or three are strong candidates for the document type, and that you will test them on an offline set and keep the best.

## 4. Document types

No library splitter fixes these. The rule from the Sept 15 session: **keep what belongs together together, and record the structure in metadata.** "No chunking strategy survives production" is a saying in the field. Codes for splitters are everywhere. What you must learn is which structure each document has.

| Document | What goes wrong with a blind splitter | What to do | Metadata to keep |
| --- | --- | --- | --- |
| Policies and contracts | Section 5.2 says "carry forward 15 days" in one chunk and "provided you completed a year" in the next. The first chunk alone gives a wrong answer | Keep each rule with its conditions in one chunk. Find boundaries from the numbering (5.2), or with a small cheap LLM if the format is messy | Section, clause, heading path |
| Product manuals | "E03 water not draining" has causes, numbered steps and cautions. A split gives half the fix: grounded, but dangerous | **Layout-aware chunking:** one chunk per chapter and problem, with complete steps, warnings and the figures and tables they refer to | Manual, section, error code, page, figure |
| FAQs | Merging several FAQs in a chunk mixes cancellation, refund and name change. Precision drops | **One FAQ, one chunk**, question plus answer. Never combine different topics | Topic, product, question |
| Long reports | A 100-page annual report: "why did profit fall although revenue rose?" needs the revenue, logistics and cost paragraphs together. Miss one chunk and the answer is wrong | **Parent and child**: search small, return large (below) | Parent document ID |
| Tables | A row split from its header, or a table in an image | Small table: one table per chunk, as CSV or JSON, never an image. Large table: do not embed it, store it in a database and let an agent query it with SQL (below) | Table ID, what the table is, what analysis it supports |
| Meeting transcripts | Cutting every five minutes splits a topic and loses who said what | Chunk by **speaker and topic**, with timestamps as a weak signal. Use a topic model (a small trained classifier, or an LLM if the budget allows) | Speaker names, timestamps, meeting title, topic, participants, decisions, action items |
| Source code | One function split in two, or a call separated from its definition | Chunk by function and class, one class in one place. An abstract syntax tree (AST) gives the tree of how files relate | File, class, function, signature |
| Tickets and email threads | A long thread loses its start | One ticket, one chunk. If too long, split into 1.1 and 1.2, each with the title and a note of what the other holds (below) | Ticket ID, title, chunk ID |

**FAQ edge cases.**

- A very long FAQ: split it into "question plus answer part 1" and "question plus answer part 2". Repeat the question in each. This is not parent and child. The question is only text attached to each chunk. In parent and child, the parent is a large block that has an ID but is not itself searched.
- Very small FAQs: embed each, and merge neighbours whose similarity is above a threshold (he suggested about 0.6). Do this only when the order does not matter, which is normal for FAQs.

**Tables in detail.**

- Small table: keep it whole in one chunk, as CSV (`Region,Jan,Feb,Mar` then rows) or JSON. Chat models read these well. Do not store a screenshot of a table, because it is slow and the model may misread it.
- Large table split by rows can only answer questions about the data's existence ("which months do we have?"). It cannot answer "total sales in Delhi in January", because the rows sit in different chunks and one missed chunk gives a wrong total.
- So separate two kinds of question: **metadata questions** (RAG) and **data analysis questions** (SQL). Store the large table in a database. In the text chunk next to it put a **table ID and a plain description** of what the table holds and what analysis it supports. When that chunk is retrieved, an agent sees the table ID and calls a SQL tool. This is the same retrieve-then-act pattern as in [the retrieval decision framework](#the-retrieval-decision-framework).

**Meeting transcripts in detail.**

- The class's ideas, all valid: split by speaker, topic-based chunks, summarise per speaker, tag by the meeting's agenda, link back to earlier topics when a topic is revisited.
- The instructor's refinement: you do not need a separate RAG per intent. One index with **rich metadata** (speaker, timestamps, title, topic, participants, decisions, action items) serves all of them.
- Chunk as long as the same speaker or speakers stay on the same topic. A fixed time window leaves information out, so timestamps are the weakest signal. If a topic runs very long, use parent and child.
- Use case he stressed: ask "who was given which tasks" across many meetings. It needs the speaker and action-item metadata.

**Tickets and long email threads.** Keep one ticket as one chunk. When a ticket is too long, split it in two (1.1 and 1.2). Put the title in both, and at the end of each add one line about what the other chunk contains and its **chunk ID**, for example "the Redis conversation is in chunk 1.2". The LLM answers from 1.1 and then asks "there is more in 1.2, should I fetch it?". This works in multi-turn chat. Fetching without asking is also valid.

**Parse with rules first, then an LLM.** Policies and manuals have numbering and headings, so about 90 percent of parsing can be done with deterministic code (regular expressions). Use an LLM only for the parts that fail, or when the document is unstructured from the start. The LLM cost is a **one-time ingestion cost**, like the storage you already pay for.

**Search small, return large.** Split a long section into small **child** chunks and store them as vectors. Also store the **parent** (the whole section, with its tables and charts) and put the parent's ID in each child's metadata. Search finds a child, but you pass the parent to the LLM. Use this phrase in interviews. It is not quite a knowledge graph. It is one or two levels, with no deeper links.

**Very long documents: sub-parents with summaries.** The instructor handled very long Jira tickets by splitting the ticket into sub-parents, like episodes of a long film. Each child points to its sub-parent, and each sub-parent also stores a **short dated summary of its neighbours**. If the match falls in sub-parent 2, the answer can say "something also happened after 12 January, should I pull that out?", and the user can ask for exactly that sub-parent.

**Chunking happens at ingestion, not at query time.** If documents change faster than about once a day, RAG is the wrong tool. A nightly refresh of tickets is fine, news is not. For a new ticket that must be acted on at once, add it to the index and retrieve from past tickets and guidelines, as one team did with an MCP server used from coding agents.

**Other points.** Code is not a problem for modern embedding models. Tables and images need a parsing or OCR service first, such as LlamaParse, or a vision-based document model such as ColPali. Check the output yourself, and spend more time on parsing quality than on the chunking trick.

## 4b. Rules for chunking, and contextual chunks

When the data does not match any document type above, fall back on these rules.

1. **Meaning before measurement.** Chunk size does not decide whether RAG succeeds. Capture the meaning first with the right method, then check the size. If a parent is too large, reduce it afterwards by summarising with a cheaper model or storing it as a knowledge graph or structured memory. Never start from "chunk size 1000".
2. **Small enough to find, large enough to understand.** The chunk "profits fell because logistics cost rose" is easy to find, but it lacks the year, the amount and the reason, so the LLM cannot answer. Add the surrounding facts.
3. **Structure before overlap.** Divide by heading, then paragraph, then sentence, then token limit. Overlap helps continuity, but with good structure you may not need it.
4. **Never destroy a relationship.** Keep together a rule and its condition, a procedure and its warning, a table value and its headers, a statement and its speaker, a function and its signature. If you must split, link the parts back (parent and child).
5. **Chunking is an experiment.** Compare variants with an A/B test on your retrieval eval set. Do not trust a method because it was well engineered. See [evals](../evals/rag-and-agent-evals.md).

How to find the logical unit in a large corpus (say a 15,000-page policy collection): read part of it two or three times and decide what one answerable unit is (a policy, a sub-policy, a rule). His exercise: photograph 10 pages of any book, ask an LLM to write questions from them, and see what size of chunk answers each.

**Contextual chunking (an Anthropic technique).** For each chunk, ask an LLM to read the whole document and the chunk and write one or two sentences saying where the chunk sits ("this part of the Q3 report covers logistics cost; other parts cover revenue"). Add that context to the chunk text **before** you embed it. In the published results it lifted retrieval accuracy a lot. Anthropic also built a **BM25 index** over the same contextualised text and combined it with the dense vectors (hybrid). Because the context is generated once per chunk, it is a one-time ingestion cost. This is the "chunk enrichment" the instructor promised for the next session. The five enrichment rules themselves were shared as notes and are not in the recording.

**Netflix: use retrieval to pick the filters.** With about a hundred filters (country, genre, release year and so on), Netflix embedded each **filter's name and description**, and separately each **allowed value** of each filter. For "American rom-coms from the 90s", the system retrieves the matching filter names and values, then applies them. It does not match the whole query against the movies. The lesson: RAG can be used to decide which structured filter to apply. See [retrieval: filters](./retrieval-at-scale.md#filtering-and-stale-documents).

## 5. Metadata

- **Document level:** title, source, type, date, version, owner, access group.
- **Chunk level:** section heading, page number, position, summary or tags.
- **How to create it:** with deterministic code (regular expressions), with an LLM, or both. Use the LLM in one place, not twice for the same field.
- **Why it matters:** without metadata you cannot filter by quarter, version or permission, and you cannot chunk by structure. See [metadata filtering](./applied-ai-02-tool-use-and-rag.md#metadata-filtering-rbac-and-cross-encoders).
- **Stale versions:** if a policy is updated and you upload the new file without deleting the old one, both versions answer queries. Keep a version or date in metadata and delete or filter the old one. See [retrieval](./retrieval-at-scale.md#filtering-and-stale-documents).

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

**The same blueprint with parent and child nodes (LlamaIndex).** Use `HierarchicalNodeParser` with sizes such as 1024 tokens for parents and 256 for children, then take the **leaf nodes** (the children). Embed only the leaf nodes. Store each with its `parent_id` and `root_parent_id`, so a match can point to the larger parent. Two points from the instructor:

- LlamaIndex splits by token count and does **not understand headings or clauses**. Use it as a baseline, and apply the structure-based methods above on top.
- A **namespace** in Pinecone is a partition of an index, like a table partition. Use it to keep versions or tenants apart.

The best order inside step 3: read one document, create **document-level metadata**, use it to chunk, then create **chunk-level metadata** again. Metadata can come from regular expressions (dates, clause numbers, headings), from an LLM filling a Pydantic schema, or both. The LLM option costs tokens once.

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
  - The five chunk enrichment rules are not in these transcripts. Notes on them were shared during the sessions. The remaining document types (tables, transcripts, code, tickets) are checked against the 09-17 session below.
  - The blueprint was announced as six steps but only five were described. The sixth is the upsert.
  - The recap lists the steps in a slightly different order (metadata and chunking before embedding). The order here follows the first session.
  - The "Netflix" case study was only shown briefly in the earlier sessions. The Sept 17 session explains it, and I wrote that version.
- **Added from the Sept 15 session (a fuller recording of the chunking session):** the retrieval decision framework, the splitter mechanics, and the four document types.
  - **Corrected or softened:**
    - "Fine-tuning is owning your own house, you train the model to ingest all the information." Fine-tuning changes behaviour well, but it is an unreliable way to store facts. I kept it for token cost, tone, rules and skills, and added the caveat on changing facts. The instructor himself called this point controversial.
    - "Embeddings understand slang through the word's etymology." The real mechanism is sub-word tokenisation (BPE or WordPiece), which splits a rare word into known pieces. I wrote that.
    - "If the information is public, do not build a RAG" is stated strongly. A company may still index its own public pages for speed, control and citations. I kept it as "a web search may be enough".
    - "No LLM survives 20 plus rules" is an exaggeration for the strongest models, but the failure of skipping rules is real.
    - BM25 was called "sparse vectors". It is a lexical (sparse) method. Mixing it with semantic search is hybrid search.
  - **Added by me:** the decision flowchart and the document-type table are my organisation of what he said. The nicknames (barcode, price tag, tip of the tongue) are his.
  - **Left out:** Google Drive and Pinecone setup, and the long exchanges about students' own projects, except the ticket design.
  - **Still missing from the recordings:** the five chunk enrichment rules (shared as notes) and the Microsoft chunking guidance link, which was shared but is not in the recording.
- **Added from the Sept 17 session:** the table, transcript, code and ticket rows, FAQ edge cases, the five chunking rules, contextual chunking, the Netflix filter case, and the LlamaIndex parent and child blueprint.
  - **Corrected or softened:**
    - The meeting-transcript text calls a topic model "ML-based topic modelling is best". An LLM classifier or embedding clustering is also fine, and simpler to start with. I kept his advice but did not call it the only choice.
    - "ChatGPT and all understand tables very well, so store CSV" is true for small tables only. I wrote the limit he gave.
    - "Anthropic's contextual chunking raised accuracy many-fold" was not a measured figure in the session. I wrote that it "lifted accuracy a lot" and did not quote a number. Check the published post before quoting one.
    - The speaker said "NoSQL format" for tables. He meant JSON-like records.
  - **Added by me:** the five rules are his, but the layout, the table-versus-SQL split and the worked meeting example are my organisation.
  - **Left out:** notebook housekeeping (mounting Drive, API keys, repeated reruns because of a namespace clash).
- **Left out:** quiz logistics, requests to attend office hours, and general encouragement to practise.

---

[RAG](./README.md) · [Home](../../README.md)
