# Text-to-SQL table retrieval: finding the right tables before writing the query

**Source:** [CSR-RAG: An Efficient Retrieval System for Text-to-SQL on the Enterprise Scale](https://arxiv.org/abs/2601.06564), Rajpreet Singh, Novak Boškov, Lawrence Drabeck, Aditya Gudal and Manzoor A. Khan, arXiv, 10 January 2026. Found via The Daily Diff (tdd.cat), 2026-12-18.

**Read first:** [Chunking and ingestion: tables](./chunking-and-ingestion.md#34-tables), [GraphRAG](./graphrag.md), [Bedrock Knowledge Bases: structured data](../cloud/amazon-bedrock/knowledge-bases.md#structured-data)

Academic text-to-SQL benchmarks such as Spider and BIRD hand the model the relevant tables and columns together with the question. An enterprise database has hundreds of tables and thousands of columns, so the full schema does not fit in a prompt and **something must first pick the tables**. The paper proposes CSR-RAG, a hybrid retriever with three parts (contextual, structural and relational) that returns a ranked list of `table.column` pairs to an LLM that writes the SQL. It reports over 80% recall, up to 40% precision and about 30 ms average latency on commodity hardware.

## 1. Why benchmarks mislead here

The authors compare Spider and BIRD with their own anonymized enterprise database (values from the paper's Figure 1; for tables per query the paper describes the value as the spread, not the average):

| Measure | Spider | BIRD | Enterprise |
| --- | --- | --- | --- |
| Tables per query (spread) | 0.9 | 0.9 | 3.3 |
| Columns per table | 10.2 | 65.0 | 162.0 |
| Foreign keys per table | 2.35 | 2.46 | 8.23 |

About a quarter of enterprise queries need 7 or more tables, and some tables have 10 or more foreign keys. The conclusion: public benchmarks underrepresent large, join-heavy queries, which are exactly the ones a client will ask.

## 2. The pipeline

```mermaid
flowchart LR
    Q[Question] --> C[Contextual RAG: similar past question and SQL pairs]
    Q --> S[Structural RAG: schema knowledge graph]
    C --> U[Candidate tables]
    S --> U
    U --> R[Relational RAG: rank table.column pairs on a join hypergraph]
    R --> G[LLM SQL generator gets the top h pairs]
```

Contextual and structural retrieval run in parallel. Their tables feed the relational step, which returns the final ranked list.

### 2.1 Contextual RAG: reuse what similar questions needed

- The idea: **similar questions lead to similar SQL**.
- The question is enriched with schema text (table names, column names and their descriptions), then embedded with a Sentence-BERT style encoder.
- The system retrieves the top-k most similar **question and SQL pairs** from a ground-truth set and returns the union of the tables those queries used.
- Cosine similarity performed about the same as BM25.
- `k` is the knob: larger k brings more tables, including more unneeded ones.

This needs a log of real questions with correct SQL. That is the "ground-truth traces" the paper uses.

### 2.2 Structural RAG: a deterministic schema graph

- The schema is turned into triplets of the form `<field, "Relation", table>`, where the relation means "is a column of".
- The graph is built **deterministically from the schema**, not by an LLM. The authors tried LLM-generated triplets and found the predicates inconsistent and slow.
- It returns the top-l triplets. `l` plays the same role as k.

### 2.3 Relational RAG: rank by how tables join

- A **hypergraph** is built from the candidate tables: each table is a node and each column is a hyperedge connecting the tables that are likely to join on it. A column that joins many tables gives a hyperedge with many nodes.
- Each table and column combination is scored by cosine similarity between the question and the concatenated table and column text, divided by a weight, then sorted.
- The top `h` `table.column` pairs go to a fine-tuned LLM query generator.

## 3. Results

Data: one anonymized enterprise database, evaluated as four schema groups. The paper does not say how many questions were evaluated.

| Group | Tables | Columns |
| --- | --- | --- |
| 1 | 50 | 701 |
| 2 | 100 | 1,486 |
| 3 | 200 | 2,567 |
| 4 | 246 | 3,021 |

Findings (most exact values are only in the paper's figures):

- **Contextual RAG, run iteratively** with a smaller k on each pass, raises precision and lowers recall moderately. A very small k in one step (2 or 4) retrieves too little.
- **Structural RAG alone** follows the same trend, but recall drops sharply, because the graph has no context about how tables are used.
- **The two combined** give the best (k, l) settings per group. The authors expect the trend to hold elsewhere, though the best values may differ.
- **Headline:** over 80% recall and up to 40% precision for table retrieval.
- **Latency:** about 30 ms average for the whole pipeline on an Intel Xeon Gold 5317, which the authors call negligible next to the LLM's SQL generation.

## 4. Limitations

From the paper and its gaps:

- One enterprise database, with no count of evaluated queries and no public dataset.
- No baselines were run. Related systems are compared only in words (for example an agentic hybrid retriever, HYBGRAG, is said to have prohibitive latency).
- Precision is modest: with 40% precision, more than half of what is passed on is not needed. The design accepts that, because a missing table breaks the query while an extra one only costs prompt space (my reading, not stated in the paper).
- No end-to-end SQL accuracy is reported.
- k, l and h need tuning per database.

## What this means for an FDE

1. **Treat table selection as its own retrieval problem with its own eval.** Measure table recall at the size you will pass to the LLM before you look at SQL accuracy. A missing table cannot be fixed by a better prompt.
2. **Start collecting question and SQL pairs on day one.** Analysts' saved queries, BI dashboards and the pilot's corrected queries are the corpus for contextual retrieval, and they double as the eval set.
3. **Build the schema graph from the catalog, not from an LLM.** Table, column and foreign key metadata are already exact. Spend LLM effort on column descriptions instead.
4. **Rank by joins.** In a join-heavy warehouse, the columns that connect candidate tables matter as much as the ones that match words in the question.
5. **Do not trust a Spider or BIRD score as evidence for the client.** Count the client's tables per query and foreign keys per table and build a small eval from their own logs.
6. **Retrieval is cheap compared with generation** (about 30 ms here), so favour recall and let the SQL model ignore extra tables.

**Interview line:** "In enterprise text-to-SQL the hard step is picking 5 tables out of 3,000 before the model writes anything. I combine similar past queries, a schema graph and join structure, tune for table recall, and evaluate on the client's own query logs rather than Spider."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Why is enterprise text-to-SQL harder than Spider or BIRD? | The schema is too big for the prompt, and queries need more tables and joins (162 columns and 8.23 foreign keys per table in the paper's database, and about a quarter of queries need 7 or more tables) |
| What does contextual retrieval retrieve? | Past question and SQL pairs similar to the new question, then the tables those queries used |
| Why build the schema graph deterministically? | LLM-generated triplets had inconsistent predicates and were slow |
| What is the hypergraph for? | Tables are nodes and join columns are hyperedges, so candidates are ranked by how they connect |
| What did it achieve? | Over 80% recall, up to 40% precision, about 30 ms average latency |
| Main weakness of the evidence? | One private database, no baselines and no end-to-end SQL accuracy |

## Sources and changes

- **From the article:** everything above unless marked. The paper was read on its arXiv abstract page and full PDF.
- **Added by me:** the mermaid diagram, the table layouts, the explanation of why recall is favoured over precision (marked in section 4), the links to existing notes and the "What this means for an FDE" section.

---

[RAG](./README.md) · [Home](../../README.md)
