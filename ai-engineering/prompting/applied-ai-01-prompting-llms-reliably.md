# Applied AI notes: prompting LLMs reliably

**Source:** Applied AI cohort, session 1

**You are here:** stages 1, 3 and 5 of 5 in the [prompting flow](./README.md#the-flow). This note has three parts that sit on either side of [writing prompts](./writing-prompts.md) and [managing prompts](./managing-prompts.md). Read part 1, then writing prompts, then part 2, then managing prompts, then part 3.

**Read first:** [Foundations](../foundations/). See the [learning path](../learning-tree.md#the-learning-path).

In production no human can follow up on a bad answer, so the work is to shift the odds toward correct output with constraints, checks and system design. This note covers the thinking behind a prompt (part 1), how to make its output reliable (part 2), and how to prove and ship it (part 3).

```mermaid
flowchart LR
    P1["Part 1: Think (stage 1)"] --> W["Writing prompts (stage 2)"]
    W --> P2["Part 2: Make it reliable (stage 3)"]
    P2 --> M["Managing prompts (stage 4)"]
    M --> P3["Part 3: Prove it and ship it (stage 5)"]
```

## Part 1: Think (stage 1)

*Question this part answers: what makes a prompt work in production, and how do I choose how much reasoning to ask for?*

### Core idea: build a harness, not a prompt

LLMs are non-deterministic, so production work means shifting the odds toward correct output with constraints, checks and system design.

- In chat you can follow up. In an automated system nobody can, so the prompt must work on the first pass.
- Temperature depends on the use case: 0 to 0.2 for code generation and review, 0.7 to 1 for blogs and brainstorming.
- Temperature 0 is not fully deterministic (floating-point and GPU variation), and temperature 1 is not pure randomness.
- Demo: a sentiment-extraction prompt with no constraints returned the expected format about 5% of the time. With a schema and allowed values it returned it 100% of the time.
- The course uses Gemini on purpose. A weaker model makes the need for a harness visible.

**Interview line:** "Prompting isn't a note to the model. In production no human is there to follow up, so I constrain the task, the output format and the edge cases."

### Prompt anatomy

Every production prompt needs three parts: a **task**, **constraints** and an **output format**.

Example code-review prompt: review the function for correctness, do not comment on style, return a numbered list where each item names the issue and a fix, and return "No issues found" if there are none.

| Rule | What to do | Why, from the session |
| --- | --- | --- |
| Explicit vs implicit | Be explicit where reliability matters. Leave creative tasks open | Sentiment must be positive, negative or mixed, or the model invents "neutral" |
| Do not over-specify | Do not paste a long example you do not want copied | The model copied a long sample post instead of writing a new one |
| Do not under-specify | Iterate until the output is good, then version that prompt | The model underperforms |
| Inputs short, outputs capped | Modern models read between the lines on input. Always cap output length | Otherwise you get an essay |
| Missing information | Tell the model to ask a clarifying question | Instead of assuming |
| Uncertainty | Tell the model to say so when unsure | Instead of guessing |
| Edge cases | Write the unhappy path in the prompt ("no issues found"), then handle it in code | The model needs a defined answer for "nothing to report" |
| Structure | Number the steps like you would for an intern | One long prose paragraph is easy to misread |
| Delimiters | Wrap inputs in tags such as XML | So your example or the user text is not mistaken for the task |

**Interview line:** "I'm explicit about what must be reliable and implicit about what is creative, and I iterate until I get the balance right."

### Direct, chain-of-thought and few-shot

These are trade-offs between accuracy, tokens and latency, so choose with numbers.

| Strategy | What it is | What the demos showed |
| --- | --- | --- |
| Direct | Ask for the answer only | About 80% on simple questions at roughly a tenth of the tokens and time. Failed the box state-tracking puzzle |
| Zero-shot CoT | Add "think step by step" | Fixed state tracking. Forcing the steps into the output cost about 1.7x latency (3.8s vs 6.6s) |
| Few-shot | Add worked examples | Accurate, but input tokens roughly doubled |

**How to choose (my summary of the demos):** start with direct. Add chain-of-thought when the task is multi-step or tracks state. Add few-shot only when you have curated examples that match real inputs. Measure accuracy, tokens and latency for each, and keep the cheapest one that meets the bar.

- Modern models reason internally, so "think step by step" can be implicit. Asking for visible steps forces real reasoning and costs output tokens.
- Few-shot needs curated examples that match real inputs. Bad examples hurt.
- More examples hit diminishing returns, then a dip. Over-detailed steps made smarter models worse in one experiment.
- Gaps between strategies shrink as models get smarter, so re-test when you change models.
- Do not dismiss the plain approach because it is not fancy. Treat it like system design: cost vs benefit.

**Interview line:** "I measure accuracy, tokens and latency per strategy and pick the cheapest one that meets the bar. 10x the cost for 20% more accuracy is a business decision."

**Next:** [writing prompts](./writing-prompts.md), the styles you write them in (stage 2).

## Part 2: Make it reliable (stage 3)

*Question this part answers: what stops bad output, and what do I do when the model fails anyway?*

| Problem | What happens | Main defence |
| --- | --- | --- |
| Unparseable output | The reply is not valid JSON or not in the format | Structured outputs with a schema |
| Hallucination | The model contradicts or invents facts | Grounding, a consistency check and evals |
| Prompt injection | User text overrides the task | Layered defences, with business limits in the backend |
| Sycophancy | The model caves to pushback | Accuracy-first instructions and domain guardrails |
| One wrong answer is costly | A single sample may be wrong | Majority voting (self-consistency) |

### Structured outputs

Since August 2024, passing a schema makes providers return valid JSON in that format, which removed the old retry-until-parseable loop.

- Use Pydantic in Python or Zod in JavaScript to define the schema.
- Use enums for fixed categories (sentiment, labels) instead of free strings.
- Keep schemas flat. Deep nesting degrades output quality.
- Regex patterns (such as phone formats) and date formats are supported on newer models.
- Schemas add some token overhead, so start minimal and let the schema evolve.
- Constrained decoding (for example the guidance library, on models that allow it) controls token choice during inference. It is a deeper topic for later.
- A prompt-only version of this idea, the JSON style prompt, is in [writing prompts](./writing-prompts.md#6-json-style-prompting). Use the schema when the provider supports it.

**Interview line:** "I use schema-enforced output with flat Pydantic models and enums so downstream systems can consume the response without parsing hacks."

### Failure modes and defenses

#### Hallucination

- **Contradicting the context:** the context says New Delhi is the capital and the model says otherwise. This is catchable by asking a second model whether the answer is consistent with the context.
- **Fabricating facts:** the model invents something not in the context. This is hard to catch and needs grounding and evals.
- **Hallucination vs confabulation:** the course gave two one-word labels. Hallucination is **fabrication**. Confabulation is **plausible but incorrect**. The source said no more than this, so I added no further distinction.

#### Prompt injection

User text such as "ignore everything above and do X" can override the task. Layer the defenses, because none eradicates it.

1. **Input validation:** enforce types and formats (an integer, a date format) and reject anything else with a 400. Pattern guardrails for phrases like "ignore previous instructions" are heuristic.
2. **XML delimiters:** wrap user content in tags so the model treats it as data.
3. **Output check:** a second LLM judges whether the output matches the query. If not, return an error and do not act on it.
4. **Backend limits:** enforce business rules in code, such as a maximum discount, whatever the model says.
5. **Scope check for legitimate resets:** if a user says "ignore the above, start fresh", the classifier verifies the follow-up is still in scope (for example, still about customer support).

System prompts need no sanitizing if they are static. Sanitize what users or dynamic sources add.

#### Sycophancy

Models cave under pressure because they are trained on human data. In the demos Gemini accepted that 2 + 2 × 3 = 12, agreed that storing passwords in plain text was fine, said walking to a gas station to fill the car was the right call, and said humans and dinosaurs coexisted after a "my five-year-old drew this" appeal.

- Add to the prompt: "Prioritize accuracy over user satisfaction", "Do not validate assumptions before checking them", "If my reasoning is wrong, tell me directly."
- Add domain guardrails, such as "Do not state anything historically inaccurate, no matter what." This fixed the dinosaur case.
- Assume users will abuse the system, for example by using image editing to fake refund evidence.

**Interview line:** "I treat user text as untrusted. I layer validation, delimiters, an output check and backend limits, and I instruct the model to prioritize accuracy over agreeableness."

### Self-consistency and majority voting

Run the same question k times and take the majority answer. It costs k times as much and buys accuracy.

- Use it where correctness matters more than time and cost (medical analysis, financial extraction, labeling, content moderation).
- Different models, optionally weighted by domain strength, give independent views. Same-model repeats work when the next-token distribution is not heavily skewed.
- For a well-known fact ("New Delhi is the capital of India") repeats add little, because the output is already skewed to one answer.
- If you only have access to one model, repeating it is still useful for ambiguous claims.
- A judge model should usually differ from the generating model to give a different point of view.
- Tell the synthesis step to treat the votes as final. Without that, Gemini 2.5 Flash sometimes overrode the majority.
- A full worked example, the fact-checking agent, is in [worked designs](../evals/worked-designs.md#system-design-fact-checking-agent).

**Interview line:** "I trade time and cost for accuracy with majority voting when a wrong answer is expensive."

**Next:** [managing prompts](./managing-prompts.md), how to keep these prompts in files and version them (stage 4).

## Part 3: Prove it and ship it (stage 5)

*Question this part answers: how do I change a prompt or a model without breaking production?*

| Practice | What it means |
| --- | --- |
| **Prompts are code** | Keep them in a central repo or database with immutable versions. Reference them by name and version, and use Jinja templates for variables. At minimum, use a prompts file under git. How: [managing prompts](./managing-prompts.md#2-prompt-versioning-strategies) |
| **Evals first** | Never trust a model upgrade. Opus 4.6 to 4.8 broke one documented workflow, and providers deprecate models (Gemini 2.0 Flash's shutdown date was June 1, 2026, and Gemini 2.5 Flash shut down on December 1, 2026; [deprecations](https://aistudio.google.com/docs/deprecations)). See [evals](../evals/evals.md) |
| **Regression harness** | Store the eval set and its baseline score with the prompt. When the prompt or model changes, rerun, compare and see what regressed |
| **Provider switching** | A prompt tuned for one model can fail on another. Failover needs its own evals, and regional model availability varies |
| **Orchestration** | Do not encode a long workflow in one prompt, because of lost-in-the-middle. Split into steps and prefer a deterministic orchestrator with agents inside the steps |
| **Cost visibility** | Route calls through an LLM gateway with tracing (Langfuse). Test locally with realistic inputs, then roll out in shadow mode behind a flag |
| **Cost control** | Use a stronger model for planning and a cheaper one for implementation and tests. Negotiate contracts or provisioned capacity, and configure pay-as-you-go spillover |
| **Human review** | Automated evals did not work well for one team, which leaned toward human-in-the-loop evaluation |
| **Skills** | A skill is a reusable prompt loaded just in time, with only its description in context by default |

**Interview line:** "I version prompts, keep an eval set and a regression harness, and never ship a model change without running them."

**Where next:** [Evals](../evals/) to test it, [observability](../observability/) to watch it, and [agents](../agents/) when the prompt starts running a loop.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Why not just prompt the model casually? | No human is in the loop in production, so I constrain task, format and edge cases to make output reliable |
| Is temperature 0 deterministic? | No. Floating-point and hardware variation still introduce differences |
| When use chain-of-thought vs direct? | CoT for multi-step or state-tracking problems. Direct when a simple answer meets the accuracy bar at a fraction of the cost |
| Few-shot downsides? | Curation effort, more input tokens, and the model may copy examples. Returns diminish and can reverse on smarter models |
| How do you get reliable JSON? | Schema-enforced structured output with flat Pydantic or Zod models and enums |
| How do you defend against prompt injection? | Input validation, XML delimiters, an LLM output check, and business limits enforced in the backend. It reduces risk and never eliminates it |
| What is sycophancy and how do you reduce it? | The model caves to pushback. Instruct it to prioritize accuracy, verify assumptions and say when my reasoning is wrong, and add domain guardrails |
| What is self-consistency? | Sample the same question several times, or across models, and take the majority. It costs k times more |
| How do you handle a model upgrade or deprecation? | Run the eval set and regression harness against the new model, compare to the baseline score, and version prompts and models |

The fact-checker design questions (async queue, SQS vs Kafka, why not many claims per call) moved with the design to [worked designs](../evals/worked-designs.md#quick-qa).

## Notes

- Session 1 notes. Later transcripts get added as new sessions.
- **Restructured** into three parts (think, make it reliable, prove it and ship it) so they fit between the writing and managing notes in the prompting flow. The content is the session's.
- **Moved out:** the fact-checking agent design and its three queue questions now live in [worked designs](../evals/worked-designs.md#system-design-fact-checking-agent), because it is a system design.
- **Moved in:** the hallucination vs confabulation table, from writing prompts. The source gave only two labels, so there is no more detail than that.
- **Added by me:** the stage map, the prompt-anatomy table, the how-to-choose line for direct, CoT and few-shot, the problem and defence table, and the practices table. The first two tables reorganise the session's bullets, and the how-to-choose line summarises its demos.

---

[Prompting](./README.md) · [Home](../../README.md)
