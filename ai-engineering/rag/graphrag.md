# GraphRAG: retrieval over a knowledge graph

**Source:** Primary: Edge et al., [From Local to Global: A Graph RAG Approach to Query-Focused Summarization](https://arxiv.org/abs/2404.16130) (Microsoft Research, 2024), and the [official GraphRAG documentation](https://microsoft.github.io/graphrag/). Course: Rutvik Acharya's short answer on graph RAG at the end of the Aug 31 session (the full GraphRAG session was deferred and never recorded in the files I have). Most of this note comes from the paper and docs, so see Notes for what is mine and what is the instructor's.

**You are here:** stage 7 of 9 in the [RAG flow](./README.md#the-flow). Before this: [taxonomy and hierarchical retrieval](./taxonomy.md). Next: [evals for RAG](../evals/rag-and-agent-evals.md).

Plain vector RAG finds **chunks that look like the question**. GraphRAG first builds a **map of the entities and relationships** in your documents, then retrieves by walking that map. This note comes after [retrieval](./retrieval.md) and [retrieval at scale](./retrieval-at-scale.md): learn normal retrieval first, because GraphRAG still needs it.

```mermaid
flowchart LR
    A[Vector RAG fails on a question type] --> B[Index: build a graph from the documents]
    B --> C[Search: local or global]
    C --> D[When it pays off, and what it costs]
    D --> E[Interview answers]
```

## 1. The problem it solves

| Question type | Example | Vector RAG | Why |
| --- | --- | --- | --- |
| Specific fact | "What is the notice period in the leave policy?" | Works | One or two chunks hold the answer |
| Multi-hop | "How are Google and Apple connected?" or "Who does the owner of this account report to?" | Struggles | The answer needs facts from several documents joined by a shared entity. Similarity search retrieves chunks about each, not the link between them |
| Global (sensemaking) | "What are the main themes across all 5,000 support tickets?" | Fails | No chunk contains the answer. Top-k retrieval returns a few similar chunks and misses the whole |

The paper's framing: the global question is really **query-focused summarisation** over the entire corpus, and a vector index cannot do that, because you would have to read everything.

## 2. How it works

### Indexing: build the graph once

```mermaid
flowchart TD
    D[Source documents] --> C[Split into text chunks]
    C --> E["LLM extracts entities and relationships from each chunk"]
    E --> G["Merge into one knowledge graph: nodes are entities, edges are relationships, each with a short description"]
    G --> L["Detect communities: clusters of closely linked entities, in levels (Leiden algorithm)"]
    L --> S["LLM writes a summary report for every community"]
    S --> V["Embed entities, text chunks and community reports, store them"]
```

1. **Chunk** the documents, as in [chunking](./chunking-and-ingestion.md).
2. **Extract** entities (people, organisations, places, products) and the relationships between them, using an LLM prompt per chunk. Many chunks mention the same entity, so duplicates are merged and their descriptions summarised.
3. **Build the graph.** Nodes are entities, edges are relationships. Graph databases such as Neo4j store this and are queried with Cypher.
4. **Find communities.** A clustering algorithm (the paper uses Leiden) groups tightly connected entities. Communities nest: small groups sit inside bigger ones.
5. **Summarise every community** with an LLM, bottom up. These community reports are the "pre-computed answers" to global questions.
6. **Embed** what you need for search and store it.

### Querying: two main modes

| | Local search | Global search |
| --- | --- | --- |
| Use for | Questions about specific entities ("what do we know about supplier X and who it works with?") | Questions about the whole corpus ("what are the main themes?") |
| How | Embed the question, match it to entities, then pull in their neighbours, relationships, related text chunks and community reports | **Map-reduce** over community reports. Each report produces a partial answer scored for helpfulness (map). The best partial answers are combined into the final answer (reduce) |
| Cost | Close to normal RAG | High, many LLM calls |

The official docs also describe a **DRIFT** search that starts like a local search and uses community information to widen it. I have not covered it in depth.

**Evaluation in the paper.** On corpora of about a million tokens (podcast transcripts and news articles), GraphRAG answers beat plain vector RAG on **comprehensiveness** and **diversity** for global questions, judged by an LLM head to head. Treat the numbers as the authors' own results on their own data.

## 3. Vector RAG vs GraphRAG

| | Vector RAG | GraphRAG |
| --- | --- | --- |
| Index | Chunks and embeddings | Chunks, entity graph, community summaries |
| Finds | Text that resembles the query | Entities, links between them, and corpus-wide themes |
| Best at | Lookup questions | Multi-hop and global questions |
| Indexing cost | Low | High: LLM calls over the whole corpus, and the graph extraction is the largest part (a third-party article put it near 75%, which I could not confirm in the official docs) |
| Updates | Add or replace chunks | Re-extract and may need to rebuild communities |
| Explainability | Show the chunks | Show the path through entities and the community report |
| Main risk | Wrong chunks | A poor graph (missed or wrong entities and links) gives confident wrong answers |

## 4. When to use it

Rutvik's rule, which matches the paper: use GraphRAG **only when the documents hold real relationships**, such as reporting lines, ownership, billing links, organisations that share a project, or incident to component to team chains. It does not suit **self-contained technical documentation** ("click this option, call this API"), where each page stands alone and a graph adds cost without adding answers.

- **You still need normal retrieval.** With a million documents you need the usual methods (lexical, semantic, filters) to choose where to start. The graph then helps follow relationships from there.
- **Quality is the quality of the graph.** If extraction is poor, a vector RAG will beat it. Measure before committing. An ontology is the main lever on graph quality: see [ontology-guided extraction](../ontologies/ontologies-with-llms.md#2-ontology-guided-graph-extraction).
- **Start with vector RAG.** Move to GraphRAG when your evals show failures on multi-hop or whole-corpus questions. See [RAG and agent evals](../evals/rag-and-agent-evals.md).
- **Cheaper partial versions:** the parent and child chunks in [chunking](./chunking-and-ingestion.md) are a one or two level hierarchy, "not quite a knowledge graph". A folder tree with summaries at each level, read by an agent, gives some of the same benefit.

## 5. Worked example

Corpus: HR and project records for a company. Question: "Which people could cover for the lead of the Atlas project, and who do they report to?"

- **Vector RAG:** retrieves chunks that mention Atlas and its lead. It does not know who else shares the lead's skills or team, because no chunk says it.
- **Local GraphRAG:** finds the entity "Atlas lead", follows `works_on` and `reports_to` edges to teammates and their managers, and gives the model those relationships plus the matching text chunks.
- **Global question** on the same corpus: "What are the main staffing risks across the company?" The map-reduce over community reports answers it, where top-k chunk retrieval cannot.

## 6. Where it appears in practice

- **Neo4j** is the usual graph database for building and querying the graph.
- **Microsoft's open-source `graphrag` package** implements the index and the local and global search described here.
- **Amazon Bedrock** knowledge bases listed a GraphRAG option in their vector store choices. See [Bedrock knowledge bases](../cloud/amazon-bedrock/knowledge-bases.md). I did not verify how it is built.

**Interview line:** "Vector RAG retrieves similar chunks. GraphRAG extracts entities and relationships into a graph, clusters it into communities, and summarises each community, so it can answer multi-hop questions by walking links and global questions by combining community summaries. It costs far more to index, so I use it only when the data has real relationships and my evals show vector RAG failing."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is GraphRAG? | RAG over a knowledge graph of entities and relationships built from your documents, instead of only over chunk embeddings |
| What question can vector RAG not answer? | Whole-corpus questions ("main themes") and multi-hop questions that join facts across documents |
| What are the indexing steps? | Chunk, extract entities and relationships with an LLM, build the graph, detect communities, summarise each community, embed |
| Local vs global search? | Local: start from entities and expand to neighbours. Global: map-reduce over community summaries |
| What is a community? | A cluster of closely linked entities, found by a graph clustering algorithm such as Leiden |
| Why is it expensive? | LLM calls over every chunk to extract the graph, and again to summarise the communities |
| When would you not use it? | Self-contained documents with no cross-links, or when the graph would be poor |
| Do you still need vector search? | Yes, to find the starting point in a large corpus. The graph adds relationships |
| What is the biggest risk? | A weak graph. Wrong or missing links give confident wrong answers |
| How would you decide? | Run vector RAG, evaluate, and move to GraphRAG if multi-hop or global questions fail |

## Notes

- **Sources and what is mine.** The course content is Rutvik's short explanation (a graph of entities and relationships, walked like a path, the multi-hop Google and Apple example, "still need the traditional algorithms", "not for technical documentation", HR and billing examples). The indexing pipeline, communities, local and global search, DRIFT and the evaluation summary come from the paper and docs, which I searched but did not read in full. Treat details such as the use of Leiden as the paper's, not the course's.
- **Not verified:** the 75% indexing cost share (third-party), Bedrock's GraphRAG implementation, and current command names or defaults in the open-source package, which change between versions.
- **Why this note exists:** the file named "knowledge graphs and GraphRAG" from Sept 22 contained evals, not graph material, and the instructor deferred the topic. See [RAG and agent evals](../evals/rag-and-agent-evals.md).
- **Added by me:** both diagrams, the comparison tables, the worked example (illustrative, not from a source) and the Q&A.
- **Left out:** setup commands, prompt-tuning options, other graph variants and a banking dispute-resolution design question that was asked but answered only as general system design.

---

[RAG](./README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
