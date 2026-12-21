# Taxonomy and hierarchical retrieval

**Source:** Sameer, [Taxonomy in Agentic RAGs](https://sameerzaiofficial.substack.com/p/taxonomy-in-agentic-rags) (Substack, Dec 18, 2026). See Notes for what is the article's and what is mine.

**You are here:** stage 6 of 9 in the [RAG flow](./README.md#the-flow). Before this: [retrieval at scale](./retrieval-at-scale.md). Next: [GraphRAG](./graphrag.md), then [evals](../evals/rag-and-agent-evals.md).

[Retrieval at scale](./retrieval-at-scale.md#2-pre-filter) used metadata filters to shrink the search space. This note covers the opposite failure: a filter that is **too narrow** and hides the document that holds the answer. A taxonomy fixes it by telling the system which categories are related.

```mermaid
flowchart LR
    A[Flat filter hides a parent rule] --> B[Build a taxonomy]
    B --> C[Label documents at ingestion]
    B --> D[Label the query]
    C --> E[Five ways to use it at retrieval]
    D --> E
    E --> F[Evaluate against a baseline]
```

## 1. The problem: a filter that hides the answer

- **Example:** a bank with about 100,000 documents. A user asks "What documents do I need for a Home Loan?" You pre-filter on `category = home_loan`.
- **What breaks:** a mandatory rule sits in the **Secured Loan Policy**, which applies to every secured product. Its category is `secured_loans`, so the filter removes it before the search starts. The retriever never sees it.
- **The fix:** record that Home Loan sits under Secured Loans, which sits under Lending. Then the filter can include the parents.

**The debugging question from the article:** when RAG misses an answer, ask "did my filter even allow the retriever to see that sentence?"

## 2. What a taxonomy is

A hierarchy of the concepts in your domain. The article's lending example:

```mermaid
flowchart TD
    L[Lending] --> S[Secured loans]
    L --> U[Unsecured loans]
    S --> HL[Home loan]
    S --> GL[Gold loan]
    S --> LAP[Loan against property]
    U --> PL[Personal loan]
    U --> UBL[Unsecured business loan]
```

- **Store it** in a relational table, a graph database (Neo4j), or a JSON file. The simplest form maps each category to its parent:

```python
parent_of = {
    "home_loan": "secured_loans",
    "gold_loan": "secured_loans",
    "secured_loans": "lending",
    "personal_loan": "unsecured_loans",
    "unsecured_loans": "lending",
    "lending": None,
}
```

- **One taxonomy for the whole organisation.** Ingestion and querying must label against the same one, or the labels will not match.

## 3. Using it: label both sides

### At ingestion

Classify each document against the taxonomy and store the category as metadata on every chunk. A document that covers several categories gets labels per section or per chunk. See [metadata](./chunking-and-ingestion.md#4-metadata).

### At query time

1. **Label the query** with a valid category. Four ways, from cheapest:

| Method | How | Fits when |
| --- | --- | --- |
| Rules | Keyword match: "home loan", "housing loan" | Users use a small, known vocabulary |
| ML classifier | A text classifier trained on sample questions | You have labelled questions |
| Semantic similarity | Compare the query embedding with an embedding of each category's description | No training data, many categories |
| LLM with structured output | The LLM picks one or more categories from the allowed list | Ambiguous or multi-category questions, and you can afford the latency |

   **If confidence is low, do not force a label.** A wrong label filters out the right documents, which is worse than no filter.

2. **Walk up** one or two levels: `home_loan` → `secured_loans` → `lending`.
3. **Build the filter:** `{"category": {"$in": ["home_loan", "secured_loans", "lending"]}}`. This is still an ordinary metadata filter. The taxonomy only chooses its values.

**Caveat:** filtering on three categories does not mean you get results from all three. The top 5 may all come from the Home Loan checklist. Test per-category searches, or use approach 4 below.

## 4. Five ways to use a taxonomy in retrieval

| Approach | How it works | Gain | Cost |
| --- | --- | --- | --- |
| **1. Hard filter** | Query category plus its parents become a strict metadata filter | Precise and fast | Anything outside those categories is excluded, even if relevant |
| **2. Soft filter (boost)** | Retrieve a larger set with no category filter, then add a score boost by category, such as +0.10 for the query's category, +0.07 for its parent, +0.04 for the grandparent | Out-of-category documents (a KYC policy) can still win | Boost values must be tuned with evals |
| **3. Query expansion** | Write extra queries aimed at the parent categories, then merge and re-rank | Surfaces broader policies | More retrieval and re-ranking calls |
| **4. Hierarchical retrieval** | Walk **down**: for "all secured loans", search Home, Gold and Loan Against Property separately and merge | One product cannot fill all top-k slots | One search per child |
| **5. Routing** | Find the category, walk up to the domain (Lending), send the query to that domain's index or agent | You do not search every index | Needs separate indexes or agents |

**Rule that does not bend:** access control and policy validity (version, effective date) stay **hard** filters in every approach, including fallback and parent retrieval. Only the topic category can be soft. See [permissions](./retrieval-at-scale.md#permissions-and-escalation).

**Which to pick:** if the query label is confident and the hierarchy is clean, a hard filter with parents is enough. If labels are uncertain, prefer soft ranking or a broader search to a strict filter. Let an agent widen the search within a fixed retrieval budget.

## 5. Taxonomy vs related ideas

They answer different questions and work together.

| Idea | Hierarchy of | Example | Note |
| --- | --- | --- | --- |
| Parent and child chunking | Parts **within one document** | Find a small chunk, return its section | [Chunking](./chunking-and-ingestion.md#2-chunking-strategies) |
| **Taxonomy** | **Concepts** across documents | Home Loan is a kind of Secured Loan | This note |
| Ontology | Entity **types, relationships and rules** | A Loan is secured by an Asset. A Policy sets eligibility | [Ontologies](../ontologies/what-is-an-ontology.md) |
| Knowledge graph | Specific **facts** | Loan HL101 is secured by Property P101 | [GraphRAG](./graphrag.md) |

A knowledge graph may use an ontology and a taxonomy, but needs neither.

## 6. Where it appears in practice

The article's examples. Figures are the companies' own, as the article reports them.

- **Ring (Amazon):** adds regional metadata at ingestion and filters by the customer's locale at retrieval, with locale-specific prompts and automated evals. Reported about 21% lower infrastructure and operating cost per added locale.
- **LinkedIn:** splits RAG into routing, retrieval and generation. Routing finds the intent (job, company or post) and sends it to an agent. Smaller models route and retrieve, larger models generate, and each stage has its own evals. The article notes LinkedIn did not describe a hierarchical taxonomy, so this is classification and routing, not a taxonomy.
- **Schneider Electric:** an electrical-domain taxonomy, with an LLM scoring each Request for Proposal against each business unit and explaining why. Classification feeds reasoning, not only filtering.
- **Microsoft SharePoint Managed Metadata:** a central Term Store of categories, subcategories and synonyms ("Home Loan", "Housing Loan", "Mortgage"), so teams share one vocabulary. The retrieval logic is still yours to build.

### Research: TaSR-RAG (preprint, March 2026)

Sun et al., *TaSR-RAG: Taxonomy-guided Structured Reasoning for RAG*. Taxonomy at the **entity** level, not the document level:

- Facts become triples (subject, relation, object), and entities get types from a two-level taxonomy adapted from Schema.org.
- A multi-hop question is split into sub-questions with **typed unknowns** (first a software type, then a company type). Intermediate answers are kept and reused, so the model does not mix up which company made which product. No global knowledge graph is built in advance.
- Reported exact match (Qwen2.5-72B, average over HotpotQA, 2WikiMQA, Bamboogle): plain RAG 25.7%, full method 42.3%. Two levels of entity typing beat one (37.0%) and three (37.4%). That is about **entity typing**, not how far to walk up a filter hierarchy, so "two levels" is not a general rule.

## 7. Does it help? Prove it

Build five pipelines with the **same** documents, chunking, embeddings, generator, prompt, access rules and context budget:

| Pipeline | What it adds |
| --- | --- |
| A | Hybrid search and re-ranking (baseline) |
| B | A + flat metadata filter |
| C | A + hierarchical taxonomy filter |
| D | A + taxonomy soft ranking |
| E | A + taxonomy ranking and hierarchical fallback |

- **Retrieval metrics:** Recall@10, Precision@5, MRR, NDCG@10, plus classification F1 and the **wrong-category retrieval rate**.
- **Answer metrics:** correctness and faithfulness. See [RAG evals](../evals/rag-and-agent-evals.md).
- **Ops:** P95 latency and cost per query.
- **Test set:** include ambiguous, cross-category, unseen-wording and broad-policy questions, plus ordinary questions where a taxonomy should not matter. **Report by query type**, because an average can hide a gain on one type and a loss on another.

**Interview line:** "A flat category filter can hide a parent policy that applies. I keep one taxonomy, label chunks at ingestion and queries at runtime, and include parent categories in the filter. If the query label is uncertain I boost by category instead of filtering, but permissions stay hard filters. I compare it against a hybrid-search baseline by query type before shipping it."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What problem does a taxonomy fix in RAG? | A narrow metadata filter that removes a relevant parent-level document before the search |
| What is a taxonomy? | A hierarchy of domain concepts, such as Home Loan under Secured Loans under Lending |
| How do you label a query? | Rules, an ML classifier, embedding similarity to category descriptions, or an LLM with structured output |
| What if the label is uncertain? | Do not force it. Boost by category or search more broadly |
| Hard vs soft filter? | Hard removes everything outside the categories. Soft keeps everything and boosts matching categories |
| What must always stay a hard filter? | Permissions and policy validity |
| How do you stop one product filling all top-k slots? | Hierarchical retrieval: search each child category separately, then merge |
| Taxonomy vs ontology vs knowledge graph? | Concept hierarchy vs types, relations and rules vs specific facts |
| Taxonomy vs parent and child chunks? | Hierarchy between concepts vs hierarchy inside one document |
| How do you prove it helps? | Same pipeline with and without it, retrieval and answer metrics, results reported by query type |

## Notes

- **From the article:** the bank example, the lending tree, the four labelling methods, the walk-up and `$in` filter, the five approaches and the boost values, the company examples, the TaSR-RAG figures, the comparison with ontology and knowledge graphs, the five-pipeline evaluation and the debugging question.
- **Added by me:** the diagrams, the "fits when" column, the gain and cost columns, the "which to pick" line, the interview line and the Q&A. The code is a shortened version of the article's.
- **Not verified:** the company figures and the TaSR-RAG results are as the article reports them. I did not read the original case studies or the preprint.
- **Placement:** the article suggests teaching taxonomy right after metadata filtering and before query routing, ontologies and knowledge graphs, which is why it sits between [retrieval at scale](./retrieval-at-scale.md) and [GraphRAG](./graphrag.md).
- **Relation to the course note on routing:** [retrieval at scale](./retrieval-at-scale.md#routing) says to route with rules, not an LLM, for latency. The article lists an LLM as one labelling option among four. Both hold: use rules where the vocabulary is known, and a classifier or LLM only where it is not.

---

[RAG](./README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
