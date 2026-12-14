# RAG

**Source:** FDE course, technical session 16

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
  - graph RAG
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
