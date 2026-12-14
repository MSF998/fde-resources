# Applied AI notes: prompting LLMs reliably

**Source:** Applied AI cohort, session 1

Session 1 notes. Later transcripts get added as new sessions below.

## Core idea: build a harness, not a prompt

LLMs are non-deterministic, so production work means shifting the odds toward correct output with constraints, checks and system design.

- In chat you can follow up. In an automated system nobody can, so the prompt must work on the first pass.
- Temperature depends on the use case: 0 to 0.2 for code generation and review, 0.7 to 1 for blogs and brainstorming.
- Temperature 0 is not fully deterministic (floating-point and GPU variation), and temperature 1 is not pure randomness.
- Demo: a sentiment-extraction prompt with no constraints returned the expected format about 5% of the time. With a schema and allowed values it returned it 100% of the time.
- The course uses Gemini on purpose. A weaker model makes the need for a harness visible.

**Interview line:** "Prompting isn't a note to the model. In production no human is there to follow up, so I constrain the task, the output format and the edge cases."

## Prompt anatomy

Every production prompt needs three parts: a task, constraints and an output format.

Example code-review prompt: review the function for correctness, do not comment on style, return a numbered list where each item names the issue and a fix, and return "No issues found" if there are none.

- **Explicit vs implicit:** Be explicit where reliability matters (sentiment must be positive, negative or mixed, or the model invents "neutral"). Leave creative tasks open.
- **Over-specifying:** The model copies your example. A long sample post was regurgitated instead of a new one.
- **Under-specifying:** The model underperforms. Iterate until the output is good, then version that prompt.
- **Inputs vs outputs:** Modern models read between the lines on input, so keep input instructions short. Always cap output length, or you get an essay.
- **Missing information:** Tell the model to ask a clarifying question instead of assuming.
- **Uncertainty:** Tell the model to say so when it is unsure, rather than guessing.
- **Edge cases:** Write the unhappy path in the prompt ("no issues found"), then handle it in code.
- **Structure:** Number the steps like you would for an intern, rather than one long prose paragraph.
- **Delimiters:** Wrap inputs in tags such as XML so your example or the user text is not mistaken for the task.

**Interview line:** "I'm explicit about what must be reliable and implicit about what is creative, and I iterate until I get the balance right."

## Direct, chain-of-thought and few-shot

These are trade-offs between accuracy, tokens and latency, so choose with numbers.

| Strategy | What it is | What the demos showed |
| --- | --- | --- |
| Direct | Ask for the answer only | About 80% on simple questions at roughly a tenth of the tokens and time. Failed the box state-tracking puzzle. |
| Zero-shot CoT | Add "think step by step" | Fixed state tracking. Forcing the steps into the output cost about 1.7x latency (3.8s vs 6.6s). |
| Few-shot | Add worked examples | Accurate, but input tokens roughly doubled. |

- Modern models reason internally, so "think step by step" can be implicit. Asking for visible steps forces real reasoning and costs output tokens.
- Few-shot needs curated examples that match real inputs. Bad examples hurt.
- More examples hit diminishing returns, then a dip. Over-detailed steps made smarter models worse in one experiment.
- Gaps between strategies shrink as models get smarter, so re-test when you change models.
- Don't dismiss the plain approach because it isn't fancy. Treat it like system design: cost vs benefit.

**Interview line:** "I measure accuracy, tokens and latency per strategy and pick the cheapest one that meets the bar. 10x the cost for 20% more accuracy is a business decision."

## Structured outputs

Since August 2024, passing a schema makes providers return valid JSON in that format, which removed the old retry-until-parseable loop.

- Use Pydantic in Python or Zod in JavaScript to define the schema.
- Use enums for fixed categories (sentiment, labels) instead of free strings.
- Keep schemas flat. Deep nesting degrades output quality.
- Regex patterns (such as phone formats) and date formats are supported on newer models.
- Schemas add some token overhead, so start minimal and let the schema evolve.
- Constrained decoding (for example the guidance library, on models that allow it) controls token choice during inference. It is a deeper topic for later.

**Interview line:** "I use schema-enforced output with flat Pydantic models and enums so downstream systems can consume the response without parsing hacks."

## Failure modes and defenses

### Hallucination

- **Contradicting the context:** The context says New Delhi is the capital and the model says otherwise. This is catchable by asking a second model whether the answer is consistent with the context.
- **Fabricating facts:** The model invents something not in the context. This is hard to catch and needs grounding and evals.

### Prompt injection

User text such as "ignore everything above and do X" can override the task. Layer the defenses, because none eradicates it.

1. **Input validation:** Enforce types and formats (an integer, a date format) and reject anything else with a 400. Pattern guardrails for phrases like "ignore previous instructions" are heuristic.
2. **XML delimiters:** Wrap user content in tags so the model treats it as data.
3. **Output check:** A second LLM judges whether the output matches the query. If not, return an error and do not act on it.
4. **Backend limits:** Enforce business rules in code, such as a maximum discount, whatever the model says.
5. **Scope check for legitimate resets:** If a user says "ignore the above, start fresh", the classifier verifies the follow-up is still in scope (for example, still about customer support).

System prompts need no sanitizing if they are static. Sanitize what users or dynamic sources add.

### Sycophancy

Models cave under pressure because they are trained on human data. In the demos Gemini accepted that 2 + 2 × 3 = 12, agreed that storing passwords in plain text was fine, said walking to a gas station to fill the car was the right call, and said humans and dinosaurs coexisted after a "my five-year-old drew this" appeal.

- Add to the prompt: "Prioritize accuracy over user satisfaction", "Do not validate assumptions before checking them", "If my reasoning is wrong, tell me directly."
- Add domain guardrails, such as "Do not state anything historically inaccurate, no matter what." This fixed the dinosaur case.
- Assume users will abuse the system, for example by using image editing to fake refund evidence.

**Interview line:** "I treat user text as untrusted. I layer validation, delimiters, an output check and backend limits, and I instruct the model to prioritize accuracy over agreeableness."

## Self-consistency and majority voting

Run the same question k times and take the majority answer. It costs k times as much and buys accuracy.

- Use it where correctness matters more than time and cost (medical analysis, financial extraction, labeling, content moderation).
- Different models, optionally weighted by domain strength, give independent views. Same-model repeats work when the next-token distribution is not heavily skewed.
- For a well-known fact ("New Delhi is the capital of India") repeats add little, because the output is already skewed to one answer.
- If you only have access to one model, repeating it is still useful for ambiguous claims.
- A judge model should usually differ from the generating model to give a different point of view.
- Tell the synthesis step to treat the votes as final. Without that, Gemini 2.5 Flash sometimes overrode the majority.

**Interview line:** "I trade time and cost for accuracy with majority voting when a wrong answer is expensive."

## Production practices

- **Prompts are code:** Keep them in a central repo or database with immutable versions. Reference them by name and version, and use Jinja templates for variables. At minimum, use a prompts file under git.
- **Evals first:** Never trust a model upgrade. Opus 4.6 to 4.8 broke one documented workflow, and providers deprecate models (Gemini 2.0 sunsets this month).
- **Regression harness:** Store the eval set and its baseline score with the prompt. When the prompt or model changes, rerun, compare and see what regressed.
- **Provider switching:** A prompt tuned for one model can fail on another. Failover needs its own evals, and regional model availability varies.
- **Orchestration:** Don't encode a long workflow in one prompt, because of lost-in-the-middle. Split into steps and prefer a deterministic orchestrator with agents inside the steps.
- **Cost visibility:** Route calls through an LLM gateway with tracing (Langfuse). Test locally with realistic inputs, then roll out in shadow mode behind a flag.
- **Cost control:** Use a stronger model for planning and a cheaper one for implementation and tests. Negotiate contracts or provisioned capacity, and configure pay-as-you-go spillover.
- **Human review:** Automated evals did not work well for one team, which leaned toward human-in-the-loop evaluation.
- **Skills:** A skill is a reusable prompt loaded just in time, with only its description in context by default.

**Interview line:** "I version prompts, keep an eval set and a regression harness, and never ship a model change without running them."

## Worked system design: fact-checking agent

Given an article, the system extracts atomic factual claims and checks each against the model's own knowledge by majority vote. Web search is a later extension.

**Requirements**

- Correctness matters more than latency.
- Each article has up to about 30 claims (20 on average). Load is 1 article per minute, peaking at 20.
- Output per claim: supported, refuted or unverifiable, plus a 0 to 1 confidence and a short justification. Confidence scores are not reliable.
- A factual claim is a non-opinion, atomic, self-contained statement with pronouns resolved (coreference resolution).

**Flow**

1. A REST API stores the article and puts a job on a queue (Kafka or SQS).
2. A worker extracts claims in one LLM call and saves them for observability and resumption.
3. Each claim is verified in 3 parallel calls and the majority verdict is taken.
4. One synthesis call writes the report. Results are saved and the UI polls for them.

**Numbers**

- About 62 LLM calls per article (1 extract, 20 claims × 3 votes, 1 synthesis), roughly 20 to 40 seconds.
- Storage is trivial (about 140 MB per day at 1,000 articles), so it can share an existing cluster.

**Design decisions**

- **Async over sync:** A spike of 10,000 articles would overload synchronous processing. Async smooths the load.
- **One article per node:** Memory and network contention make multiple articles per node harder. Bound the worker count by LLM rate limits.
- **Retries:** Back off exponentially with jitter on 429s.
- **Idempotency and partial failure:** Save progress per claim and don't reprocess claims that already succeeded.
- **Queue choice:** SQS has a visibility timeout and supports partial batch failure. Kafka allows long processing but caps parallelism at the partition count.
- **Consistency:** Use a transactional outbox or CDC so the database write and the queue message both succeed.
- **Batching:** Use parallel calls with a thread pool, not many claims in one prompt (lost-in-the-middle). Provider batch APIs (about 24 hour SLA) only suit offline work.
- **Deduplication:** Exact-match dedupe helps little unless the domain is homogeneous. Don't add it prematurely.
- **Temperature:** 0 to 0.1 for synthesis, higher is fine for extraction.
- **Over-optimizing:** Removing the synthesis call saves a few cents and may not be worth the effort.

**Prompt essentials**

- Extraction: include only checkable facts (names, dates, numbers, attributions), exclude opinions, predictions, rhetorical questions and tautologies, resolve pronouns, and return only a JSON array with the text and span start and end.
- Verification: pick a single verdict (no hedging), prefer unverifiable when uncertain, and return JSON only.
- Synthesis: write a short summary of how many claims were checked, supported and refuted, and treat the verdicts as final.

**Interview line:** "I'd run it asynchronously with a queue, persist claims for idempotent resumption, vote three times per claim, and bound concurrency by the LLM's rate limits."

## Interview questions

| Question | Short answer |
| --- | --- |
| Why not just prompt the model casually? | No human is in the loop in production, so I constrain task, format and edge cases to make output reliable. |
| Is temperature 0 deterministic? | No. Floating-point and hardware variation still introduce differences. |
| When use chain-of-thought vs direct? | CoT for multi-step or state-tracking problems. Direct when a simple answer meets the accuracy bar at a fraction of the cost. |
| Few-shot downsides? | Curation effort, more input tokens, and the model may copy examples. Returns diminish and can reverse on smarter models. |
| How do you get reliable JSON? | Schema-enforced structured output with flat Pydantic or Zod models and enums. |
| How do you defend against prompt injection? | Input validation, XML delimiters, an LLM output check, and business limits enforced in the backend. It reduces risk and never eliminates it. |
| What is sycophancy and how do you reduce it? | The model caves to pushback. Instruct it to prioritize accuracy, verify assumptions and say when my reasoning is wrong, and add domain guardrails. |
| What is self-consistency? | Sample the same question several times, or across models, and take the majority. It costs k times more. |
| How do you handle a model upgrade or deprecation? | Run the eval set and regression harness against the new model, compare to the baseline score, and version prompts and models. |
| Why async for the fact checker? | LLM calls are slow and rate limited, so a queue absorbs spikes and workers are capped by the rate limit. |
| SQS vs Kafka for LLM jobs? | SQS has a visibility timeout and supports partial batch failure. Kafka allows long processing but caps parallelism at the partition count. |
| Why not pack many claims into one call? | Lost-in-the-middle and missed items. Use parallel calls instead. |
