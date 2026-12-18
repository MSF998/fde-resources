# Evals in LangSmith

**Source:** FDE course, "Evaluation Basics with LangSmith", the build day, and "Evals for enterprise RAG"

**Read first:** [Evals](./evals.md), [RAG and agent evals](./rag-and-agent-evals.md), [LangChain](../frameworks/langchain/). See the [learning path](../learning-tree.md#the-learning-path).

The tool mechanics: datasets, targets, evaluators, experiments, the online judge, and attaching scores to traces. Read [Evals](./evals.md) first for what to measure, and [RAG and agent evals](./rag-and-agent-evals.md) for the RAG metrics. Tracing itself is in [observability](../observability/notes.md). The same ideas carry over to Langfuse and Arize Phoenix, which the instructor planned to show later.

## Offline evaluation: dataset, target, evaluators

An **offline evaluation** runs your system over a saved dataset and scores the results, before release. In LangSmith it has four parts.

```mermaid
flowchart LR
    D[(Dataset of example inputs)] --> T[Target: your chat function]
    T --> O[Output as a dictionary]
    O --> E[Evaluators: code or LLM]
    E --> X[Experiment: scores per example and pass rate]
```

| Part | What it is |
| --- | --- |
| Dataset | The test inputs, stored in LangSmith. Create it once from a script, from your own data or from production traces |
| Target | The function under test. It takes one example's inputs and returns a dictionary, such as `{"response": text}`. It is your real driver function (the one that calls the agent), not a raw message object |
| Evaluators | Functions that take the output and return a score, plus an optional comment. You can pass several. Each becomes a column of feedback |
| Experiment | One run over the whole dataset. LangSmith stores each input, output and score, and shows a pass rate |

The call is one line: `client.evaluate(target, data=<dataset name>, evaluators=[...])`. LangSmith reads each example from the dataset, passes its inputs to the target, takes the output and hands it to each evaluator.

**Example from the session:** a campaign message agent with two code evaluators, message format and length, and message uniqueness. The first test run used a mock target that returned canned responses, so the whole pipeline could be tried without an LLM. Result: 67% of outputs followed the length rule, so 33% broke it. Opening the experiment as a table showed which responses failed. In the real project the same target calls the agent for each input.

**Layout that worked for the project**

- A script that creates the dataset in LangSmith.
- A module of evaluator functions.
- An offline evaluation script that wires the target, the dataset name and the evaluators together.

The evaluator functions are written in Python and passed to LangSmith. The session recommended this over building evaluators in the LangSmith web UI, because code is versioned and reproducible, and it is closer to production.

**Why the output format matters:** the target must return a plain dictionary. If it returns the framework's message object, the evaluators will not find the field they expect.

**Interview line:** "I keep a dataset in LangSmith, a target function that calls the real agent, and a set of code and LLM evaluators. Each run is an experiment, so I can compare pass rates before and after a change."

## Running RAG evals with aevaluate

Locally you loop over the golden dataset, score each row and plot with matplotlib. LangSmith does the looping and stores everything in one place:

1. **Upload once.** Create a dataset, then add one *example* per row: `inputs` = the question, `outputs` = the expected answer, plus metadata.
2. **Run an experiment.** Call `aevaluate` with three things: the dataset, a **target** (a small function that runs your pipeline on one question and returns the answer, the retrieved chunks and their IDs), and the four metric functions as **evaluators**.
3. LangSmith runs the target for each example. It hands the evaluators the question and expected answer (from the dataset) and the pipeline's output (from the run). Each evaluator returns a name and a score, such as `context_recall: 0.8`.
4. Scores are stored as feedback beside each run, so you can chart and compare experiments.

Use the async version (`aevaluate`) when the pipeline is async. Create a **new LangSmith project and API key** for this work so old runs do not mix in. For what a dataset row contains, see [a golden dataset for RAG](./rag-and-agent-evals.md#a-golden-dataset-for-rag).

## Online evaluation with an LLM judge

The offline and online choices are in [Evals](./evals.md#offline-and-online-evaluation). This is the setup.

**Setting up an online LLM judge in LangSmith**

1. Create an evaluator on the project and choose LLM as judge.
2. **Filters:** run name (the main agent), status success (only score runs that produced text) and run type. Forgetting these filters is the common mistake.
3. **Mapping:** the input and output fields from a sample trace. If the output does not appear where you expect, open the JSON view of the run and find the real field.
4. **Prompt:** copy in your rubric and map the user request and the agent response into it.
5. **Model:** an OpenAI model, or an OpenAI-compatible endpoint (for example OpenRouter by giving its URL and key).
6. **Feedback configuration:** set the output format correctly (Boolean or score). A wrong format is a common reason the judge returns nothing useful.
7. **Sampling rate:** the share of traffic to score. It controls cost, so always set it.
8. Test it on a sample, save it, send a few requests through the app, and the scores appear on the monitoring charts and on each trace.

**A tool-call evaluator.** Filter on run type `tool`, take the output's `tool_calls` as the thing being judged and the user input as context, and score two things: tool selection (right tools for the request) and tool efficiency (no unnecessary or repeated calls). A run with no tool call scored well because none was needed.
**A tool-call evaluator.** Filter on run type `tool`, take the output's `tool_calls` as the thing being judged and the user input as context, and score two things: tool selection (right tools for the request) and tool efficiency (no unnecessary or repeated calls). A run with no tool call scored well because none was needed.

## Attaching scores to traces in code

Two ways to attach scoring in LangChain with LangSmith (for passive and inline scoring, see [RAG and agent evals](./rag-and-agent-evals.md#online-evaluation-for-rag-passive-and-inline)):

1. **Listener on the root run:** wrap the pipeline so that a function runs when the whole chain ends. It computes the scores and writes each one as feedback on the run (feedback key, score, run ID). You do not call the function yourself.
2. **Callback on each run:** a callback class with an end hook that fires after every run. It checks whether this run is the one it cares about (for example, its output contains the retrieval candidates, or its name is the retrieval step), applies custom logic such as "is the required document among the candidates", and attaches a score to that run. Filtering by run name is more robust than testing for a field in the output.

The trace itself is also a run, so scores can be attached at trace level or to one step.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is an offline evaluation in LangSmith? | Run a target function over a stored dataset, score each output with evaluators, and compare experiments |
| What goes into `client.evaluate`? | The target function, the dataset name and a list of evaluators |
| What do you set when making an online judge? | Filters, field mapping, prompt, model, feedback format and a sampling rate |
| How do you score RAG with LangSmith? | Upload the golden rows as a dataset, then `aevaluate` with a target that runs the pipeline and the four metrics as evaluators |
| Two ways to attach scores to a trace? | A listener on the root run, or a callback class that fires after every run |

## Related

- [Evals](./evals.md): rubrics, judges, where to run evals.
- [RAG and agent evals](./rag-and-agent-evals.md): the metrics these evaluators compute.
- [Observability](../observability/notes.md): the traces and the dashboard these scores appear on.

## Notes

- The 67% result, the mock target and the file layout are from the Evaluation Basics session. The call signature and the dictionary output are as described there. Check against the LangSmith docs for your installed version. The recording ends partway through the walk-through.
- Left out: quiz and attendance talk, setup of API keys and environment files, and a note about moving the code into the main codebase.
- The build-day online judge: the filter details (run name, status, run type) are as the session described. The session did not say which filter it set first.
- Custom metrics and feedback loops beyond this were not covered. Release gates were announced for the next session.

---

[Evals](./README.md) · [Home](../../README.md)
