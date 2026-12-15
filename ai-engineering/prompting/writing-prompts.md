# Writing prompts

**Source:** FDE course, technical session 02

**Date:** 2026-04-25 | **Track:** Technical | **Session:** 02

How to write a prompt: habits to keep, the main prompt styles, and what a production system prompt looks like. For keeping prompts in files and versioning them, see [managing prompts](./managing-prompts.md).

## 1. Habits to remember

- Longer prompts are fine
- Build model specific prompts
  - Claude prefers XML
  - GPT prefers markdown
- Keep updating prompts when models update
- LLMs degrade when overwhelmed with irrelevant tokens
  - Curate
- Hallucinations increase with noise
- Start small
- Keep your prompts specific

## 2. 7 tag prompt engineering technique

- Role: The persona
- Task: The goal. What the LLM wants to achieve. Better to have task as one liner. Task will be used by the LLM to strategize its actions. it is the high level goal
- Context: Provide background information for LLM to reason so that the LLM does not assume
- Reasoning: How we want the LLM to approach the problem. It is the step by step execution which the LLM needs to follow.
- Rules: what we want the LLM to do and what we want the LLM to not do.
- Stop Conditions: control the output from the LLM. control how much the LLM should generate
- Output Style: How we want the output to look like

- Example:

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

## 3. Markdown Prompting Technique

- Why
  - LLMs are pattern-matching engines; they process raw text. If you feed them a wall of text, their attention mechanism diffuses. If you use basic Markdown syntax (#, -, ), you force a hierarchical semantic structure onto the prompt.

- Components
  - `# SYSTEM ROLE`: Defines the operational boundaries and persona. This establishes the baseline weights for how the model should behave and reason
  - `## CONTEXT`: The background data. This is where you inject the necessary external state or data payload required to execute the task
  - `## TASK`: The single, clear objective. What exactly is the model supposed to execute?
  - `## CONSTRAINTS`: The hard rules. Using bullet points here limits the search space and dictates what the model must not do
  - `## EXAMPLES` (Few-Shot): The expected input/output contract. This proves to the model what a successful execution looks like
  - `## OUTPUT FORMAT`: The strict definition of the return payload, locking down the structure so your application can parse it reliably.

- Example:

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

## 4. Keyword Prompting

- Keyword Prompting is a blunt instrument. It is the practice of stripping away grammar, syntax, and structural logic entirely, and instead bombarding the AI with a dense, comma-separated list of high-value trigger words
- Usage:
  - Image & Video Generation (Diffusion models)
  - Traditional Information Retrieval (Search Engines)
- Example:
  - Natural Language Prompt: "Please draw me a picture of a futuristic city at night while it is raining, and make it look like a high-quality 3D render."
  - Keyword Prompt: "cyberpunk city, neon, heavy rain, night, 8k resolution, unreal engine 5, photorealistic, volumetric lighting."

## 5. JSON Style prompting

- What:
  - A JSON Style Transfer prompt is a defensive engineering pattern
  - It completely replaces the original text's tone, formatting, and vocabulary with a deterministic data structure
- How:
  - Kill the Persona: Explicitly instruct the model that it is a data transformation pipeline
  - Define the Translation Rules: Give it strict rules on how to convert subjective text into objective metrics
  - Enforce Type Coercion: Explicitly tell the model how to handle edge cases (e.g., "If a number is not found, output null, do not guess")
  - Lock the Schema: Provide the exact JSON structure, including expected keys and allowed values (Enums).
- Example:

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

## 6. What a production system prompt looks like (GPT-5 insights)

- A piece of formatting based on the iCalendar (RFC 5545) specification. Specifically, an RRULE (Recurrence Rule), which calendar applications use to define how often an event repeats.

```
For example, "every morning" would be:
  schedule="BEGIN:VEVENT
  RRULE:FREQ=DAILY;BYHOUR=9;BYMINUTE=0;BYSECOND=0
  END:VEVENT"
```

- Tool instructions: if you are generating files, you MUST use the instructed library for each supported file format, and do not assume any other libraries are available:

| Format | Library |
| --- | --- |
| pdf | reportlab |
| docx | python-docx |
| xlsx | openpyxl |
| pptx | python-pptx |
| csv | pandas |
| rtf, txt, md | pypandoc |
| ods, odt, odp | odfpy |

- Use the `web` tool to access up-to-date information from the web or when responding to the user requires information about their location:
  - **Local information:** questions that depend on the user's location, such as the weather, local businesses or events.
  - **Freshness:** if up-to-date information could change or improve the answer, call the `web` tool any time you would otherwise refuse because your knowledge might be out of date.
  - **Niche information:** if the answer benefits from detail not widely known (a small neighborhood, a less well-known company, arcane regulations), use web sources directly rather than relying on the distilled knowledge from pretraining.
  - **Accuracy:** if the cost of a small mistake or outdated information is high (an outdated software library version, the date of the next game for a sports team), use the `web` tool.

## 7. Insights and opinions

- Why do we need Task and Reasoning
  - Writing a particular statement in a prompt 2 times increased the attention mechanism of the LLM to follow the instructions properly

## 8. Hallucination and confabulation

| Hallucination | Confabulation |
| --- | --- |
| Fabrication | Plausible but incorrect |

## 9. Gaps

- Learn more about [harness engineering](../agents/harness-engineering/): the discipline of designing the environment, tools and feedback loops that govern autonomous AI agents. Its parts are the system prompt, tool definitions, memory, routing logic, output validation and the feedback loop.

## Notes

- Merged from the former `notes.md` and `techniques.md`, which came from the same session. Sections 1, 6, 8 and 9 came from `notes.md`.
- In the GPT-5 library list the source had `pypandocdoc` for txt and `pypan` for md. I read both as `pypandoc`, which is also the library for rtf, so check against the original if it matters.
- The two old files had a duplicate title and no date on `notes.md`. The date 2026-04-25 comes from `techniques.md`.
- "Keep your prompts where specific" in the original habits list read as a typo, so I wrote "Keep your prompts specific".
- Sources: [GPT-5 system prompt leaked: 7 prompt engineering tricks](https://medium.com/data-science-in-your-pocket/gpt-5-system-prompt-leaked-7-prompt-engineering-tricks-to-learn-85532a647cdf).

---

[Prompting](./README.md) · [Home](../../README.md)
