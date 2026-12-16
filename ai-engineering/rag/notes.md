# RAG

**Source:** FDE course, technical session 16, and the Week 1 Tech session 2 (the example below)

**Flow:** this is stage 1. Next: [chunking and ingestion](./chunking-and-ingestion.md), then [retrieval](./retrieval.md). See the [RAG flow](./README.md#the-flow).

## Going In

- attention mechanisms: importance of cross dependency of words
  - each word is attending to each other word

- context window
  - number of tokens an LLM can attend to

- context rot
  - llm does not attend to all the other tokens due to higher number of tokens

## Key Concepts

- RAG
  - ingestion
  - Retrieval
  - Generation

- Types of RAG
  - self RAG
    - llm decides if retrieval is required
    - is relevant
    - is useful
    - is supporting
    - stage of evaluation
      - post generation stage
  - corrective RAG
    - stage of evaluation
      - retrieved output
      - is the retrieval useful
  - hybrid RAG
    - decide
      - No RAG, keyword based search, semantic, regex (grep)
  - graph RAG (see [GraphRAG](./graphrag.md))
    - knowledge graph
      - graph representation of our data
      - neo4j

- Chunking
  - divide a large doc into small parts
  - why to chunk
    - loss of info if not chunked,
    - to maintain vector quality
  - should not be too small or too large
  - chunking strategies
    - page chunking
      - one page, one chunk
    - delimiter chunking
      - choose a delimiter
    - recursive character chunking
    - proposition chunking
  - character text splitter
    - define
      - delimiter
      - chunk size
      - chunk overlap
  - recursive character text splitter
    - sequence decided to follow
      - \n -> newline
      - ' ' -> separator
      - " " -> character

- Embedding
  - Mathematical representation of a word.
  - embedding model
    - a model which takes in a word and gives out a vector representation and stores it in a vector DB
    - vectors hold the meaning of the entire text
- Retrieval
  - use the same embedding model used during ingestion
  - use cosine similarity
  - the input question also converts into vector representation using the same embedding models
- the retrieval step is carried out using cosine similarity. Two vectors are considered close if the angle between them is small.

## Worked example: company leave policy

Used in Week 1 to show why RAG exists. For the wider picture (context window, context rot, context engineering) see the [foundations notes](../foundations/notes.md#7-context-engineering-rag-and-tool-calls).

- **Problem:** "How many days of leave can I take as per my company policy?" The model does not know your policy, and a 7,000 page document will not fit the context window. Even if it fit, it would crowd out the model's own memory.
- **Ingest:** each page is a chunk. An embedding model turns each page into a vector, and the vectors go into a vector database.
- **Retrieve:** the question becomes a query vector. The retriever finds the most similar vector, say page 5000.
- **Generate:** the question plus page 5000 go to the LLM, which answers from that page.
- **Why the name:** retrieval because you fetch the page, augmentation because the LLM is given the page with the question, generation because it writes the reply.
- Context engineering can also be done with a tool call, such as a web search, which returns extra context to the LLM.
