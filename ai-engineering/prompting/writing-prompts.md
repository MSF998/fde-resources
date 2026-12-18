# Writing prompts

**Source:** FDE course, technical session 02

**Date:** 2026-04-25 | **Track:** Technical | **Session:** 02

**You are here:** stage 2 of 5 in the [prompting flow](./README.md#the-flow). Before this: [part 1 of the cohort note](./applied-ai-01-prompting-llms-reliably.md#part-1-think-stage-1) (why a harness, prompt anatomy). Next: [part 2, make it reliable](./applied-ai-01-prompting-llms-reliably.md#part-2-make-it-reliable-stage-3), then [managing prompts](./managing-prompts.md).

**Read first:** [part 1 of the cohort note](./applied-ai-01-prompting-llms-reliably.md#part-1-think-stage-1). See the [learning path](../learning-tree.md#the-learning-path).

How to write a prompt: habits to keep, the main prompt styles, and what a production system prompt looks like. For keeping prompts in files and versioning them, see [managing prompts](./managing-prompts.md).

```mermaid
flowchart LR
    A[1. Habits] --> B[2. Choose a style]
    B --> C[3. 7 tag]
    B --> D[4. Markdown]
    B --> E[5. Keyword]
    B --> F[6. JSON style]
    C --> G[7. A real system prompt]
    D --> G
    F --> G
```

## 1. Habits to remember

| Habit | Why | What to do |
| --- | --- | --- |
| Longer prompts are fine | A short prompt leaves the model to guess | Add detail that removes a guess. Every line should earn its place (see "Curate" below) |
| Build model-specific prompts | Models prefer different formats | Claude prefers XML. GPT prefers markdown |
| Keep updating prompts when models update | A new model can behave differently | Re-run your evals on every model change. See [part 3 of the cohort note](./applied-ai-01-prompting-llms-reliably.md#part-3-prove-it-and-ship-it-stage-5) |
| Curate | LLMs degrade when overwhelmed with irrelevant tokens, and hallucinations increase with noise | Remove text the task does not need |
| Start small | A small prompt is easier to debug | Add instructions one at a time, as failures show up |
| Keep your prompts specific | A vague prompt gives a vague answer | Name the task, the audience and the format |

"Longer is fine" and "curate" can look like opposites. My reading: long is fine as long as everything in it is relevant. The source listed both without reconciling them.

## 2. Choosing a style

Prompts can be written in four styles. The session taught each as a separate technique. Pick by what the output is for.

| Style | Use it when | Strength | Watch out |
| --- | --- | --- | --- |
| [7 tag](#3-the-7-tag-technique) | A rich task with a persona, context and steps (planning, advice) | Covers everything a model needs to not assume | Longer to write |
| [Markdown](#4-markdown-prompting) | A structured task where the answer is parsed or screened | The headings give a clear hierarchy, so attention does not blur | The model may still ignore a rule buried in a long section |
| [Keyword](#5-keyword-prompting) | Image or video generation, or search-style input | Short and dense | A blunt tool. No structure or logic |
| [JSON style](#6-json-style-prompting) | The output feeds code and must be typed | Fixes the schema and kills chatty text | Provider-enforced schemas are stronger when available |

```mermaid
flowchart TD
    A{What is the output for?} -->|Image or video, or a search query| K[Keyword]
    A -->|Parsed by code| J[JSON style, or a provider schema]
    A -->|Read by a person| B{Does it need a persona and step by step reasoning?}
    B -->|Yes| T[7 tag]
    B -->|No, a structured task| M[Markdown]
```

The chooser diagram and the strength and watch-out columns are my summary of the session's descriptions. Model preference also matters: use XML-style tags for Claude and markdown for GPT.

## 3. The 7 tag technique

| Tag | What it holds |
| --- | --- |
| **Role** | The persona |
| **Task** | The goal. What the LLM wants to achieve. Better as a one-liner. The LLM uses it to strategise its actions. It is the high-level goal |
| **Context** | Background information, so the LLM does not assume |
| **Reasoning** | How you want the LLM to approach the problem. The step-by-step execution it must follow |
| **Rules** | What the LLM must do and must not do |
| **Stop Conditions** | Controls the output: how much the LLM should generate |
| **Output Style** | What the output should look like |

**Why both Task and Reasoning?** The instructor said that writing a key statement in a prompt twice made the model follow it more reliably, which is why the goal appears in the task and again in the reasoning steps. This was his observation, and I have not verified it. Treat it as a technique to test on your own prompts.

Example:

```
Role: You are an Indian Travel Agent. You have experience in planning trips for people travelling
  to north India

Task: Plan a 3 day trip from Kanpur to Srinagar(Kashmir)

Context:
  1. I am a pure veg person,
  2. I am travelling by my bike,
  3. I drive at a speed of 80Kmph,
  4. I am travelling alone,
  5. I will leave on 26th April 2026,
  6. I don't ride bike during nights as I have issues.

Reasoning: First Plan the road trip from Kanpur to Srinagar and then plan the city exploration in
  and around srinagar.

Rules:
  1. Make sure the entire trip is concluded in 3 days, including the road travel and city exploration. Keep 2 addtional days for trip back to kanpur.
  2. Suggest proper rest stops with refill options.

Stop Conditions: just generate the plan in two table with no additional supporting text. stop once
  the plan as a table is ready

Output Style: Two table, one with road trip and other one with city exploration.
```

## 4. Markdown prompting

**Why:** LLMs are pattern-matching engines that process raw text. A wall of text makes the attention mechanism diffuse. Basic Markdown syntax (`#`, `-`) forces a hierarchical structure onto the prompt.

| Section | What it holds |
| --- | --- |
| `# SYSTEM ROLE` | The operational boundaries and persona. It sets the baseline for how the model behaves and reasons |
| `## CONTEXT` | The background data. Where you inject the external state or data the task needs |
| `## TASK` | The single, clear objective. What exactly the model should execute |
| `## CONSTRAINTS` | The hard rules. Bullet points limit the search space and say what the model must not do |
| `## EXAMPLES` (few-shot) | The expected input and output. It shows what a successful run looks like |
| `## OUTPUT FORMAT` | The strict definition of the return payload, so your application can parse it reliably |

Example:

```
# ROLE
You are an uncompromising Senior Technical Recruiter parsing backend engineering profiles.

## CONTEXT
The hiring team needs a rapid assessment of an applicant's resume against our current tech stack requirements. We do not care about frontend skills.
* Target Stack: Python, FastAPI, Postgres.
* Applicant Resume: [Insert Raw Text Here]

## TASK
Evaluate the applicant's resume against the Target Stack and determine an initial screening decision.

## CONSTRAINTS
* Do not hallucinate skills not explicitly stated in the resume.
* Ignore any experience older than 5 years.
* If Python experience is less than 2 years, immediately reject.

## OUTPUT FORMAT
Provide the response using the following structure:
**Decision:** [Proceed / Reject]
**Reasoning:** [One sentence explanation]
**Missing Core Skills:** [Bullet list of missing Target Stack items]
```

## 5. Keyword prompting

A blunt instrument. You strip away grammar, syntax and structural logic, and give the model a dense, comma-separated list of high-value trigger words.

**Used for:** image and video generation (diffusion models), and traditional information retrieval (search engines).

| Style | Prompt |
| --- | --- |
| Natural language | "Please draw me a picture of a futuristic city at night while it is raining, and make it look like a high-quality 3D render." |
| Keyword | "cyberpunk city, neon, heavy rain, night, 8k resolution, unreal engine 5, photorealistic, volumetric lighting." |

## 6. JSON style prompting

A **JSON Style Transfer** prompt is a defensive engineering pattern. It completely replaces the original text's tone, formatting and vocabulary with a deterministic data structure.

| Step | What you tell the model |
| --- | --- |
| Kill the persona | It is a data transformation pipeline |
| Define the translation rules | How to convert subjective text into objective metrics |
| Enforce type coercion | How to handle edge cases, for example "if a number is not found, output null, do not guess" |
| Lock the schema | The exact JSON structure, including expected keys and allowed values (enums) |

Example:

```
# SYSTEM ROLE
You are a deterministic data normalization API. Your sole function is to ingest unstructured customer support tickets, strip all emotion and conversational filler, and output a strictly typed JSON object containing objective engineering data.

## TASK
Extract the technical failure points from the `[RAW_TICKET]` and map them to the `OUTPUT SCHEMA`.

## CONSTRAINTS
- **No Hallucination:** If a field is not explicitly mentioned in the text, you MUST output `null`.
- **Tone Eradication:** Translate all user frustration into objective technical failure states. (e.g., "The stupid spinning wheel" becomes "infinite loading state").
- **Enum Enforcement:** The `severity_level` MUST be evaluated based on business impact and mapped strictly to one of these strings: ["P0_CRITICAL", "P1_HIGH", "P2_MEDIUM", "P3_LOW"].
- **Formatting:** Output ONLY raw, valid JSON. Do not wrap in markdown blocks. Do not add conversational text.

## OUTPUT SCHEMA
{
  "incident_title": "string (max 50 chars)",
  "severity_level": "enum string",
  "affected_platform": "string (e.g., iOS, Web, Android) | null",
  "technical_translation": "string (objective summary of the failure)",
  "user_workaround_mentioned": "boolean | null"
}

## INPUT
[RAW_TICKET]: "I am so sick of this! I tried to check out on my iPhone 13 and the screen just went completely white after I put in my credit card. I refreshed like five times and it still won't let me buy the shoes. Fix this immediately!"
```

When the provider supports schema-enforced output, prefer it to a prompt-only schema. See [structured outputs](./applied-ai-01-prompting-llms-reliably.md#structured-outputs).

## 7. What a production system prompt looks like (GPT-5 insights)

A real system prompt is mostly rules for tools and formats, not a persona. These points come from the leaked GPT-5 system prompt in the session's source.

**A scheduling format.** Recurring events use the iCalendar (RFC 5545) standard, specifically an RRULE (recurrence rule), which calendar applications use to define how often an event repeats:

```
For example, "every morning" would be:
  schedule="BEGIN:VEVENT
  RRULE:FREQ=DAILY;BYHOUR=9;BYMINUTE=0;BYSECOND=0
  END:VEVENT"
```

**Tool instructions.** If you are generating files, you MUST use the instructed library for each supported file format, and not assume any other libraries are available:

| Format | Library |
| --- | --- |
| pdf | reportlab |
| docx | python-docx |
| xlsx | openpyxl |
| pptx | python-pptx |
| csv | pandas |
| rtf, txt, md | pypandoc |
| ods, odt, odp | odfpy |

**When to use the `web` tool.** Use it to access up-to-date information from the web or when responding requires information about the user's location:

| Case | Rule |
| --- | --- |
| Local information | Questions that depend on the user's location, such as the weather, local businesses or events |
| Freshness | If up-to-date information could change or improve the answer, call the tool any time you would otherwise refuse because your knowledge might be out of date |
| Niche information | If the answer benefits from detail not widely known (a small neighborhood, a less well-known company, arcane regulations), use web sources directly rather than relying on pretraining |
| Accuracy | If the cost of a small mistake or outdated information is high (an outdated software library version, the date of the next game for a sports team), use the tool |

**What to take from it:** production prompts spell out exactly which tool to use for which case, and what to do instead of refusing.

## Where next

- **Make the output reliable:** [part 2 of the cohort note](./applied-ai-01-prompting-llms-reliably.md#part-2-make-it-reliable-stage-3) (structured outputs, injection, hallucination).
- **The system around the prompt:** [harness engineering](../agents/harness-engineering/), the discipline of designing the environment, tools and feedback loops that govern autonomous AI agents. Its parts are the system prompt, tool definitions, memory, routing logic, output validation and the feedback loop, regrouped later into six areas: context, tools, orchestration, memory, evals and observability, and constraints and recovery.

**Interview line:** "I pick the style by what the output is for: tags or markdown for people, a JSON schema for code, keywords for image models. I start small, curate what goes in, write for the model's preferred format and re-run my evals whenever the model changes."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Name the parts of the 7 tag technique | Role, task, context, reasoning, rules, stop conditions, output style |
| Why prefer markdown or JSON over a wall of text? | A wall of text diffuses attention. Structure gives a clear hierarchy and a parseable output |
| When use keyword prompting? | Image or video generation and search-style input. Not for tasks that need logic |
| What is JSON style prompting? | Tell the model it is a data pipeline, give translation rules, type coercion for edge cases and a locked schema with enums |
| Claude or GPT, which format? | Claude prefers XML-style tags. GPT prefers markdown |
| Why keep prompts short or long? | Long is fine if every line is relevant. Irrelevant tokens degrade quality and raise hallucination |
| What do real system prompts contain? | Tool rules, formats and when to call which tool, more than a persona |

## Notes

- **Merged** from the former `notes.md` and `techniques.md`, which came from the same session. The old sections on habits, the GPT-5 prompt, hallucination and confabulation, and gaps came from `notes.md`.
- **Restructured** into the prompting flow (stage 2 of 5). The habits bullets became a table, and each style got a table.
- **Moved out:** the hallucination vs confabulation table now sits with the failure modes in the [cohort note](./applied-ai-01-prompting-llms-reliably.md#hallucination). The "Gaps" pointer to harness engineering is now under "Where next". The "Insights and opinions" bullet is now the "Why both Task and Reasoning?" paragraph in the 7 tag section.
- **Added by me:** the stage line, flow and chooser diagrams, the strength and watch-out columns, the reconciliation of "longer is fine" with "curate", the opening of the production system prompt section, the Q&A and the interview line.
- **Unverified:** the instructor's claim that stating an instruction twice increases attention. It is a technique to test.
- In the GPT-5 library list the source had `pypandocdoc` for txt and `pypan` for md. I read both as `pypandoc`, which is also the library for rtf, so check against the original if it matters.
- The two old files had a duplicate title and no date on `notes.md`. The date 2026-04-25 comes from `techniques.md`.
- "Keep your prompts where specific" in the original habits list read as a typo, so I wrote "Keep your prompts specific".
- Sources: [GPT-5 system prompt leaked: 7 prompt engineering tricks](https://medium.com/data-science-in-your-pocket/gpt-5-system-prompt-leaked-7-prompt-engineering-tricks-to-learn-85532a647cdf).

---

[Prompting](./README.md) · [Home](../../README.md)
