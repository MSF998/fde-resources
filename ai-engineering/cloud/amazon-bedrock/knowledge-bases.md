# Bedrock Knowledge Bases: managed RAG on AWS

**Source:** FDE course, "Enterprise RAG with Amazon Bedrock" session by Sonali Patwe (Tata Digital), with a live console demo. Complements the do-it-yourself RAG notes in [chunking and ingestion](../../rag/chunking-and-ingestion.md) and [retrieval](../../rag/retrieval.md).

A Bedrock **knowledge base** is AWS's managed version of the RAG pipeline you build by hand with LangChain: load, chunk, embed, store in a vector store, retrieve, generate. The concepts do not change. What changes is who runs each part.

## The pipeline, DIY and managed

```mermaid
flowchart LR
    SRC["Sources: S3, SharePoint, Confluence, Google Drive, web crawler, custom API"] --> S3["S3 bucket: source of truth"]
    S3 -->|"sync: scheduled or on demand, incremental"| ING["Ingestion: parse, chunk, embed"]
    ING --> VS[("Vector store")]
    Q[Query] --> RET["Retrieve API: chunks and citations"]
    VS --> RET
    RET --> GEN["RetrieveAndGenerate API: LLM answers from the chunks"]
```

| Stage | DIY (LangChain and your own stack) | Bedrock knowledge base |
| --- | --- | --- |
| Loading and parsing | A loader library per file type | Built in, including multimodal files (images, audio, video) |
| Chunking | A text splitter you pick and tune | Fixed size, semantic, hierarchical, none, or a custom Lambda function. A fully managed knowledge base uses a default |
| Embeddings | Any open model | Amazon Titan Text Embeddings (v2 shown) or another supported Bedrock model |
| Vector store | Pinecone, Weaviate, Elasticsearch and so on, which you run | Managed store, or your own (the session named Pinecone, MongoDB and Redis as supported) |
| Retrieval | You add hybrid search and re-ranking | Metadata filters, hybrid search and re-ranking are built in |
| Generation | Your prompt template and model call | Retrieve and generate API, or retrieve only and bring your own model |
| Citations | You implement them | Returned with the answer |
| Operations | High: errors, scaling, roles | Low, but you depend on what AWS supports |

## Steps from the demo

1. **Pick the region first.** Choose the one closest to users. Region affects latency and cost, and a knowledge base created in one region is invisible in another, a common mistake.
2. **Create an S3 bucket** and upload a few PDFs or Word files. Settings worth knowing: block public access, access control, **versioning** (roll back a bad upload), tags (infrastructure, sales, manufacturing), and encryption (server-side or key managed, which adds some retrieval time: more security, more latency). Clean the data before uploading, because junk files cost storage and pollute retrieval.
3. **Create the knowledge base** in Bedrock. Choose managed or self-managed, and structured or unstructured data. Give it a name, an optional description, an embedding model and a service role (create new or reuse one).
4. **Add the data source.** S3 is one. Others are SharePoint, Confluence, OneDrive, Google Drive, Salesforce, a web crawler, or a custom source. Every S3 object has an S3 URI. You can point at a bucket in another AWS account.
5. **Set parsing, chunking and sync.** Sync can be on demand or scheduled. Filters keep out heavy or junk files. You can also set a maximum file size and what happens when someone deletes a document.
6. **Sync.** It is incremental: if a file grows from 100 to 105 records, only the 5 new ones are processed. The user needs the right IAM policy to start a sync. Note it as a hands-on gotcha: read-only access was not enough in the demo.
7. **Test.** Ask a question in the console. The details panel shows the retrieved chunks, how many were made, the query, the metadata (document ID, file name) and the raw JSON. Run the same question in different words, ask something that is not in the documents to check for hallucination, and check that citations are real.

**Two deployment styles:** a fully managed store (S3 vectors, serverless, nothing to configure, quick start) or a **customer-managed** vector store, where you choose the chunking method, embedding model, vector store and transformation Lambda. The session also listed other store choices such as Postgres-based and a [GraphRAG](../../rag/graphrag.md) option.

## What to inspect when it answers badly

Same checks as any RAG system: was the right chunk retrieved, was there enough context in the chunk, is the overlap sensible, are the citations correct, and does the answer stay inside the sources. Prepare 3 to 5 test questions. Bedrock also offers a managed **evaluation** service and **Guardrails** for output limits. The advice on data drift: clean out stale and irrelevant data regularly (chat history becomes noise in the index), keep a data person on the team, and tune prompts. See [RAG and agent evals](../../evals/rag-and-agent-evals.md) for how to score it.

## Daily-updating data

"Updates every day" is solved with a scheduled sync from the source, not by retraining a model. Distributors uploaded Excel sheets daily, a nightly job pulled them into S3, and the sync added the new chunks and embeddings. For learning from user conversations, the instructor pointed to a memory layer, and only the useful parts are kept (filtered, then stored in S3). See [AgentCore memory](./agent-core-memory.md).

## Structured data

For tables, a knowledge base can use a **structured data store** with a text-to-SQL path, so a question like "what is this employee's salary?" is answered by a query instead of by reading text chunks. In one customer case a CRM's notes, emails and transcripts went into an unstructured knowledge base and its relational data into a structured one, and a Bedrock agent chose between retrieval and SQL. This matches the "tables go to a database, an agent runs SQL" pattern in [chunking and ingestion](../../rag/chunking-and-ingestion.md#3-document-types).

## DIY or managed: how to decide

| Choose DIY when | Choose managed when |
| --- | --- |
| You need full control, or no vendor lock-in | You need a POC or MVP in days |
| Very high query and ingestion volume, where per-call cost hurts | The use case is a standard enterprise one |
| Sensitive data you do not want in a cloud (healthcare, banking, competitor data) | Your company already runs AWS (or Azure, Google) and has IAM, VPC, key management and logs |
| You want your own vector database, graph retrieval or custom re-ranking | The infrastructure team is small |
| You have an ML team to maintain it | You want scaling on demand |
| Very domain-specific or low-resource language data that general models handle poorly | Time to market matters |

| Trade-off | DIY | Bedrock |
| --- | --- | --- |
| Control and customisation | Maximum | Moderate |
| Operations burden | High | Low |
| Time to production | Long | Minutes to days |
| Upfront cost | Higher | Lower |
| Cost at scale | Can fall once built | Grows with usage, direct API cost is higher |
| Vendor lock-in | Low | Higher |
| Visibility into the index | Full | Less ("retrieval opacity") |

**The conclusion of the session: hybrid is the norm.** Start managed to prove value fast, then move the parts that are sensitive, too costly or too limiting to your own stack. Let compliance drive the architecture. The question is not "DIY or managed" but which parts of the system should be each.

## Cost of ownership: what to count

Engineering effort (building sources and APIs), infrastructure (storage, IAM roles for many users, network, region), the embedding model and overlap (more chunks, more cost), logs (CloudWatch logs can reach terabytes), backups, re-indexing when the data or file types change, outages and patch risk, and scaling (horizontal and vertical, plus token transfer between where the model runs and where answers are shown). When quoting a client, estimate payback time, add a buffer, and ask what data they have and how it will grow. Right-size it: heavy infrastructure for a small app has poor return. A built-in observability view shows throttles, sessions, memory, runtime and token cost.

## Case studies named

| Company | What they did |
| --- | --- |
| Tata Motors (instructor's own work) | Commercial-vehicle sales data from WhatsApp photos, scanned leaflets, business cards, calls and videos in several Indian languages. Sensitive parts stayed off the cloud, the rest used managed services. Live for about one and a half to two years |
| Ring | Global customer support in several languages on knowledge bases, with Lambda functions and an archive bucket for old content. About 7 to 8 seconds end-to-end latency per region and language, with built-in evaluation. Metadata filtering helped cut cost |
| TPI Gap (as named in the session) | A CRM with notes, emails and transcripts. Hybrid retrieval plus text-to-SQL through an agent |
| Others mentioned | NASDAQ (market intelligence), Adobe, AstraZeneca |

I did not verify these customer details. They are as the instructor described them, and the AWS pages are the place to check.

## Interview line

"A Bedrock knowledge base is managed RAG: S3 as the source of truth, a scheduled incremental sync that parses, chunks and embeds, a managed vector store, and retrieve and retrieve-and-generate APIs with citations. I use it to get to a working POC fast, and move parts to my own stack when data sensitivity, cost at scale or control demand it."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is a Bedrock knowledge base? | AWS's managed RAG: ingest from sources, chunk, embed, store, retrieve, with citations |
| What is the source of truth? | Usually an S3 bucket. SharePoint, Confluence, Google Drive, Salesforce and a web crawler also work |
| How does it stay fresh? | Scheduled or on-demand incremental sync. Only new or changed records are processed |
| Which chunking options exist? | Fixed size, semantic, hierarchical, none, or a custom Lambda function |
| Managed vs customer-managed vector store? | Managed is serverless with nothing to configure. Customer-managed lets you choose the store, chunking and embedding model |
| Retrieve vs RetrieveAndGenerate? | Retrieve returns chunks only. RetrieveAndGenerate also calls an LLM and returns a cited answer |
| How do you ask questions over tables? | A structured data store with text-to-SQL, via an agent that routes between retrieval and SQL |
| When avoid managed? | Critical sensitive data, very high volume, need for custom retrieval, strict no-lock-in |
| What is the realistic architecture? | Hybrid: managed for speed, your own stack where control, cost or privacy matter |
| Why does region matter? | Latency and cost. A knowledge base is also only visible in its own region |

## Notes

- **Added from one session**, so there is no second source to cross-check. The demo was live in the AWS console, so button names may differ in your account and over time.
- **Corrections and cautions.**
  - A student asked about fine-tuning daily on new data and on 1,000 employees' conversations. The answer mixed retraining and syncing. Fresh data in a knowledge base is **ingestion**, not fine-tuning. I wrote it that way.
  - The session said a model had to be "trained" or "fine-tuned" for multilingual data. RAG itself does not train the model. Fine-tuning is a separate choice.
  - "Hybrid search and re-ranking are natively supported" was said in a comparison table. Which of them a given knowledge base offers depends on the store and model, so check the current AWS documentation.
  - "Agentic retrieval" and "standard retrieval" options appeared in the test panel, and the explanation was loose (internet versus documents only). I did not describe them in detail.
  - A chunk-size remark said small chunks lose the gist and large chunks add noise. That is the standard trade-off, kept as is.
  - The outage example (airlines and a cloud patch) was used to make a point about availability risk. I kept the risk and dropped the example.
- **Added by me:** the pipeline diagram, the side-by-side table, the decision table, the Q&A, and the link to the structured data pattern.
- **Left out:** the quiz and logistics, handing out the step-by-step Word document (not in the transcript), the credit-card and free-tier discussion beyond the warning not to use sensitive data on a free tier, a student's question about AgentCore (the instructor said agents would be a separate session), and anything resembling credentials.

---

[Amazon Bedrock](./README.md) · [Cloud](../README.md) · [Home](../../../README.md) · [Tree](../../learning-tree.md)
