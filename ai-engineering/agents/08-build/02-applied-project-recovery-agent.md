# Applied project: a travel recovery agent built with PRD.md and architecture.md

**Source:** Applied AI build session, 2025-09-10 (quiz revision, design method, then a live build)

How to build an agent project with an AI coding agent without losing control. The running example is a recovery agent for a fictional travel API (called Travesky here, spelled differently in the transcript): when a booking is cancelled, the agent contacts the employee and helps rebook. The lesson is the method, not the travel domain.

**You are here:** stage 8 of 8 in the [agents flow](../README.md#the-flow), project 2 of 2. Previous: [the sales assistant agent](./01-applied-project-sales-agent.md).
```mermaid
flowchart LR
    A[Business PRD and high and low level design] --> B[PRD.md for the coding agent]
    B --> C[architecture.md]
    C --> D[Phase 1: tools]
    D --> E[Phase 2: LLM and tool loop]
    E --> F[Phase 3: real integrations]
    E -.update both files.-> B
    E -.update both files.-> C
```

## 1. Two mindsets

| When | Treat the coding agent as | Why |
| --- | --- | --- |
| Designing the PRD or architecture | A solutions architect: brainstorm hard with it | You want ideas and challenge |
| Writing code | A junior developer: tell it your format and give examples | Otherwise you lose control of the design |

Do not call it vibe coding. Call it AI-assisted coding: you design, it types. Do not ask for a whole application in one prompt. Ask for one feature (one phase) at a time.

## 2. PRD.md for an AI coding agent

The PRD is the source of truth for what to build. It differs from a business PRD: it is written to instruct an agent.

| Step | What goes in | Who writes it |
| --- | --- | --- |
| 1. Customer problem | The challenge you remove | You |
| 2. System boundary | Which existing system you use and how (through its API only), and what you must not touch (its database, internal tables, rebuilding existing features) | You |
| 3. User workflows | Plain-language journeys: an employee cancels, an airline cancels, an employee asks to cancel. Include what the user may say | **You, not the AI.** AI writes absurd ones |
| 4. Required capabilities | Table: workflow need, capability, tool. For an AI system the capabilities are tools. For normal software they are features | The AI derives them from your workflows plus the API documentation |
| 5. Deterministic vs agentic | List each behaviour. Checking for a new cancellation or fetching bookings is deterministic (code does it). Interpreting "day after tomorrow" or "the second option" is agentic (the model does it). Give many examples | You and the AI |
| 6. Scope and non-goals | What is in and out (no hotels, payments, refunds, expenses) | You |
| 7. Delivery phases | Phase 1 API to tools, phase 2 tools to recovery assistant, phase 3 to production (Slack, Gmail) | You, using the high and low level design |
| 8. Definition of done | Per phase and for the product. Example: phase 1 is done when search returns real flights and get flight returns one authoritative flight | You |

### What changes and what stays fixed

| Section | Behaviour over time |
| --- | --- |
| Customer problem, system boundary | Fixed |
| Workflows, scope and non-goals | Fixed within a release, change with a release |
| Capabilities (tools) | Can change, for example you split one tool in two after seeing needless model calls |
| Deterministic vs agentic | Changes whenever you add a workflow (a student spotted the link between steps 3 and 5) |
| Phases, definition of done | Change as phases are planned. Point to the current phase |

**Versioning:** use Git only. Do not keep PRD-v1, PRD-v2 files, because the agent may read the old one and waste tokens. For large systems split the PRD into a folder with an index, so the agent reads only the part it needs. A small AI microservice does not need that.

## 3. architecture.md

Needs a high level and a low level design first (components come from the low level one). The instructor's file had about 12 parts for AI systems. The ones discussed:

| Part | Content |
| --- | --- |
| Scope | What this document covers |
| Design rules | See below |
| System boundary | Agent calls a client class, which calls the API, which calls the system. Add a diagram |
| Component responsibilities | One job per component. A new component (the LLM and tool loop) is added here |
| Tool boundary | A tool stays thin: validate input, call the client, return |
| Capability registry | Every capability: purpose, the client function it uses, expected output, failure behaviour, verification |
| Workflow registry | Map each PRD workflow to the tools it calls |
| Architecture status | What is built and what is not |
| State and data contracts | Matters later, with stateful graph agents |
| Simulation and integration boundaries | What is faked now and what replaces it later |
| Safety and failures, testing | Brief here, taught in a later session |

### The design rules

1. **Simulate production before wiring production.** Make 5 to 10 sample cancellation events instead of connecting to the live event service. The same applies to any feature that receives input from a bigger system.
2. **Build capabilities independently, with an abstraction layer.** One client class calls the API (one request method, login, search, get). Tools only import and call it. If an endpoint is renamed you change one file.
3. **Add the LLM only after the tools work.** Test tools in a notebook first.
4. **Build workflows from the PRD.**
5. **Replace simulated boundaries one at a time**, not all at once. Employee message becomes Slack, calendar context becomes the calendar, cancellation input becomes the real event feed.

### architecture_essentials.md and agents.md

- `agents.md` (or `claude.md` for Claude) acts like a system prompt for the coding agent: how to use the PRD, the architecture and the examples.
- `architecture_essentials.md` is a short version with the guardrails and boundary rules. Use the full architecture when building a feature the first time, and the essentials when editing it later, to save tokens. Not everyone in the industry does this; it is the instructor's habit.
- `examples/` holds code you want copied in your style (tool chain, abstraction layer), with an `index.md`. Old tutorial code works as an example.

## 4. The build, phase by phase

1. **Phase 1:** tools exist. Tested in a notebook, then moved into the project.
2. **Phase 2:** update the PRD (phase 2 text, definition of done, current phase pointer), the architecture (tool loop component, capability registry entry, testing note), and the examples. Then prompt the agent in a few lines: implement phase 2 with LLM and tool calling, use only the defined tools, make it chat from a sample cancellation event.
3. **Result in the demo:** the agent greeted the employee, asked if they still needed travel, found flights for tomorrow, and asked to confirm before booking (a booking was blocked because the demo session was not signed in).
4. **Defects seen:** it asked for the route and date even though it knew them. This is fixed through the files, not by hand patching.

**Definition of done for phase 2 (as discussed):** the agent uses the tools to get details and compare flights, holds a conversation, and books a new flight only after the customer confirms.

## 5. Changing frameworks

Moving from LangChain to another framework is not trivial. Add an abstraction layer and an example of it (generate it with AI, put it in `examples/abstraction`, update the index), then tell the agent to copy that. Spec-driven kits with fixed templates do not allow this flexibility, but they are fine if you accept the templates.

## Next

This is the last stage. Go back to the [agents flow](../README.md#the-flow) to review, or use the check-yourself list there.

## Quick Q&A

| Question | Answer |
| --- | --- |
| Why does Pydantic matter for tools? | It validates the arguments the model produces before the tool runs |
| PRD vs architecture? | PRD says what to build. Architecture says how it is organised |
| Who writes the workflows? | You. AI derives tools from them |
| Why simulate events first? | Wiring the live service first makes the project fail, and you cannot repeat tests |
| Why an abstraction layer? | An endpoint change then touches one file, not every tool |
| Why not version the PRD files? | The agent may read old versions and burn tokens. Use Git |
| Why smaller phases? | A weaker agent needs them. Small phases are safer for any agent |

## Notes

**Corrected:** none. The instructor's quiz answers (tools validate inputs with Pydantic, invoking a tool directly runs it yourself, one feature at a time) match the earlier notes.

**Added by me:** the "what changes and what stays fixed" table is arranged from the class discussion, and the Quick Q&A.

**Not verified:** the exact count of 12 architecture parts (the list shown is the parts named), and the spec-kit comparison, which is the instructor's opinion.

**Left out:** API keys, the instructor's hosted setup details, and the bulk of the live prompts.

**Gap:** testing was deliberately left for a later session, so there is no test strategy here.

---

[Agents](../README.md) · [Home](../../../README.md) · [Tree](../../learning-tree.md)
