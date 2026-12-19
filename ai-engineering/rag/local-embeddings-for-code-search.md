# Local embeddings for code search: a small model, the right prefix and no tests

**Source:** [A 308M local model kept pace with 8B cloud embeddings on code search](https://blog.withadi.dev/local-embeddings-code-search/), ADI blog (no individual author named), 16 December 2026. Found via The Daily Diff (tdd.cat), 2026-12-16.

**Read first:** [Retrieval: what differs between embedding models](./retrieval.md#what-differs-between-embedding-models), [Chunking and ingestion: source code](./chunking-and-ingestion.md#36-source-code), [Retrieval: the experiment grid](./retrieval.md#5-tuning-it-the-experiment-grid)

The ADI team benchmarked 17 embedding configurations for semantic code search in their indexer, expecting a large paid cloud model to win and hybrid search to help. Neither held. A free local model, `embeddinggemma` (308M parameters, 768 dimensions), ranked second on all three benchmarks, statistically tied with an 8B model and a paid code model, at about a fifth of the latency. Three cheap pipeline choices mattered as much as the model: the model's official **task prefix**, **excluding tests** from the index, and **not** adding naive hybrid search.

## 1. The setup

| Part | What they used |
| --- | --- |
| Internal corpus | Their own repo: 141 files parsed by tree-sitter into 4,011 symbols (2,634 Rust, 1,377 TypeScript), zero parse errors |
| Internal queries | 40 hand-written queries, 8 each in five categories: conceptual, mechanism, natural language, TypeScript, error and edge cases |
| Public benchmarks | CoSQA: 500 web-search queries over 20,604 Python functions. AdvTest: 500 queries over 5,000 Python functions with names anonymized |
| Metric | MRR@10 (how high the right symbol ranks), plus Hit@1 and Hit@10 |
| Hardware | An Apple Silicon MacBook Pro, local models through Ollama and Candle, cloud models over HTTPS |

**One symbol is one document**, not a sliding-window chunk. Each is embedded as a single string:

```
{kind} {name} | {signature} | {doc_comment} | {body[:1200B]} | {declaration}
```

This is the "keep each unit whole" rule from [chunking for source code](./chunking-and-ingestion.md#36-source-code), with the body cut at 1,200 bytes.

**Sample size caveat:** with 40 queries the 95% bootstrap interval on MRR@10 is about plus or minus 0.1, so smaller differences on the internal repo are not reliable.

## 2. Results on their own repo

| Configuration | MRR@10 | Notes |
| --- | --- | --- |
| `codestral-embed-2505` (paid, 1536d) | 0.849 | Hit@1 77.5%, 525 ms p50 |
| `embeddinggemma` with code prefix (local, 768d) | 0.804 | Hit@1 67.5%, Hit@10 100%, 105 ms p50 |
| `qwen3-embedding-8b` (4096d) | 0.779 | 785 ms p50, 5.6 s p95 |
| `text-embedding-3-large` (3072d) | 0.612 | |
| `gemini-embedding-001` | 0.587 | Run without a task type |
| `jina-v2-base-code` (previous default) | 0.496 | |
| `voyage-code-4` | 0.496 | Run without a task type |
| SQLite FTS5, `OR` tokens | 0.318 | 1 ms |
| SQLite FTS5, strict `MATCH` | 0.000 | Natural-language queries never match exactly |

Query by query, `embeddinggemma` and Qwen3-8B each won 6 and tied 28 of 40. Against Codestral, `embeddinggemma` won 5 and lost 8. It is about 5x faster than Codestral and 7.5x faster than Qwen3-8B per query, with vectors 2x to 5.3x smaller. It beat `text-embedding-3-large` by 0.19 MRR@10.

Only `embeddinggemma` with its prefix and Codestral stayed above 0.70 in every query category. Others had a weak spot: `jina-v2-base-code` fell to 0.223 on natural-language queries.

## 3. Check on public benchmarks before you trust your own repo

| Benchmark | `embeddinggemma` | Leader |
| --- | --- | --- |
| AdvTest | 0.877 MRR@10, 83.4% Hit@1 | Codestral 0.900 |
| CoSQA | 0.320 MRR@10, 74.2% Hit@10 | Qwen3-8B 0.351 (Codestral fell to 7th, 0.247) |

`embeddinggemma` had the best average rank across the three benchmarks (2.0). The cautionary case is `nomic-embed-text`: 5th on the internal repo at 23 ms, but 13th of 14 on CoSQA and 11th on AdvTest. **The best model on your own repo is not automatically a safe default.**

A data quirk: CoSQA's 20,604 rows hold only 6,267 unique snippets, and 426 of 500 test queries have exact duplicates with identical scores, so strict tie-breaking pushes the labelled answer down. It affects every model equally.

## 4. Three pipeline choices

### 4.1 Use the model's task prefix

Same weights, with the official document and query prefixes:

| Model | Raw | Prefixed |
| --- | --- | --- |
| `nomic-embed-text` | 0.501 | 0.697 |
| `qwen3-embedding:0.6b` | 0.576 | 0.707 |
| `embeddinggemma` | 0.682 | 0.804 |

For `embeddinggemma` the prefixes are `title: none | text: ` for documents and `task: code retrieval | query: ` for queries. On the public benchmarks the gain was smaller (from -0.01 to +0.05). The authors still recommend prefixes: no runtime cost and about 10 lines of code.

### 4.2 Exclude tests

870 of 4,011 symbols (21.7%) were tests. Removing them improved all 8 models tested, by 0.015 to 0.156 MRR@10. `embeddinggemma` went from 0.804 to 0.851 with 100% Hit@5. Example: for "smoke test an embedding provider", tests outranked the real code because the query contained the word "test".

### 4.3 Do not add naive hybrid search

Reciprocal rank fusion (k = 60) with an FTS index over names, descriptions and doc comments (not bodies) **lowered** MRR@10 for all 8 models. At a lexical weight of 0.2, seven lost 0.12 to 0.19 (`embeddinggemma` 0.851 to 0.696). At 0.5 they lost 0.20 to 0.27. Only `voyage-code-4` stayed about flat. The authors expect hybrid to help only for exact identifier lookups or with a full-body BM25 index, which they did not test. This is a useful counterweight to [hybrid as a default](./retrieval.md#3-choosing-a-method-the-retrieval-ladder): measure it.

## 5. Limitations

- 40 internal queries: differences under about 0.1 are noise. Public benchmark gaps of 0.01 to 0.02 are ties.
- Voyage and Gemini ran without task types, so their scores are lower bounds.
- Latency is one laptop on one network.
- The internal repo is Rust and TypeScript, the public benchmarks are Python.

**What shipped:** prefix support in their embedding backend, test exclusion on by default, and batched Ollama embedding requests for about 5 to 10x faster indexing.

## What this means for an FDE

1. **Try a small local model before a paid API.** For code or document search on a client laptop or inside a private network, a 308M model may match cloud quality, cut latency and keep code off third-party servers.
2. **Always use the model card's prefixes.** It is the cheapest gain in the whole note, up to 0.2 MRR@10 here.
3. **Decide what not to index.** Tests, generated files and vendored code compete with the real answer. Exclude by default and let users opt in.
4. **Index by symbol with tree-sitter,** with signature and doc comment in the embedded string.
5. **Evaluate hybrid, do not assume it.** If the lexical index does not cover the same text, fusion can hurt.
6. **Validate on a public benchmark as well as the client's repo,** so the default does not overfit one codebase, and report confidence intervals with small query sets.

**Interview line:** "On code search, a 308M local embedding model with its task prefix tied 8B and paid models at a fifth of the latency. The bigger wins were pipeline choices: prefixes, excluding tests and testing rather than assuming hybrid search."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Which model did they choose? | `embeddinggemma` (308M, 768d): 2nd on all three benchmarks, about 105 ms per query locally |
| How much did task prefixes help? | +0.12 to +0.20 MRR@10 on their repo, -0.01 to +0.05 on public benchmarks |
| Why exclude tests? | They are 21.7% of symbols and outrank the real code, especially when the query says "test" |
| Did hybrid RRF help? | No. It lowered MRR@10 for all 8 models, because the FTS index did not cover function bodies |
| What went wrong with `nomic-embed-text`? | Strong on their repo, near the bottom on public benchmarks: it did not generalize |
| How reliable are the internal numbers? | 40 queries give about plus or minus 0.1 on MRR@10 |

## Sources and changes

- **From the article:** everything above unless marked.
- **Added by me:** the table layouts, the links to existing notes, the remark that hybrid results are a counterweight to the retrieval ladder note, and the "What this means for an FDE" section. The article ends with commands to reproduce its experiments from the authors' repo. They were not run and are not copied here.

---

[RAG](./README.md) · [Home](../../README.md)
