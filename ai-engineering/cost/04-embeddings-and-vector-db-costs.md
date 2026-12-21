# Embeddings and vector database costs

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Read first:** [Chunking and ingestion](../rag/chunking-and-ingestion.md), [retrieval at scale](../rag/retrieval-at-scale.md)

*Question this note answers: what does the retrieval half of a RAG system cost, and which line of it actually matters?*

## Why it matters to me

My RAG work uses Bedrock Knowledge Bases, Kendra and pgvector, and clients ask "how much to index our knowledge base?" The honest answer is usually "embedding is almost free; the database's minimum monthly bill is what you pay". I want to be able to show that with numbers.

Prices read on **21 December 2026**. They change; check before quoting.

## 1. The four cost lines

| Line | When you pay | Driven by |
| --- | --- | --- |
| Embed the corpus | Once, then again for every changed document | Tokens in the corpus × overlap |
| Embed each query | Every search | Tokens per query (tiny) |
| Store vectors | Every month | Number of chunks × dimensions × 4 bytes, plus metadata |
| Search | Every month | Queries, or capacity hours, or a monthly minimum |

**Re-embedding is the hidden one.** Vectors from two embedding models can't be mixed, so changing models means embedding the whole corpus again (see [pgvector: embedding model lock-in](../rag/pgvector-in-production.md#2-embedding-model-lock-in)). Budget for it once a year or at every model change.

## 2. Embedding prices (per million tokens)

| Model | Price |
| --- | --- |
| OpenAI text-embedding-3-small | $0.02 |
| OpenAI text-embedding-3-large | $0.13 |
| Bedrock Titan Text Embeddings V2 | $0.02 ($0.01 batch) |
| Bedrock Cohere Embed v4 | $0.12 |
| Google gemini-embedding-2 | $0.20 ($0.10 batch) |

## 3. Storage size

```
raw vector bytes = chunks × dimensions × 4      (float32 is 4 bytes per number)
```

Metadata (the chunk text, source, permissions) often adds as much again. More dimensions double storage and search work, so a 3,072-dimension model is not free even if the embedding call is cheap. Quantised vectors (8-bit or binary) shrink this, if the database supports them.

## 4. Four ways vector databases charge

| Model | Example (us-east-1 or list price) | What it means |
| --- | --- | --- |
| Usage with a monthly minimum | Pinecone Standard: $0.33 per GB-month, $16 to $18 per million read units, $4 to $4.50 per million write units, **at least $50 a month**. A query uses 1 read unit per GB of the namespace searched (minimum 0.25) | Small systems pay the minimum |
| Capacity hours | OpenSearch Serverless: **$0.24 per OCU-hour** = $175.20 per OCU-month. Indexing and search are separate OCU lines in the price list | You pay for capacity whether or not anyone searches |
| Object storage vectors | S3 Vectors: $0.06 per GB-month stored, $0.20 per GB written, plus query requests and bytes processed | Very low floor, higher latency; read the S3 pricing page's vectors section for the query fees |
| Inside a database you already run | pgvector in the client's Postgres | Marginal storage and CPU on an existing bill; ops work is yours |

[Bedrock Knowledge Bases](../cloud/amazon-bedrock/knowledge-bases.md) is not a separate line: you pay the embedding model and whichever vector store it writes to.

## Worked example: index 50,000 knowledge articles

**Assumptions:** 50,000 articles of about 1,500 tokens = 75M tokens. Chunks of 500 tokens with 50 overlap, so each chunk adds 450 new tokens.

```
chunks          = 75,000,000 ÷ 450              = 166,667
tokens embedded = 166,667 × 500                  = 83.3M
```

**Embedding, one off:**

| Model | 83.3M tokens × price |
| --- | --- |
| text-embedding-3-small or Titan V2 | $1.67 |
| Cohere Embed v4 | $10.00 |
| text-embedding-3-large | $10.83 |

**Storage:** 166,667 × 1,536 × 4 = 1.02 GB of raw vectors (0.68 GB at 1,024 dimensions, 2.05 GB at 3,072). Add about 0.33 GB of chunk text (2 KB each): **about 1.35 GB**.

**Search:** the RAG chatbot from [worked examples](./03-worked-examples.md#example-2-it-helpdesk-rag-chatbot-a-conversation) makes 45,000 searches a month.

| Store | Monthly |
| --- | --- |
| Pinecone Standard | Usage: storage 1.35 × $0.33 = $0.45; reads 45,000 × 1.35 RU = 60,750 RU × $16 to $18 per M = about $1. **Bill: the $50 minimum** |
| OpenSearch Serverless | One indexing and one search OCU running all month: 2 × $175.20 = **$350.40** (check the page for the minimum OCUs and redundancy) |
| S3 Vectors | Storage 1.35 × $0.06 = $0.08; first upload 1.35 GB × $0.20 = $0.27 once; plus query fees |
| pgvector on the client's existing Postgres | Near zero on top of what they already pay |
| Query embeddings | 2.25M tokens × $0.02 = $0.05 |

**What the example shows:** embedding the whole knowledge base once costs less than a coffee, and usage-based search costs a dollar. The decision is the floor: a $50 minimum, a $350 capacity bill, or nothing extra in an existing database. At this size, choose on latency, filtering, security and who runs it, not on per-query price. At 100 million chunks the usage lines start to matter, so recompute.

**Interview line:** "For RAG retrieval I estimate four lines: embed the corpus once, embed each query, store vectors as chunks times dimensions times 4 bytes, and search. For a typical enterprise knowledge base the embedding is a few dollars, so the real cost is the vector store's floor, a monthly minimum or capacity hours, plus re-embedding whenever we change model."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Raw size of 1M vectors at 1,536 dimensions? | 1M × 1,536 × 4 bytes ≈ 6.1 GB |
| Why is re-embedding a cost? | Vectors from different models can't be mixed; a model change means embedding everything again |
| What usually dominates retrieval cost at small scale? | The vector store's minimum or capacity charge |
| How does Pinecone count a query? | 1 read unit per GB of namespace searched, minimum 0.25 |
| Cost of embedding 75M tokens with a $0.02 model? | $1.50 (plus overlap) |

## Interview questions

1. A client wants to index 2 million SharePoint pages. Walk through the estimate.
2. Why might you pick pgvector over a managed vector database even if the managed one is cheaper per query?
3. How does moving from 1,536 to 3,072 dimensions change the cost and the quality question?
4. What changes in the estimate if documents change daily?

## Sources

All read on 21 December 2026.

- [Pricing](https://developers.openai.com/api/docs/pricing) and [text-embedding-3-small](https://developers.openai.com/api/docs/models/text-embedding-3-small), OpenAI API docs
- [Gemini Developer API pricing](https://ai.google.dev/gemini-api/docs/pricing), Google AI for Developers
- [Pinecone pricing](https://www.pinecone.io/pricing/), Pinecone
- AWS Price List API offer files for AmazonBedrock (Titan and Cohere embeddings), AmazonES (OpenSearch OCU) and AmazonS3 (S3 Vectors), us-east-1; see also [Amazon OpenSearch Service pricing](https://aws.amazon.com/opensearch-service/pricing/) and [S3 pricing](https://aws.amazon.com/s3/pricing/)

---

[Up one level](./README.md) · [Next: self-hosting vs API](./05-self-hosting-vs-api.md) · [Tree](../learning-tree.md)
