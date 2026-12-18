# RAG and agent evals

**Source:** FDE course, "Evals for enterprise RAG" session (two recordings, including the fuller Sept 22 one, which is filed under a wrong name about knowledge graphs), Rutvik Acharya's Sept 4 advanced RAG evals demo, plus the build-day notes on tool judges

**Read first:** [Evals](./evals.md), for the RAG half, [RAG](../rag/) (retrieval at least), for the agent half, [Agents](../agents/). See the [learning path](../learning-tree.md#the-learning-path).

How to score a RAG system and an agent. The concepts of rubrics, judges and regression are in [Evals](./evals.md). Running these in LangSmith is in [Evals in LangSmith](./langsmith-evals.md).

## RAG: retrieval and generation separately

Evaluate retrieval and generation **separately**, so you know which half is failing.

| Part | What to measure | Example failure |
| --- | --- | --- |
| Retrieval | Hit rate (recall at k), MRR, context relevance | The right page never reaches the model |
| Generation | Faithfulness (every claim supported by the retrieved text), answer relevance | The model adds a fact that is in no source |

If retrieval is bad, fix chunking, embeddings or search. If retrieval is good and the answer is still wrong, fix the prompt or the model. See the [RAG notes](../rag/).


**Three questions at every failure** (Rutvik, Sept 4): is the final answer relevant and correct for the query? Are the retrieved documents relevant to the query? Did the LLM stay grounded in the documents it was given? Newer models fail the third less than older ones, but check it. Each stage can be broken independently (query rewriting, retrieval, re-ranking, generation), so put an evaluator on each.

**Run it as a grid, not one query.** A single query tells you little. His demo ran 100 queries across 15 retrieval combinations (grep, lexical, semantic, each with or without cross-encoder, and their mixes) and scored each with hit at 1, hit at 10, MRR, F1, faithfulness and hallucination. Findings: semantic-only was poor, lexical-only was nearly as good as the best stack, and lexical plus semantic or plus a cross-encoder gave a small gain at several seconds more latency. The decision is a trade between accuracy, latency and cost, so you can only make it with the grid in front of you. See the experiment steps in [retrieval](../rag/retrieval.md#5-tuning-it-the-experiment-grid). Hit at 1 needs a golden answer for each query, which is why the golden set comes first.

**Judge the judge.** The LLM scorer (he built his own, inspired by RAGAS metrics, instead of installing the library) needs calibrating against the golden set, and shares the biases of the model it grades. Traditional token metrics are in [Evals](./evals.md#evaluation-basics).

## The four RAGAS metrics: what each one compares

From the "Evals for enterprise RAG" session. Each metric is an LLM judge (answer relevancy also uses an embedding model) that compares **two or three things**. Knowing which inputs a metric needs tells you what your dataset must contain.

| Metric | Needs | Compares | Low score means |
| --- | --- | --- | --- |
| Context recall | Question, expected answer, retrieved chunks | Expected answer against the chunks: is everything needed present? | The right chunk was not retrieved |
| Context precision | Question, expected answer, retrieved chunks in rank order | Are the useful chunks ranked near the top? | Irrelevant chunks sit above relevant ones |
| Faithfulness | Retrieved chunks, generated answer | Is each claim in the answer supported by the chunks? | The model added something not in the context (hallucination) |
| Answer relevancy | Question, generated answer (plus embeddings) | Does the answer address the question? | The answer is off-topic or evasive |

Context recall and precision judge **retrieval** and need the expected answer. Faithfulness and answer relevancy judge **generation** and do not. An "expected chunk IDs" field would be needed for some other metrics, but none of these four use it.

**Predicting the damage.** The instructor corrupted one input at a time and asked the class which metric would fall:

| What was changed | Metrics that fall |
| --- | --- |
| Answer replaced by "insufficient evidence", chunks replaced by an unrelated loan document | Context recall, context precision, answer relevancy and faithfulness all fall |
| Irrelevant chunk placed above the real chunks | Context precision falls (recall does not, because the right chunks are still there) |
| Real chunks kept, answer replaced by an unrelated one | Answer relevancy and faithfulness fall |

Hallucination rate is roughly 1 minus faithfulness. Treat it as an approximation: it is only as good as the judge's claim extraction.

## Diagnosing a RAG system: trace back from the answer

From the Sept 22 session. The point of evals is **not** to tell you which technique to use (pre-filter, re-rank, hierarchical chunking). It is to tell you **which stage is failing**, so you change one thing there. Start simple, like taking paracetamol on day one, measure, and only then diagnose, like a doctor ordering tests.

**The pipeline you are tracing back through:** document, parse, chunk, index, retrieve, generate, answer.

```mermaid
flowchart TD
    A{"Is the answer correct?"} --> B{"Did the model get enough evidence?"}
    B -->|no| C{"Did retrieval find the right chunks?"}
    C -->|no| D{"Did chunking keep related text together?"}
    D -->|no| E{"Did parsing keep the document structure?"}
    E --> F["Fix parsing, change one thing, re-run"]
    D --> G["Fix chunking"]
    C --> H["Fix filters, query, search or re-ranking"]
    B -->|yes| I["Fix the prompt or model: faithfulness, relevancy"]
```

Ask the questions **in this order, from the end backwards**, even when the answer looks right. Ask what facts the question needs (for "can I use this policy for a pre-existing condition?": the cover rule, the waiting period, the approval process) and whether all of them reached the model.

**The Salesforce case study** (as told in the session; I could not verify the numbers):

| Stage | What happened |
| --- | --- |
| Proof of concept | Built on a handful of tidy documents the business handed over. Accuracy 90 percent |
| Production | Edge cases appeared. Accuracy fell to about 46 percent |
| Sampling | They sampled documents from the full corpus, studied their structure and rebuilt. Accuracy rose to about 64 percent |
| What was failing | Multi-page tables separated from their headers, garbled financial and insurance figures, procedures separated from their warnings and diagrams, and documentation retrieved for the wrong product. In their words the information was "damaged" before the model saw it, often before retrieval began |
| Root cause | **Parsing**, found by walking back with the questions above |

The fix was **table-aware parsing** (version B). The test was fair: the question set, embedding model, index, top-k and retrieval were **all unchanged**, and only the parser changed. That is how you know the parser was the cause.

**How to run that comparison.** Keep the experiment label in the metadata of every evaluation record, for example `parser_version: basic_pdf` and `parser_version: table_aware`. A tracing tool (LangSmith) then charts the two versions side by side. This is why the notes keep saying metadata matters, even for monitoring.

**The loop for chunking and parsing on a big corpus.** You cannot read a hundred thousand documents. Draw a sample (say 100 to 500), build your parsing and chunking from what you see, run the whole pipeline, and score it. If parsing or chunking is the culprit, draw a **new sample**, update the strategy, and repeat for a limited number of rounds. The sample must include the awkward documents, which is exactly what the Salesforce proof of concept missed.

### Reading the four RAGAS scores as a trace

Work from the answer back:

| Symptom | Metric that shows it | Where to look next |
| --- | --- | --- |
| Answer ignores or contradicts the evidence | Faithfulness low | Check the evidence given to the model |
| The right clause was never retrieved (the refund condition is missing) | Context recall low | Retrieval, then chunking, then parsing |
| The right clause is retrieved, but at position 8 | Context precision low | Re-ranking and filters |
| The answer invents a claim | Faithfulness low | Prompt and model |
| The answer talks about insurance in general and avoids the question | Answer (response) relevancy low | Prompt, query handling |

If faithfulness is low, check recall and precision. If they are low too, go back to the chunks and then the parsing. The RAGAS library now calls answer relevancy **response relevancy**, so you will see both names.

### The blind spot: correct, relevant, complete-looking, but missing something

A table's header row was dropped by the parser. The model still gave a sensible answer ("a full refund within 30 days") but left out the 250 rupee deduction. Context recall is still perfect (the content was there), faithfulness is fine, and the answer is relevant. **The four RAGAS metrics do not prove that parsing preserved a table's structure.** The only trace is a small drop in answer relevancy while everything else stays healthy. When you see that pattern, suspect parsing first.

The answer is a **custom metric** aimed at the suspected cause. For this case:

`header-preserving rows = rows that carry the header meaning / total extracted rows`

1. Compute it over a large sample of documents (the instructor said about 500), not one. It dips on the documents where tables break.
2. Build two versions (as it is, and with better parsing) and run both on several samples (say 50 documents each).
3. **Plot your base metric against the custom metric** (answer relevancy against the header-preserving score). If better parsing raises both, the metric is worth keeping. If it moves nothing, drop it: do not keep a metric that changes no decision.

**Strategy in one line:** start with RAGAS, find the failing stage, add a custom metric for the suspected cause, test two versions on samples, repeat.

## A golden dataset for RAG

**What it is.** A fixed list of questions, each with the answer you expect. You keep it, re-run it after every change, and watch the four RAGAS scores move. It is the "test set" for a RAG system.

**One row looks like this** (the question is from the session's fictional lender, BrightBridge. The expected answer and IDs are illustrative):

| Field | Example | Who uses it |
| --- | --- | --- |
| ID | `q-017` | You, to track the row |
| Question | "Why does BrightBridge ask for bank statements?" | Sent to the pipeline |
| Expected (reference) answer | "To verify income and spending so it can judge repayment ability." | **Only the evaluators.** The pipeline never sees it, otherwise it could just copy it |
| Source document (optional) | `faqs.txt` | Tracing where the answer should come from |
| Tags (optional) | product, region, category | Slicing results later ("recall is low for home loans") |
| Expected chunk IDs (optional) | `faq-12` | Other metrics. None of the four RAGAS metrics use it |
| Version (optional) | dataset v2 | Audit |

The minimum is **ID, question, expected answer**. Keep it as a CSV, and load it with pandas (`to_dict`) into a list of rows.

**What happens to each row**

```mermaid
flowchart LR
    R["Row: question and expected answer"] --> P[RAG pipeline]
    P --> O["Output: generated answer, retrieved chunks, chunk IDs"]
    R --> S[Scoring function]
    O --> S
    S --> M["Four scores: context recall, context precision, faithfulness, answer relevancy"]
```

1. Send only the **question** to the pipeline.
2. Collect its **output**. The minimum is three things: the generated answer, the retrieved chunks, and their document IDs. You cannot score without the chunks, so return them from the pipeline, not just the answer.
3. Give the scoring function the question, the expected answer and that output. It returns the four scores.
4. Repeat for every row, then look at the scores per question. A low context recall on one question (say, a cash-crunch question) means: open that question's retrieved chunks and see what was missing. Do not rework the whole pipeline.

To run the four metrics over a golden dataset with LangSmith, see [Running RAG evals with aevaluate](./langsmith-evals.md#running-rag-evals-with-aevaluate).

**Build the pipeline for portability.** The instructor wrote a custom retrieve, re-rank and generate pipeline, with `@traceable` on each step, instead of a LangChain chain. The same code and the same evaluators then move to the OpenAI Agents SDK, Google ADK or Langfuse. Give each step a name and a run type (retriever, LLM).

## A plain-dictionary RAGAS pipeline (offline)

From the Sept 22 notebook, built on the BrightBridge documents already in Pinecone.

1. **Retrieve** the top 10 chunks with a pre-filter (region, policy type, publication state), so metadata is already used.
2. **Re-rank** with a BGE cross-encoder.
3. **Generate** a grounded answer.
4. **Return one plain dictionary**: the question, generated answer, retrieved contexts, their document IDs, and any experiment labels (version A or B, parser version). He was firm: **do not pass LangChain or LlamaIndex output objects around.** Use ordinary dictionaries so your evaluation code does not depend on a framework.
5. **Score** with RAGAS: it needs an async OpenAI client, an LLM factory for the judge (the demo used a small GPT model) and an embeddings factory. Context recall, context precision and faithfulness use the judge LLM. Answer relevancy uses the judge **and** embeddings. Each metric has an async `ascore` call that takes the question, the contexts and the answer (and the reference where needed), so run them concurrently, because each is an LLM call.

**Test the metrics themselves with known cases.** The instructor wrote five golden cases by hand and **deliberately supplied wrong answers and wrong contexts**, because real LLM answers on a small corpus are mostly correct and show no failure. The scores then moved as predicted (for example answer relevancy dropped for an off-topic answer, and context precision dropped when irrelevant chunks ranked high). This is a cheap sanity check that your evaluator can actually detect each failure before you trust it on real runs.

Practical notes: RAGAS was breaking between versions (the demo pinned RAGAS 0.4.x and an older `langchain-community`), so pin versions. The reference answer is used only by the evaluator, never by the RAG pipeline. The same scores go to LangSmith in the next session. See [Evals in LangSmith](./langsmith-evals.md).

## Agents: evaluate the path as well as the answer

| What | Check |
| --- | --- |
| Task success | Did it reach the goal |
| Tool choice and order | Right tools, in the required order (see [where to run evals](./evals.md#where-to-run-evals)) |
| Arguments | Were the tool inputs correct |
| Efficiency | Number of steps, tokens, cost, time |
| Safety | Did it stay inside its limits |

Agent traces from [observability](../observability/) are the raw material for these evals.

## Online evaluation for RAG: passive and inline

In production there is **no expected answer**, so only the metrics that do not need one apply (faithfulness, answer relevancy, and custom checks on the retrieved chunks).

| Type | When it runs | Cost to the user | Use for |
| --- | --- | --- | --- |
| **Passive** | After the chain finishes. A function scores the question, answer and context, then writes the scores onto the same trace, using the trace's run ID | None. The user does not wait | Normal pipelines. The instructor's default recommendation |
| **Inline** | During the run, before the next step. The score decides whether to continue, retry, reroute or abstain | Adds latency, because the user waits | Agentic RAG, where a low chunk-relevance score sends the agent back to retrieve again, and slow tasks where waiting is acceptable |

**Latency, asked in the session.** Inline scoring does add latency. If scoring must not slow the answer, run it as a background task or stream it in parallel. Background tasks are fine at small scale, but at large scale they can fail and lose scores, so use streaming or queues with retries. Making each stage `async` does not let the next stage start early: it only lets independent calls inside a stage wait at the same time.

How to attach these scores to a trace in LangChain and LangSmith is in [Evals in LangSmith](./langsmith-evals.md#attaching-scores-to-traces-in-code).

## Quick Q&A

| Question | Short answer |
| --- | --- |
| How do you evaluate RAG? | Retrieval (hit rate, MRR, context recall and precision) and generation (faithfulness, answer relevancy) separately |
| Which RAGAS metrics need the expected answer? | Context recall and context precision. Faithfulness and answer relevancy do not |
| A wrong chunk is ranked above the right ones. What falls? | Context precision, not recall |
| What goes in a golden dataset row? | ID, question, expected answer, ideally source, tags, expected chunk IDs and a version |
| Does the RAG pipeline see the reference answer? | No. Only the evaluators do |
| Passive or inline online evaluation? | Passive scores after the chain and adds no latency. Inline scores mid-run and can route or retry, so it suits agentic RAG |
| Can you compute context recall in production? | No, there is no expected answer. Use faithfulness, answer relevancy and custom retrieval checks |
| How do you evaluate an agent? | Task success, tool choice and order, arguments, cost and steps, and safety |
| Accuracy was 90 percent in the POC and 46 percent in production. Why? | The POC used tidy documents. Sample the real corpus, study its structure and test on the edge cases |
| How do you find which stage is failing? | Trace back from the answer: is it correct, was the evidence enough, did retrieval find it, did chunking keep it together, did parsing keep the structure |
| How do you prove a parser change helped? | Change only the parser, keep everything else fixed, tag records with the parser version and compare scores |
| What is a RAGAS blind spot? | A dropped table header: the answer is relevant and faithful and recall is fine, but it is incomplete. Add a custom metric such as the share of rows that keep their header meaning |
| How do you decide whether a custom metric is worth keeping? | Build two versions, plot the base metric against the custom metric over several samples, and drop it if it changes no decision |

## Related

- [RAG](../rag/): chunking, retrieval and the pipeline being scored.
- [Evals](./evals.md): rubrics, LLM judges, regression.
- [Observability](../observability/notes.md): tracing the retrieve, re-rank and generate steps.

## Notes

- Added from the Evals for enterprise RAG session: the RAGAS metric table, the golden dataset fields, and passive vs inline online evaluation.
- The "what falls" table is my summary of the instructor's live predictions. His run had a bug (a custom output failed with an index type error, and a fourth custom output was undefined), so not every prediction was checked on screen.
- The instructor said hallucination rate is "1 minus faithfulness". I kept it as "roughly", since it depends on the judge.
- His explanation of async was muddled: he first said a waiting stage lets others run, then corrected it. I kept the corrected version.
- His advice that background tasks fail at scale is his experience, not a measured fact.
- Mapping of metrics to inputs is from the session. The RAGAS library's own definitions (for example how answer relevancy is computed) are not stated, so check its docs.
- The quiz questions were not in the transcript. Release gates, the maths of the metrics and HNSW were announced for the next session.
- **The Sept 22 recording is filed as "knowledge graphs and GraphRAG" but contains no graph material.** The instructor opened with "the session name got misplaced", and the content is evals and RAGAS. When a student asked about graph RAG at the end of the previous session, he said it is "a separate part, later on". GraphRAG now has its own note, [GraphRAG](../rag/graphrag.md), built mainly from the Microsoft paper and docs.
- **Added from the Sept 22 session:** the trace-back questions, the Salesforce case study, the score-to-symptom table, the RAGAS blind spot with a custom metric, and the plain-dictionary pipeline. The diagram, and the wording of the symptom table, are mine.
- **Corrections and cautions:**
  - He said the embeddings compare "question and answer" to compute faithfulness. Faithfulness is judged by an LLM from the claims in the answer against the context. The embeddings are used for answer relevancy. I wrote the second version, which matches the table above.
  - The Salesforce figures (90, 46 and 64 percent) and the story of how they found the parser fault are from the instructor, and I could not check them against a published source.
  - "Always use plain dictionaries, never framework objects" is a strong preference. It helps portability, but you may still use a framework inside a step.
  - He said "context relevancy is mostly done with embeddings of question and answer". That is not how the RAGAS context metrics work. I left it out.
  - His live demo scored his hand-written answers, not real model answers, and a first attempt failed on a missing field, so the demo shows the method, not a real result.
- Left out of the Sept 22 material: the camera and attention remarks, the Sherlock Holmes and airport analogies, the quiz housekeeping, and a repeat of the whole retrieval pipeline recap (it is in [retrieval](../rag/retrieval.md#1-the-map-the-retrieval-pipeline-end-to-end)).
- Left out: environment setup, Pinecone keys shared in the chat, and the open knowledge format question, which he answered as the same trade-off as long context (see [when to use RAG](../rag/when-to-use-rag.md)).

---

[Evals](./README.md) · [Home](../../README.md)
