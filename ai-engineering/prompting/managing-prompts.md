# Managing prompts: Jinja templates, versioning and documents

**Source:** FDE course, technical session 02

**You are here:** stage 4 of 5 in the [prompting flow](./README.md#the-flow). Before this: [part 2, make it reliable](./applied-ai-01-prompting-llms-reliably.md#part-2-make-it-reliable-stage-3). Next: [part 3, prove it and ship it](./applied-ai-01-prompting-llms-reliably.md#part-3-prove-it-and-ship-it-stage-5).

**Read first:** [writing prompts](./writing-prompts.md). See the [learning path](../learning-tree.md#the-learning-path).

How to keep prompts out of your code, version them, and feed retrieved documents into them. For how to write the prompt itself, see [writing prompts](./writing-prompts.md).

## Why this note exists

Once a prompt works, it has to live in a real system. Three problems appear:

| Problem | What goes wrong | Fix | Section |
| --- | --- | --- | --- |
| Prompts buried in code | A wording tweak needs a code change, and prompts are hard to reuse | Keep them in template files (Jinja) | [1](#1-jinja2-for-prompt-templating) |
| No history | You cannot tell which prompt version produced a bad answer, or roll back | Version them and log the version on every call | [2](#2-prompt-versioning-strategies) |
| Retrieved documents | The prompt needs the right chunks, in a clean format with citations | Pass structured docs and render them in the template | [3](#3-working-with-docs-in-rag-prompts) and [4](#4-docs-are-structured-data-not-files) |

```mermaid
flowchart LR
    F[Template files] --> V[Versioned and logged]
    D[Retrieved docs as structured data] --> R[Render in the template]
    F --> R
    R --> P[Final prompt to the model]
    V --> P
```

## 1. Jinja2 for Prompt Templating

**Why:** Separates prompt logic (conditionals, loops, includes) from Python code. Great for RAG/agent prompts with variable context, few-shot examples, etc.

### Basic Template

```python
from jinja2 import Template

tpl = Template("""
You are {{ role }}.

Context:
{% for doc in docs %}
- {{ doc }}
{% endfor %}

{% if strict %}
Answer ONLY from context above.
{% endif %}

Question: {{ question }}
""")

prompt = tpl.render(
    role="a fiqh assistant",
    docs=["Hadith 1...", "Hadith 2..."],
    strict=True,
    question="What breaks wudu?"
)
```

### File-Based Templates (recommended)

```
prompts/
  system/
    v1_rag_qa.j2
    v2_rag_qa.j2
  agent/
    v1_tool_call.j2
```

```python
from jinja2 import Environment, FileSystemLoader

env = Environment(loader=FileSystemLoader("prompts/"))
tpl = env.get_template("system/v2_rag_qa.j2")
prompt = tpl.render(question=q, docs=docs)
```

### Reusable Blocks (inheritance)

```jinja
{# base.j2 #}
{% block persona %}You are a helpful assistant.{% endblock %}
{% block rules %}{% endblock %}
```

```jinja
{# v2_rag_qa.j2 #}
{% extends "base.j2" %}
{% block persona %}You are a precise RAG QA agent.{% endblock %}
{% block rules %}
- Cite sources
- Say "I don't know" if unsure
{% endblock %}
```

### Macros (few-shot examples)

```jinja
{% macro example(q, a) %}
Q: {{ q }}
A: {{ a }}
{% endmacro %}

{{ example("What is zakat?", "A mandatory charity...") }}
{{ example("What is nisab?", "The minimum threshold...") }}
```

---

## 2. Prompt Versioning Strategies

Four options, from simplest to most production-ready. They stack, so you can start with files and move up.

| Option | How | Good for | Limit |
| --- | --- | --- | --- |
| A. File naming | `v1_extract.j2`, `v2_extract.j2`, tracked in git | A first project, small teams | No metadata. Rollback means a code change |
| B. Metadata header | Version, author, changelog and tested model inside the template | Logging and observability | You parse the header yourself |
| C. Registry | A YAML registry maps a name and version to a file, and the code logs a version and a hash | Production | More code to maintain |
| D. Database | Templates in Postgres or SQLite with an active flag | Rollback without redeploying | You now run a database for prompts |

**How to choose (my summary):** start with A. Add B when you want to log versions. Move to C once several prompts and several people need control. Choose D only if you must change prompts without a deploy.

### A. File naming (simplest)

`v1_extract.j2`, `v2_extract.j2` → track in git, diff via git log.

### B. Metadata header in template

```jinja
{#
version: 2.3.0
author: msf
changelog: added citation requirement
model_tested: gemini-3.5-flash-lite
#}
You are...
```

Parse it out at load time for logging/observability (pairs well with LangSmith).

### C. Registry pattern (production-grade)

```python
import yaml, hashlib

class PromptRegistry:
    def __init__(self, path="prompts/registry.yaml"):
        self.registry = yaml.safe_load(open(path))

    def get(self, name, version="latest"):
        entry = self.registry[name][version]
        tpl = env.get_template(entry["file"])
        return tpl, entry["version"]

    def render(self, name, version="latest", **kwargs):
        tpl, v = self.get(name, version)
        rendered = tpl.render(**kwargs)
        hash_ = hashlib.md5(rendered.encode()).hexdigest()[:8]
        return rendered, {"prompt_version": v, "hash": hash_}
```

```yaml
# registry.yaml
rag_qa:
  latest: { file: "system/v2_rag_qa.j2", version: "2.3.0" }
  v1: { file: "system/v1_rag_qa.j2", version: "1.0.0" }
```

Log `prompt_version` + `hash` alongside every LLM call → correlate prompt version with output quality in LangSmith.

### D. DB-backed versioning

Store templates in Postgres/SQLite with `(name, version, content, created_at, is_active)` — enables rollback without redeploying code.

### Best Practices

- Never hardcode prompts inline in agent code — always load from `.j2` files.
- Use semantic versioning (major = behavior change, minor = wording tweak).
- Log `{template_name, version, hash, rendered_vars}` on every call for reproducibility.
- Keep one template per responsibility (system prompt, tool-call prompt, summarization prompt).

---

## 3. Working with `docs` in RAG Prompts

### Structured objects, not raw strings

```python
docs = [
    {"id": "hadith_142", "source": "Sahih Bukhari", "text": "...", "score": 0.91},
    {"id": "fiqh_009", "source": "Al-Muwatta", "text": "...", "score": 0.87},
]
```

Lets the template control formatting, citation, and filtering.

### Render with metadata (citations / grounding)

```jinja
Context:
{% for doc in docs %}
[{{ loop.index }}] Source: {{ doc.source }} (id: {{ doc.id }})
{{ doc.text }}
{% endfor %}

Cite sources using [number] when you use them.
```

Built-in loop helpers: `loop.index`, `loop.first`, `loop.last`.

### Filter/sort inside the template

```jinja
{% for doc in docs | sort(attribute='score', reverse=True) if doc.score > 0.75 %}
[{{ loop.index }}] {{ doc.text }}
{% endfor %}
```

Useful for CRAG (Corrective RAG) filtering without touching Python code.

### Truncate long docs (token budget control)

```jinja
{% for doc in docs %}
{{ doc.text[:500] }}{% if doc.text|length > 500 %}...{% endif %}
{% endfor %}
```

Better to truncate in Python first — Jinja only does character slicing, not token counting.

### Group by a metadata field (example: madhhab)

The example below comes from the student's own project, an Islamic jurisprudence assistant. The pattern works for any field: group retrieved documents by country, product, author or version.

```jinja
{% for madhhab, group in docs | groupby('madhhab') %}
### {{ madhhab }} view:
{% for doc in group %}
- {{ doc.text }}
{% endfor %}
{% endfor %}
```

`groupby` separates Hanafi/Shafi'i/etc. opinions cleanly in the prompt structure.

### Empty-context handling

```jinja
{% if docs %}
Context:
{% for doc in docs %}{{ doc.text }}{% endfor %}
{% else %}
No relevant context found. Say you don't have enough information.
{% endif %}
```

Prevents hallucination when retrieval returns nothing (Self-RAG style guardrail).

**Key filters:** `sort`, `groupby`, `selectattr`, `rejectattr`, `unique`, `truncate`, `join`.

---

## 4. `docs` Are Structured Data, Not Files

Jinja never touches raw `.pdf`/`.docx` files — it only renders plain dicts/lists/strings that Python hands it.

### The pipeline

```
PDF/DOCX file
    → parsed & chunked (LangChain loaders, PyPDF, etc.)
    → embedded → stored in vector DB
    → retrieved at query time as text chunks + metadata
    → THAT is what "docs" means in the Jinja template
```

A "doc" by the time it reaches Jinja:

```python
{
    "id": "hadith_142",
    "source": "Sahih Bukhari",   # which file it came from
    "text": "...",                 # the extracted chunk of text
    "score": 0.91,                  # similarity score
    "madhhab": "Hanafi"
}
```

### File handling happens before Jinja

```python
from langchain_community.document_loaders import PyPDFLoader

loader = PyPDFLoader("fiqh_book.pdf")
pages = loader.load()   # returns LangChain Document objects

# Each Document has:
# page.page_content  -> the text
# page.metadata       -> {"source": "fiqh_book.pdf", "page": 12}
```

Mapping LangChain `Document` objects into plain dicts for the template:

```python
docs = [
    {"text": d.page_content, "source": d.metadata["source"], "score": s}
    for d, s in retrieved_results
]
```

**Flow summary:** file → text extraction → chunking → vector search → plain dict/list → Jinja template (pure string rendering, no file I/O).

## Where next

- **Test and ship prompt changes:** [part 3 of the cohort note](./applied-ai-01-prompting-llms-reliably.md#part-3-prove-it-and-ship-it-stage-5), with [evals](../evals/evals.md).
- **What goes in the context, and how much:** [prompt rendering and the token budget](../rag/retrieval-at-scale.md#5-build-the-prompt).

**Interview line:** "I keep prompts in versioned template files, never inline in code. I log the template name, version and hash on every call, so I can tie a bad output to the prompt that produced it, and I pass retrieved documents as structured data so the template controls citations, filtering and the empty-context case."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Why keep prompts in template files instead of code? | A wording change should not need a code change. Files are reusable, diffable and versioned |
| How do you version prompts? | Start with file names in git. Add a metadata header, then a registry that logs name, version and hash. Use a database for rollback without a deploy |
| What do you log on every call? | Template name, version, hash and the variables, so you can reproduce the call |
| Why pass docs as structured objects? | The template can sort, filter, cite and group them. A raw string cannot |
| Does Jinja read PDFs? | No. Files are parsed and chunked first. Jinja only renders plain text and dicts |
| What if retrieval returns nothing? | Render an empty-context branch that says there is not enough information, so the model does not make something up |

## Notes

- Renamed from `jinja-prompting.md`. Content is unchanged.
- **Restructured** into the prompting flow (stage 4 of 5). The code and the four numbered sections are unchanged. I added the opening "why" table and diagram, the versioning chooser table, the madhhab example's framing, the "where next" pointers, the interview line and the Q&A.
- Further reading: [Jinja2 prompting guide](https://medium.com/@alecgg27895/jinja2-prompting-a-guide-on-using-jinja2-templates-for-prompt-management-in-genai-applications-e36e5c1243cf) (moved here from the old notes page).

---

[Prompting](./README.md) · [Home](../../README.md)
