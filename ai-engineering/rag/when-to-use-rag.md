# When to use RAG: decide before you build

**Source:** FDE course, Sept 15 advanced RAG session (the retrieval decision framework) and its quiz. Instructor Sameer Dubey.

**You are here:** stage 2 of 8 in the [RAG flow](./README.md#the-flow). Before this: [RAG foundations](./notes.md). Next: [chunking and ingestion](./chunking-and-ingestion.md).

An FDE is expected to say **when not to build RAG**. Interviewers often ask a question where RAG is the wrong answer, and candidates start explaining re-ranking. This note gives the order to think in: first whether to retrieve, then which retrieval, then what to use if not retrieval. You can also give the same steps to an agent as a system prompt so it decides whether to call the retrieval tool, a web search or nothing.

```mermaid
flowchart TD
    Q[Question arrives] --> A{"Step 1: Can the model answer from its own knowledge, with a low cost of being wrong?"}
    A -->|yes| N[Answer directly, no retrieval]
    A -->|no| R{"Step 1: Which of the four reasons applies?"}
    R -->|"behaviour is the problem, not knowledge"| F["Step 3: fine-tune"]
    R -->|"the whole document must be read"| LC["Step 3: long context"]
    R -->|"missing or changing facts"| T{"Step 2: Which kind of retrieval?"}
    T -->|exact ID or error code| L[Lexical search, BM25]
    T -->|filters on structured data| S[SQL or structured lookup]
    T -->|user does not know the term| SE[Semantic search]
    T -->|natural question over documents| RAG[RAG]
```

## At a glance

| Situation | Best approach | Why |
| --- | --- | --- |
| Answer from private, current documents, with evidence for every claim | RAG with citations | Retrieval is what lets you say where each fact came from |
| Look up an exact item, such as "model XJ9 under 4,000" | Lexical (keyword) search | A model number cannot be embedded meaningfully. You want a Ctrl-F |
| Different words for the same idea ("charging thingy" vs "USB-C power adapter") | Semantic search | It matches meaning, not spelling |
| Answers are right but the tone keeps drifting, even with longer prompts | Fine-tuning | Tone and style are behaviour. RAG adds knowledge, not style |
| A 600-page agreement defines a term on page 18, changes it on page 241 and adds an exception on page 577 | Long context | Missing any one page changes the answer, so bring all the connected parts |

Two terms in the table:
- **RAG with citations:** retrieval-augmented generation where the answer points back to the source of each claim (document, page or chunk). Because the chunks were retrieved, the system knows where they came from. A model answering from memory cannot give that receipt.
- **Semantic search:** search by meaning, not matching letters. Text becomes embeddings and the closest vectors win, so "charging thingy" finds "USB-C power adapter". It is the wrong tool for an exact identifier like "XJ9", which has no meaning to embed. See [the retrieval ladder](./retrieval.md#3-choosing-a-method-the-retrieval-ladder).

## Step 1. Do you need retrieval?

Give the model real sources when one of these four reasons applies (the instructor's own labels):

| Reason | Meaning |
| --- | --- |
| Cost of a mistake | Hallucination alone is not the point. If a wrong answer is expensive (a wrong medical or policy answer posted on LinkedIn), feed the model real sources |
| News cycle | Facts changed this morning. This calls for retrieval, but not necessarily RAG: a news API or web search is often better |
| Internet gap | The information is private to the company (annual reports, legal documents, policies). If it is public, a web search may be enough |
| Receipt requirement | The user wants sources or quotes, so the model cannot answer from its training |

If none applies and a wrong answer is cheap, answer directly.

### Why not just use a bigger context window?

From the Aug 31 session (Rutvik). A standard interview question: "why not put all 10,000 documents into a 1M to 2M token window?"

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

## Step 2. Which retrieval?

Once you have decided to retrieve, match the question to a pattern (the nicknames are the instructor's):

| Pattern | Example | Use |
| --- | --- | --- |
| Barcode | A part number, error code or unique ID | Lexical search (Ctrl-F, Elasticsearch, BM25), not embeddings. An identifier has no meaning to embed. Mixing BM25 with semantic search is hybrid search, which is a different design |
| Price tag | "Shoes under 5,000 available in 24 hours" | Structured data with filters: SQL, JSON or a dictionary. RAG can imitate it with metadata filtering, but not as well |
| Tip of the tongue | "That charger thingy" (the user does not know "AC adapter") | Semantic search. Modern embedding models split rare words into sub-word pieces, so they cope with slang |
| Question format | "How do I reset my password?" over a policy | RAG |

## Step 3. If not retrieval, then what?

| Option | Use it when | The instructor's scenarios |
| --- | --- | --- |
| Fine-tuning | Behaviour is the problem | **Token tax:** every question retrieves 50 chunks or 200,000 words, so you pay for the same facts again and again. **Voice drift:** the answer starts to sound like the blunt policy documents in the context. **Instruction overload:** the documents hold 20 to 200 sequential rules and the model skips some. **New skill gap:** the model was never trained on the skill (his example was conversing in Vedic Sanskrit) |
| Long context | The answer needs the whole document | **Summary problem:** "summarise all of these". **Connect the dots:** a fact on page 2 contradicts one on page 200. **Bad chunks:** Excel files and long tables, where a code interpreter is better than ingesting the data. **Vibe search:** "which emails have negative sentiment" needs the model to read each email, not match topics |

Do not use fine-tuning to "own" facts that change. If documents change overnight, neither RAG nor fine-tuning fits. Use an API, web search or a file-system agent.

**How long context is used in practice.** Organise the documents as a **knowledge graph**, or as a **folder tree**: one folder per document, sub-folders per heading, a `content.txt` at the leaf, and a **summary** at each level. An agent with a shell (bash or CMD, the "harness") reads the top summaries and descends only where the answer may be. This is what coding agents do, and it saved tokens in his own agents. For the graph option see [GraphRAG](./graphrag.md). For why long context alone is not enough see [why retrieve](./when-to-use-rag.md#why-not-just-use-a-bigger-context-window).

**Interview line:** "Before RAG I ask four things: how costly is a wrong answer, does the information change, is it private, and do users need sources. Then I choose between lexical, structured, semantic or RAG, and I consider fine-tuning for behaviour and long context when the whole document matters."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| When is RAG the wrong answer? | When the model already knows it and a wrong answer is cheap, when the facts change by the hour (use an API or search), or when the problem is behaviour, not knowledge |
| Which search for an exact model number? | Lexical, because identifiers do not embed well |
| Which search when the user does not know the term? | Semantic search |
| Which approach for drifting tone? | Fine-tuning, not more retrieval |
| When does long context beat RAG? | Summaries, connecting facts across a whole document, tables and "vibe" questions that need every item read |
| Why not fine-tune to store facts? | It is an unreliable way to store them, and they go stale |
| Why not stuff everything into a 1M-token window? | Noise, lost in the middle, quality drop before the limit, cost, latency, poisoning, and no way to cite or protect sources |
| What are the four reasons to retrieve? | Cost of a mistake, news cycle, internet gap, receipt requirement |

## Notes

- **Moved here from** the first section of [chunking and ingestion](./chunking-and-ingestion.md), because "should I use RAG" is a decision made before chunking, and it made that note hard to follow. The content is the same, merged into one sequence. The opening quiz table and the decision framework were two overlapping tables, so they are now "at a glance" and the three steps.
- **Corrected or softened:**
  - "Fine-tuning is owning your own house, you train the model to ingest all the information." Fine-tuning changes behaviour well, but it is an unreliable way to store facts. I kept it for token cost, tone, rules and new skills.
  - "Embeddings understand slang through the word's etymology." The real mechanism is sub-word tokenisation (BPE or WordPiece), which splits a rare word into known pieces. I wrote that.
  - "If the information is public, do not build a RAG" is stated strongly. A company may still index its own public pages for speed, control and citations. I kept it as "a web search may be enough".
  - "No LLM survives 20 plus rules" is an exaggeration for the strongest models, but the failure of skipping rules is real.
  - BM25 was called "sparse vectors". It is a lexical (sparse) method. Mixing it with semantic search is hybrid search.
- **Also moved here:** the long-context argument from the Aug 31 session (previously in the retrieval note), since it is a decision-stage question.
- **Added by me:** the diagram's routing of fine-tuning and long context, the "at a glance" merge, the two term definitions and the Q&A. The nicknames (barcode, price tag, tip of the tongue) and the four reasons are the instructor's.
- **Left out:** Google Drive and Pinecone setup, and the long exchanges about students' own projects.

---

[RAG](./README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
