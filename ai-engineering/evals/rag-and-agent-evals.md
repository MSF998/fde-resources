# RAG and agent evals

**Source:** FDE course, "Evals for enterprise RAG" session, plus the build-day notes on tool judges

How to score a RAG system and an agent. The concepts of rubrics, judges and regression are in [Evals](./evals.md). Running these in LangSmith is in [Evals in LangSmith](./langsmith-evals.md).

## RAG: retrieval and generation separately

Evaluate retrieval and generation **separately**, so you know which half is failing.

| Part | What to measure | Example failure |
| --- | --- | --- |
| Retrieval | Hit rate (recall at k), MRR, context relevance | The right page never reaches the model |
| Generation | Faithfulness (every claim supported by the retrieved text), answer relevance | The model adds a fact that is in no source |

If retrieval is bad, fix chunking, embeddings or search. If retrieval is good and the answer is still wrong, fix the prompt or the model. See the [RAG notes](../rag/).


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
- Left out: environment setup, Pinecone keys shared in the chat, and the open knowledge format question, which he answered as the same trade-off as long context (see [chunking and ingestion](../rag/chunking-and-ingestion.md#1-do-you-need-retrieval-at-all)).

---

[Evals](./README.md) · [Home](../../README.md)
