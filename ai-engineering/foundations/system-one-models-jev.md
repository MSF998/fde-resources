# System One models and Jev: AI that returns typed decisions instead of text

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

Most of what my ServiceNow platform asks an LLM is not writing: route this ticket, is it urgent, is this KB article relevant, may this agent step run. Jev is built only for those calls, returning a typed answer with a probability in about a tenth of a second at a small fraction of an LLM's price, so it could sit in front of the expensive model in my RAG pipelines, my knowledge-gap detector and EricaAgent's tool-call checks. The catch for client work is that every accuracy and speed figure is the vendor's own, so as an FDE I would only adopt it after a bake-off on the client's labelled tickets, which is also the answer interviewers want when a new model is hyped.

**Source:** [Introducing System One Models and Jev](https://typesafe.ai/blog/introducing-system-one-models-and-jev), TypeSafe AI, and the [TypeSafe docs](https://docs.typesafe.ai/introduction), read 20 December 2026. Asked for by MSF on 20 December 2026.

**Read first:** [Calibrated probabilities](../evals/calibrated-probabilities.md), [Tokens, IDs and decoding](./tokens-ids-and-decoding.md), [Classifier metrics](../evals/classifier-metrics.md), [When not to use an LLM](./notes.md#10-when-not-to-use-an-llm)

*Question this note answers: what is Jev, how is it different from an LLM with structured output, and when would I put it in a client's system?*

## What it is, in one paragraph

[TypeSafe AI](https://typesafe.ai/) launched **Jev** on 15 September 2026 as the first **System One model**. The name borrows from "System 1" thinking: fast, intuitive judgments, as opposed to slow step-by-step reasoning. You send a **state** (your data as text or JSON) and a set of typed **questions** about it. Jev answers every question in one parallel pass and returns typed values with probabilities. It never writes free text, so there is nothing to parse. TypeSafe sums it up as "a frontier-intelligence function call" and "Jev makes judgments, code makes decisions".

## How it differs from an LLM

| | LLM (even with JSON mode or tool calling) | Jev |
| --- | --- | --- |
| How output is produced | One token at a time (autoregressive) | All answers in one parallel pass; TypeSafe says it is transformer-based but not autoregressive |
| What comes back | Text that you constrain to a schema and parse | Typed values from a fixed set, plus a probability for each option |
| Several questions | One long prompt, or one call per question | Many questions in one request, each answered in isolation against the same state |
| Uncertainty | Usually none, or a number written as text | A probability per option and a confidence number |
| Training (as claimed) | Pretraining plus RLHF or RL on verifiable rewards | A new method, **RLCD** (reinforcement learning for calibrated decisions), aimed at honest probabilities; details not published |
| Pricing shape | Pay for input and (more for) output tokens | $0.042 per million input tokens, output free |
| Can it write, chat, code or act as an agent? | Yes | No. It is a component, not a replacement |

## The four question types

| Type | Asks | Returns |
| --- | --- | --- |
| **Choice** | Pick one option from a list you define | The choice, a probability per option, confidence |
| **Score** | Rate the state on ordered levels you define | The level, a probability per level, confidence |
| **Noul** | Is this statement true? | A probability from 0 to 1 that it is |
| **Box** | Where is this in an image? | Top, bottom, left, right as fractions, confidence |

The docs push you to keep each question **atomic**: ask about each factor separately and combine them in your own code, so each judgment can be logged and checked on its own.

## How you call it

The REST endpoint is `POST https://api.typesafe.ai/v1/systemone` with a bearer API key. Python (`typesafe-sdk`) and JavaScript SDKs exist. Shortened from the docs' quickstart:

```python
from typesafe_sdk import Choice, Noul, TypeSafeClient

with TypeSafeClient(model="jev-latest") as client:  # reads TYPESAFE_API_KEY
    r = client.system_one(
        state=ticket_text,
        questions={
            "team": Choice(
                instructions="Which team should handle this",
                criteria={"billing": "Payment issues", "technical": "Bugs or integrations"},
            ),
            "urgent": Noul(instructions="The message conveys urgency"),
        },
    )

if r.nouls["urgent"].noul > 0.7:   # probability, not a yes/no string
    escalate(r.choices["team"].choice)
```

**Where else it runs (what I saw):** Vercel's AI Gateway (model `typesafe-ai/jev`, through the experimental `evaluate` API in AI SDK 7, from 16 September 2026); documented integrations for LangChain (`TypeSafeClassifier`, including a gate before each tool call), Pydantic AI and DSPy (model string `typesafe:jev-latest`), and an n8n community node. TanStack AI, Netlify and Arize list Jev support in their own docs; I saw those only in search results.

**Limits from the docs:** 64k tokens per request (state plus all questions) and 32k per question; a `TypeSafe-Danger-Zone-Long-Context` header raises both to 262k but is slower and less accurate. Image input and Box exist, but the Jev 1.16 post (16 December 2026) says images and long context still sit in the "Danger-Zone". Rate limits are per organisation. Models are pinned by version (`jev-1.16.0`) or by alias (`jev-latest`), and 1.16 comes with a 24-month guaranteed lifespan.

**Data and compliance:** TypeSafe says it does not train on inputs or outputs. Zero data retention, a HIPAA BAA and SSO are on the enterprise plan only. A US-only endpoint costs 1.1x. I found no India or EU data-residency option, which matters for an Accenture client.

## Verified facts vs marketing claims

| Claim | Status |
| --- | --- |
| Returns only typed values from a defined set, with probabilities | **Verified** in the docs and API reference |
| Price $0.042 per million input tokens, output free | **Verified** on the pricing page (50% launch discount on 1.16 until 31 December 2026). The pricing FAQ asks whether prices are subsidised but shows no answer |
| 70 to 500 ms per call | **Vendor figure**, measured from a laptop; no third-party benchmark found |
| "193.6x faster, 444.6x cheaper" than LLMs | **Vendor figure** from its own workflow eval, whose reference answers came from GPT-6 Astra and Claude Fable 5.1, a bias TypeSafe admits. The home page's own side-by-side example works out to about 75x faster and 171x cheaper |
| 67% accuracy on four internal datasets, about level with GPT-5.6 Terra and Claude Sonnet 5 | **Vendor figure**, reported by The Batch; datasets not public, no standard benchmarks |
| "Zero hallucinations" | **True only in a narrow sense:** it cannot return a value outside the type. It can still pick the wrong option. TypeSafe says the 0% is by design, not measured |
| "Calibrated" probabilities | **Claimed, not shown:** no calibration metrics (ECE, reliability diagrams) are published |
| Fastest-adopted model on Vercel's AI Gateway | **Platform usage data** from Vercel (about 13% of paid teams within 24 hours, per The New Stack), not a quality measure |
| Founder "co-invented RLHF and InstructGPT" | **Company's wording.** Sequoia says CEO Diogo Almeida came up with the idea while working on InstructGPT and RLHF at OpenAI. Co-founders: Sasha Sheng and Erik Spock Gafni |
| Funding | $40M seed led by DCVC (The New Stack, September 2026); Sequoia and a16z announced a Series A in October 2026, size undisclosed |

## Known weak spots (from TypeSafe's own docs)

TypeSafe's "model jaggedness" page lists them openly, which is a good sign:

- Reads your question literally, including negations and scope words.
- Not a calculator: counting, numbers and date ordering are unreliable. Do those in code.
- Accuracy drops as the state fills with irrelevant text. Send only what the decision needs.
- Leans towards the first option in a Choice list.
- Treats state as data but is not hardened against **prompt injection** inside it.
- Multi-hop or double-negative questions do worse. Split them.
- Cannot generate text; forcing it through chained Choices is slow and poor.

## Jev vs the structured-output tools I already use

| Approach | What it guarantees | What it does not give you |
| --- | --- | --- |
| JSON mode or schema-enforced output | Valid JSON in your schema | A trustworthy probability; you still pay for output tokens and wait for decoding |
| Tool calling | The model picks a function and fills its arguments | Calibrated confidence; one long prompt carries every decision |
| Pydantic or BAML schemas | Typed parsing, retries and validation on the client | Anything about the model's certainty; they sit on top of an LLM |
| Small fine-tuned classifier (for example a BERT model) | Cheap, fast, can be calibrated | Needs labelled training data and retraining for each new label set |
| **Jev** | Typed answer, probability per option, many questions in parallel, no training needed | Free-text extraction, reasoning chains, generation; public evidence of accuracy and calibration |

Where an extracted field must be a string (a name, an amount), the docs pattern is to find candidates with regex or a cheap extractor and let Jev **choose** between them, or to let an LLM extract and Jev check the result.

## Where I would try it

1. **Ticket routing and urgency** on ServiceNow: Choice for assignment group, Noul for "needs a human", with probability thresholds per action and a review band.
2. **RAG passage filter:** score retrieved chunks for relevance before they reach the answering LLM, which cuts context and cost. TypeSafe has a cookbook for exactly this.
3. **Guardrail before a tool call** in EricaAgent: a Noul "this action matches the user's request and policy" before anything writes to a system.
4. **Knowledge-gap detector:** pairwise Noul "these two resolved tickets describe the same problem" to cluster recurring issues cheaply.
5. **Islamic Q&A RAG:** a Choice for which madhhab or topic a question is about, to steer retrieval. The answer itself stays with the LLM and the sources.

In each case the pattern is the same: Jev makes narrow judgments, my code makes the decision, and an LLM is called only where text is needed.

## Open questions before I would ship it for a client

- Calibration on the client's own data: run a labelled set and draw a reliability diagram before trusting any threshold.
- A bake-off against the current LLM prompt and a small fine-tuned classifier, on accuracy, cost and latency from India.
- Data residency, retention and whether the client's contract allows a US startup as a processor.
- Vendor risk: a young company with prices that may change; pin a version and keep the LLM path as a fallback.
- No architecture paper or public benchmark yet, so claims cannot be checked independently.

**Interview line:** "Most LLM calls in automation are decisions, not writing. A System One model like Jev answers those as typed values with a probability, in parallel, at a fraction of the cost. I would treat it as a component: atomic questions, thresholds per action by risk, code making the final decision, and a calibration check on the client's labelled data first, because the published numbers are all the vendor's."

**Interview question to practise:** *"A client routes 50,000 ServiceNow tickets a day through GPT-class prompts and the bill is too high. Someone suggests Jev. How would you evaluate the switch, and what would make you say no?"* (Cover: labelled sample, accuracy and calibration per class, latency and cost per ticket, review band size, injection risk in ticket text, data residency, and keeping the LLM as fallback.)

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is a System One model? | A model for fast, narrow judgments that returns typed answers, not text |
| What are Jev's four question types? | Choice, Score, Noul (yes/no probability) and Box (image region) |
| Why is output free? | It returns a few typed values, not generated tokens |
| Does "cannot hallucinate" mean always right? | No. It means it cannot return a value outside the type |
| What is RLCD? | TypeSafe's training method aimed at calibrated probabilities; details unpublished |
| What should stay in code, not in Jev? | Arithmetic, date comparisons, business rules and the final decision |
| Biggest risk in client use? | Unverified accuracy and calibration on their data, plus prompt injection in state |

## Sources and changes

- [TypeSafe AI home page](https://typesafe.ai/) and [pricing](https://typesafe.ai/pricing): price, claims, enterprise terms.
- [Introducing System One Models and Jev](https://typesafe.ai/blog/introducing-system-one-models-and-jev): architecture claims, RLCD, benchmarks and their caveats.
- [Don't call it a decision model](https://typesafe.ai/blog/dont-call-it-a-decision-model): judgments vs decisions, decomposing questions.
- [Jev 1.16](https://typesafe.ai/blog/jev-1-16), 16 December 2026: images and long context still experimental, 24-month lifespan.
- [TypeSafe docs](https://docs.typesafe.ai/introduction): quickstart, primitives, [confidence](https://docs.typesafe.ai/confidence), [models and limits](https://docs.typesafe.ai/models), [model jaggedness](https://docs.typesafe.ai/model-jaggedness), [integrations](https://docs.typesafe.ai/integrations).
- [TypeSafe: The Jevolution](https://sequoiacap.com/article/typesafe-the-jevolution), Sonya Huang and Sonali Singh, Sequoia Capital, 10 October 2026: founders, Series A.
- [Models built to do one thing well](https://www.deeplearning.ai/the-batch/models-built-to-do-one-thing-well), The Batch, 25 September 2026: internal accuracy figures, caveats, imitators (Laya, Bespoke Nimble, Kev).
- [TypeSafe's Jev and System One](https://thenewstack.io/typesafe-jev-system-one/), Adrian Bridgwater, The New Stack, 21 September 2026: seed funding, Vercel adoption, early developer tests.
- [Jev now available on AI Gateway](https://vercel.com/changelog/typesafe-ai-jev-now-available-on-ai-gateway), Vercel, 16 September 2026.
- **Added by me:** "Why it matters to me", the comparison with structured-output tools, "Where I would try it", the open questions, the interview line and question. The verified-vs-claimed labels are my reading of the sources above.

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
