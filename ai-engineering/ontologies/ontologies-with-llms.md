# Ontologies with LLMs: guided extraction, grounding, text-to-SPARQL and ontology-grounded RAG

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Read first:** [SPARQL and SHACL](./sparql-and-shacl.md), [GraphRAG](../rag/graphrag.md), [What an ontology is](./what-is-an-ontology.md)

*Question this note answers: where exactly does an ontology make an LLM system better (building the graph, linking entities, writing queries, retrieving context, drafting the ontology itself), and what do the published numbers say?*

## Why it matters to me

My GraphRAG note ends with "quality is the quality of the graph", and this note is how you control that quality. For the ServiceNow knowledge-gap detector, an ontology decides whether "Payroll", "payroll app" and "PAYROLL-PRD" become one node or three. For my Islamic Q&A RAG, a small ontology of madhhab, ruling, evidence and scholar would stop the retriever mixing positions from different schools. And the text-to-SPARQL results here are the best published argument I know for putting a semantic layer in front of an enterprise database before letting an agent query it.

## 1. Five places an ontology helps

| Stage | Without an ontology | With an ontology | Evidence (section) |
| --- | --- | --- | --- |
| Building a graph from text | The LLM invents labels: `Company`, `Corp`, `Organisation` | Extraction limited to allowed types and relations | 2 |
| Linking mentions to IDs | The LLM guesses IDs and often invents them | Lookup in the ontology gives real IDs | 3 |
| Answering questions over data | Text-to-SQL on cryptic tables | Text-to-SPARQL over business concepts, plus deterministic checks | 4 |
| Retrieving context for RAG | Similar chunks, or a schema-light graph | Facts organised by the domain's concepts | 5 |
| Building the ontology itself | Weeks of expert modelling | LLM drafts, expert reviews | 6 |

## 2. Ontology-guided graph extraction

Every major toolkit lets you pass the ontology's classes and relations as a schema and drop anything outside it:

| Library | Schema parameters | Strict switch |
| --- | --- | --- |
| LangChain `LLMGraphTransformer` (now in `langchain_neo4j`) | `allowed_nodes`, `allowed_relationships` (strings or (source, relation, target) tuples), `node_properties` | `strict_mode=True` (the default) |
| LlamaIndex `SchemaLLMPathExtractor` | `possible_entities`, `possible_relations`, `kg_validation_schema` (which relations each entity type may use) | `strict=True` |
| Microsoft GraphRAG | `entity_types` (default: organization, person, geo, event) | Prompt-based |
| Neo4j LLM Knowledge Graph Builder | Graph schema configured in the app (uses the LangChain transformer) | Optional, recommended |
| OntoGPT / SPIRES | A full LinkML schema; recursive prompts per class | Grounds every value to an ontology ID |

Illustrative LangChain setup, not run (parameter names from the reference page; the tuple order is the usual reading and should be checked against the source):

```python
from langchain_neo4j.graph_transformers.llm import LLMGraphTransformer

transformer = LLMGraphTransformer(
    llm=llm,
    allowed_nodes=["Incident", "Application", "Database", "Server", "KnowledgeArticle"],
    allowed_relationships=[
        ("Incident", "AFFECTS", "Application"),
        ("Application", "DEPENDS_ON", "Database"),
        ("Database", "DEPENDS_ON", "Server"),
        ("Incident", "RESOLVED_BY", "KnowledgeArticle"),
    ],
    strict_mode=True,
)
graph_docs = transformer.convert_to_graph_documents(ticket_documents)
```

**What a schema fixes and what it does not.**

- It stops **type drift**: every organisation is an `Organization`, not five spellings.
- It does **not** stop **instance duplicates**: "IBM" and "International Business Machines" are still two nodes. CORE-KG (2025) used type-aware extraction and coreference on court cases and still had about 20% duplicate nodes (down from 30%). Entity resolution is a separate step (section 3).
- Strict mode trades recall for precision: off-schema facts are dropped silently. **Log what was dropped**; it is your best list of gaps in the ontology.
- Changing GraphRAG's four default `entity_types` to the client's classes is the cheapest way to make a GraphRAG index follow an ontology.

**Worked example: the same check in plain Python** (run locally). The rules come from the ontology; the input is what an LLM might return.

```python
CLASSES = {"Incident", "Application", "Database", "Server", "KnowledgeArticle"}
ALLOWED = {
    ("Incident", "AFFECTS", "Application"), ("Incident", "AFFECTS", "Server"),
    ("Application", "DEPENDS_ON", "Database"), ("Database", "DEPENDS_ON", "Server"),
    ("Incident", "RESOLVED_BY", "KnowledgeArticle"),
}
ALIASES = {"payroll": "payrollApp", "payroll app": "payrollApp", "db-01": "db01"}

def check(extracted):
    ok, rejected = [], []
    for t in extracted:
        s, s_type, rel, o, o_type = t
        s, o = ALIASES.get(s.lower(), s), ALIASES.get(o.lower(), o)
        if s_type not in CLASSES or o_type not in CLASSES:
            rejected.append((t, "unknown class"))
        elif (s_type, rel, o_type) not in ALLOWED:
            rejected.append((t, "relation not allowed for these types"))
        else:
            ok.append((s, rel, o))
    return ok, rejected

llm_output = [
    ("INC001", "Incident", "AFFECTS", "Payroll App", "Application"),
    ("payrollApp", "Application", "DEPENDS_ON", "db-01", "Database"),
    ("INC001", "Incident", "CAUSED_BY", "Bob", "Person"),
    ("db01", "Database", "AFFECTS", "srv9", "Server"),
]
```

Output:

```
kept: [('INC001', 'AFFECTS', 'payrollApp'), ('payrollApp', 'DEPENDS_ON', 'db01')]
rejected: INC001 CAUSED_BY Bob -> unknown class
rejected: db01 AFFECTS srv9 -> relation not allowed for these types
```

The alias table merged "Payroll App" and "db-01" into the canonical IDs; the type rules rejected an invented class and a relation in the wrong direction. In production the alias table is replaced by grounding (section 3) and the rules by SHACL shapes.

## 3. Grounding: map mentions to real IDs, never ask the LLM for IDs

**Grounding** (entity linking, normalisation) means mapping a text mention to the canonical ID of a concept in the ontology.

SPIRES (Caufield et al., Bioinformatics 2024) shows why the lookup must not be the LLM's job: asked directly for Gene Ontology IDs, GPT-3.5 returned 3 correct out of 100; with SPIRES, which lets the LLM extract the text and then grounds it through ontology lookup services, 98 out of 100 were correct. The same pattern appears in medical coding (see [healthcare ontologies](./healthcare-ontologies.md#7-llms-and-clinical-codes)).

A grounding step usually is: candidate generation (exact label and synonym match, then embedding search over labels and definitions) → the LLM or a scorer picks among real candidates → reject if the best score is below a threshold, and queue for a human.

**Validate before loading.** SHACL is the deterministic gate. Lin et al. (2025) gave four LLMs a broken knowledge graph, its SHACL shapes and the validation report, and asked for repairs:

| Measure | Average over 4 models and 9 prompts |
| --- | --- |
| Repairs that were valid SPARQL | 97.35% |
| Repairs that made the shapes pass | 86.17% |
| Repairs that recovered the exact original graph | 49.94% |

Two lessons: passing SHACL does not mean the facts are right, and giving the model **only the violated shapes** (not the whole ontology) worked better (semantic validity 87.87% vs 82.70%).

## 4. Text-to-SPARQL: the strongest evidence for a semantic layer

Sequeda, Allemang and Jacob (data.world, 2023) asked GPT-4 43 business questions over a 13-table slice of an insurance data model, once as SQL over the tables and once as SPARQL over an OWL ontology mapped to the same tables:

| Question and schema complexity | SQL accuracy | SPARQL over the ontology |
| --- | --- | --- |
| Low question, low schema | 25.5% | 71.1% |
| High question, low schema | 37.4% | 66.9% |
| Low question, high schema | 0% | 35.7% |
| High question, high schema | 0% | 38.5% |
| **All questions** | **16.7%** | **54.2%** |

A follow-up (Allemang and Sequeda, 2024) added a **deterministic check** that tests each generated SPARQL query against the ontology's domain and range rules (for example "this property cannot have a Policy as subject") and asks the LLM to repair it, up to three times, otherwise answering "unknown". Accuracy rose to 72.55%, 8% of answers became "unknown", and the error rate fell to 19.44%.

The ontology helped twice: as **better prompt context** (business names instead of table names) and as a **validator** that turns silent wrong answers into "I don't know". Caveats the authors give: GPT-4 only, one simple prompt, small data, and they work at data.world. I found no independent replication with 2026 models.

**Text-to-Cypher risk.** Generated queries are code. CVE-2024-8309 showed prompt injection in LangChain's `GraphCypherQAChain` turning into Cypher that deleted the whole database. The fix (langchain-community 0.2.19) made `allow_dangerous_requests` a required opt-in. Controls: a read-only database role, only the needed part of the schema in the prompt (`include_types`), `validate_cypher`, logging the generated query, and an "unknown" path.

## 5. Ontology-grounded RAG vs GraphRAG

| | Microsoft GraphRAG | OG-RAG (Microsoft Research, EMNLP 2025) |
| --- | --- | --- |
| Direction | Bottom-up: discover entities, cluster communities, summarise | Top-down: the domain ontology defines what a fact is |
| Schema | Four generic entity types by default | A full domain ontology, required |
| Index | Entity graph plus community reports | A hypergraph of fact blocks mapped onto the ontology |
| Retrieval | Local (entity neighbourhood) or global (map-reduce over communities) | The smallest set of fact blocks that covers the concepts in the question |
| Best for | Sense-making over unknown corpora | Fact-precise, regulated domains (the paper tests agriculture and news) |

OG-RAG reports +55% recall of accurate facts, +40% response correctness across four LLMs and +27% on fact-based reasoning, relative to the baselines in the paper. Its stated limit: it needs an ontology, which "may not always be available or sufficiently comprehensive".

## 6. LLMs as ontology engineers

| Task | Result | Source |
| --- | --- | --- |
| Term typing (which class does this term belong to?) on WordNet | Best F1 0.9938 | LLMs4OL 2024 challenge |
| Taxonomy discovery (which class is the parent?) on Gene Ontology | Best F1 0.0164 | LLMs4OL 2024 |
| Non-taxonomic relations (anything other than "is a") on UMLS | Best F1 0.0783 | LLMs4OL 2024 |
| Ontology matching | Typical errors: missed mappings, extra mappings, and "align-up" / "align-down" (matching a parent or child instead of the equal concept) | OAEI-LLM, 2024 |

LLMs are good at labelling terms, weak at deep hierarchies and very weak at non-hierarchical relations. Methods such as CQbyCQ and Ontogenia turn competency questions into a draft OWL ontology. The practical split: **the LLM drafts classes, terms, competency questions and candidate mappings; a human accepts every change**, and never auto-merges non-hierarchical relations. Align-up errors matter for RAG: mapping to a parent concept silently widens retrieval.

## 7. The full pipeline

```mermaid
flowchart TD
    D[Documents, tickets, records] --> E[LLM extraction limited to ontology types]
    E --> G[Ground mentions to ontology IDs]
    G --> V{SHACL on asserted data}
    V -- violations --> H[Repair with only the violated shapes, or human queue]
    V -- conforms --> R[Materialise inferences offline]
    R --> KG[(Knowledge graph)]
    Q[User question] --> T[LLM writes SPARQL or Cypher with the ontology in the prompt]
    T --> C{Check query against domain and range rules}
    C -- fails 3 times --> U[Answer: unknown]
    C -- passes --> KG
    KG --> A[Grounded answer with the path as evidence]
```

LangGraph fits this well: each diamond is a conditional edge with a retry counter.

**Interview line:** "I use the ontology at every step an LLM touches the graph. Extraction is limited to the ontology's types and relations, mentions are grounded to real IDs by lookup rather than generated, SHACL gates what gets loaded, and generated SPARQL is checked against domain and range rules with an 'unknown' fallback. The data.world benchmark went from 16.7% on SQL to 54.2% over an ontology, and 72.55% with the check-and-repair loop. A schema stops type drift but not duplicate entities, so entity resolution is a separate step."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What does `strict_mode` do in LLMGraphTransformer? | Drops nodes and relations outside the allowed lists |
| Does a schema remove duplicate entities? | No. It stops type drift; duplicates need entity resolution or grounding |
| Why not ask the LLM for ontology IDs? | It invents them: 3 of 100 correct GO IDs directly vs 98 with SPIRES grounding |
| What did the data.world benchmark find? | GPT-4: 16.7% on SQL vs 54.2% on SPARQL over an ontology, 72.55% with ontology checks and repair |
| Does passing SHACL mean the graph is right? | No. Repairs passed shapes 86% of the time but recovered the true graph only about 50% |
| GraphRAG vs OG-RAG? | GraphRAG discovers structure bottom-up; OG-RAG retrieves facts organised by a given domain ontology |
| Where are LLMs weakest in building ontologies? | Deep taxonomies and non-hierarchical relations |
| What is the main text-to-Cypher security risk? | Prompt injection turning into a destructive query; use read-only roles and validation |

## Sources

- LangChain [LLMGraphTransformer reference](https://reference.langchain.com/python/langchain-neo4j/graph_transformers/llm/LLMGraphTransformer) and [GraphCypherQAChain reference](https://reference.langchain.com/python/langchain-neo4j/chains/graph_qa/cypher/GraphCypherQAChain); [Neo4j Cypher integration docs](https://docs.langchain.com/oss/python/integrations/graphs/neo4j_cypher.md).
- [LlamaIndex property graph advanced example](https://developers.llamaindex.ai/python/examples/property_graph/property_graph_advanced/); [Neo4j LLM Graph Builder](https://neo4j.com/developer/genai-ecosystem/llm-graph-builder/); [GraphRAG settings](https://www.mintlify.com/microsoft/graphrag/configuration/settings).
- Caufield et al., [SPIRES / OntoGPT](https://arxiv.org/html/2304.02711v2), Bioinformatics 2024.
- [CORE-KG](https://arxiv.org/pdf/2506.21607), 2025 (duplicate nodes 30.38% to 20.27%).
- Lin et al., [Systematic Evaluation of Knowledge Graph Repair with LLMs](https://arxiv.org/html/2507.22419v1), 2025.
- Sequeda, Allemang and Jacob, [A Benchmark to Understand the Role of Knowledge Graphs on LLM Accuracy](https://ar5iv.labs.arxiv.org/html/2311.07509), 2023; Allemang and Sequeda, [Ontologies to the Rescue](https://arxiv.org/html/2405.11706v1), 2024.
- [CVE-2024-8309 write-up](https://www.keysight.com/blogs/en/tech/nwvs/2025/08/29/cve-2024-8309), Keysight.
- Sharma, Kumar and Li, [OG-RAG](https://arxiv.org/html/2412.15235v1), [EMNLP 2025](https://aclanthology.org/2025.emnlp-main.1674/).
- [LLMs4OL 2024 overview](https://arxiv.org/html/2409.10146v1); [OAEI-LLM](https://arxiv.org/pdf/2409.14038); [Bian survey on LLM knowledge graph construction](https://arxiv.org/html/2510.20345v1).
- Added by me: the plain-Python check (run locally, 21 Dec 2026), the comparison tables and the pipeline diagram.

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
