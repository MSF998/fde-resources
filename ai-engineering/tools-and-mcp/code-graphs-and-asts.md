# Code graphs and ASTs: how a tool turns source code into a graph an agent can query

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Needed for:** [PR #60](./code-graphs-for-coding-agents.md) (code graphs for coding agents, SpannerCG), [PR #38](../evals/guardrails-for-coding-loops.md) (guardrails for coding loops: AST outlines)
**Read first:** [GraphRAG](../rag/graphrag.md), [Local embeddings for code search](../rag/local-embeddings-for-code-search.md)

*Question this note answers: what are ASTs, symbols, call graphs, SCIP indexes and graph databases, and how do they fit together so an agent can ask "who calls this" without grep?*

## 1. Parsing and the abstract syntax tree

**Parsing** turns source text into structure. A **parser** reads the characters and builds an **abstract syntax tree (AST)**: a tree where each node is a piece of the program (a function definition, a call, a name). "Abstract" means spacing, comments and brackets are dropped; only meaning is kept. **tree-sitter** (used in the code search note) is a parser library that does this for many languages and tolerates broken code.

Python ships its own parser in the `ast` module:

```python
import ast
print(ast.dump(ast.parse("tax_rate()")))
# Module(body=[Expr(value=Call(func=Name(id='tax_rate', ctx=Load())))])
```

So `tax_rate()` is a `Call` node whose `func` is a `Name`. A function is a `FunctionDef` node with a `name` and a `body`. `ast.walk(node)` visits a node and every node below it.

An **AST outline** ([PR #38](../evals/guardrails-for-coding-loops.md)) is the AST cut down to signatures: class and function names, parameters and docstrings, no bodies. It lets an agent see a file's shape in a fraction of the tokens.

## 2. Symbols, definitions and references

- A **symbol** is anything with a name you can point to: a function, class, method, variable or module.
- A **definition** is where the symbol is created (`def price(...)`).
- A **reference** is any place that uses it (`price(i)`).
- **Go to definition** and **find references** in an editor are just lookups between these two.

A parser alone cannot always resolve references. If two modules both define `price`, knowing which one `price(i)` means needs imports, types and scopes: the work a **compiler** or **type checker** does. That is the gap SCIP fills (section 4).

## 3. Call graphs and code graphs

A **call graph** has one node per function and an edge A -> B when A calls B. A **code graph** is broader: nodes for files, classes, functions and tests, and edges such as `CONTAINS`, `CALLS`, `IMPORTS`, `TESTS`, even across repositories. It is the same idea as GraphRAG's knowledge graph, but the entities come from the parser, not from an LLM, so they are exact.

Two questions a code graph answers in one query:
- **Callers:** who calls `tax_rate`? Follow `CALLS` edges backwards.
- **Blast radius (impact):** what may break if I change it? Follow callers several hops up, then the tests attached to them.

## 4. Code indexes: LSIF and SCIP

An **index** is a precomputed file of every definition and reference in a codebase, so tools need not re-analyse the code each time.

| Format | From | Shape |
| --- | --- | --- |
| LSIF (Language Server Index Format) | Microsoft, 2019 | A graph of vertices and edges with numeric IDs, in JSON lines |
| SCIP (SCIP Code Intelligence Protocol) | Sourcegraph, 2022 | A Protobuf file: per document, a list of **occurrences** (a range in the file, a symbol, and a role such as definition or reference) |

SCIP uses readable string IDs for symbols, roughly `package version path/to/module/price().` (simplified), instead of opaque numbers. Sourcegraph reports SCIP indexes about 4x smaller than LSIF after compression. Indexers such as `scip-python` and `scip-typescript` run the language's own type analysis, which is why [PR #60](./code-graphs-for-coding-agents.md) calls these references "compiler-verified".

## 5. Graph databases

A **graph database** stores nodes and edges directly and is fast at following edges many hops deep, which is slow with SQL joins. Most use the **property graph** model: nodes and edges carry a **label** (`Function`, `CALLS`) and **properties** (`name`, `file`, `line`). Queries describe a path pattern in ASCII-art style. Neo4j uses **Cypher**; **GQL** is the ISO standard (2024) built from the same ideas.

**Spanner Graph** is Google Cloud's version: you declare a property graph over ordinary Spanner tables and query it with GQL. A Spanner documentation example finds accounts one to three transfers away:

```
GRAPH FinGraph
MATCH (src:Account {id: 7})-[e:Transfers]->{1, 3}(dst:Account)
RETURN src.id, dst.id;
```

## Worked example

Three functions in `billing.py`: `total` calls `price` and `sum`; `price` calls `round` and `tax_rate`; `tax_rate` calls nothing. A dozen lines of `ast` (walk each `FunctionDef`, collect every `Call` whose `func` is a `Name`) print exactly that: `{'total': ['price', 'sum'], 'price': ['round', 'tax_rate'], 'tax_rate': []}`. Load those edges into a graph and add `test_total TESTS total`. The agent asks "what breaks if I change `tax_rate`?" (GQL-style query, illustrative schema):

```
MATCH (f:Function)-[:CALLS]->{1,3}(t:Function {name: 'tax_rate'})
OPTIONAL MATCH (test:Test)-[:TESTS]->(f)
RETURN f.name, test.name
```

Answer: `price`, `total`, and `test_total`. That is three short rows, against grep for "tax_rate" plus reading `billing.py` and every test file, all of which would stay in context for later turns. Simplification: this walk only sees direct calls by name. It skips `obj.price()`, cannot follow `p = price; p()`, and cannot tell which module's `price` an import refers to; SCIP's type-aware references fix that.

**Interview line:** "Instead of letting the agent grep, I index the code once: parse to an AST, resolve symbols with a SCIP indexer, and load definitions and calls into a graph. Then 'who calls this' and 'what tests cover the blast radius' are single queries that return a few rows, not whole files."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is an AST? | A tree of a program's meaning (definitions, calls, names) built by a parser |
| Definition vs reference? | Where a symbol is created vs every place it is used |
| Why is a parser not enough? | It cannot always tell which `price` a call means; that needs type and import analysis |
| What does SCIP store? | Per file, occurrences of symbols with ranges and roles (definition, reference) |
| Why a graph database? | Multi-hop questions like blast radius are one path query, not many joins |
| What is GQL? | The ISO graph query language; Spanner Graph uses it, Neo4j's Cypher is its close relative |

## Sources

- [ast: Abstract Syntax Trees](https://docs.python.org/3/library/ast.html), Python documentation
- [SCIP: a better code indexing format than LSIF](https://sourcegraph.com/blog/announcing-scip), Olafur Pall Geirsson, Sourcegraph (2022)
- [Spanner Graph overview](https://docs.cloud.google.com/spanner/docs/graph/overview), Google Cloud documentation
- [Spanner Graph queries overview](https://docs.cloud.google.com/spanner/docs/graph/queries-overview), Google Cloud documentation

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
