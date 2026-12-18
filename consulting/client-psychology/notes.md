# Client Psychology

**Source:** FDE Academy, Consultancy track, Week 2 (Client Psychology): live session transcript plus my own session notes

**Date:** 2026-04-29 | **Track:** Consultancy | **Session:** 02

Main points from the whole session, for client work and interviews. It holds the reasoning, worked examples and questions from the session, and my own take at the end.

## 1. Where the value is

- The instructor's view from consulting and running a startup: value sits **in the middle**, in the translation between where a problem is defined and where a solution is deployed.
- Translating needs trust and curiosity, not code. You can work with a technical team without writing syntax by asking use-case and edge-case questions in plain language. Example: "This is the schema. Who has access to the KYC data? What do we do in an audit?" Then ask how they will solve it.
- You trust the engineers on the answer and they trust you on the business side.

**The old flow and what LLMs changed**

- Classic flow: business head, then analyst, then PM writes a BRD and PRD, then sprint planning with engineering, then output.
- With LLMs that hand-off breaks, as the example below shows.

**Example: a junior underwriter AI agent (loan credit assessment memo)**

| Step | What happened |
| --- | --- |
| Plan | Feed a year of bank statements and five years of financials to an LLM and get a credit memo in 5 minutes instead of an hour. The goal was to give underwriters 80% of the work, not replace them |
| First break | Token cost. PDFs burn tokens, and the economics fail for a small loan |
| Second break | The team split the documents into chunks and summarised each. Cutting in the middle of a transaction made the model hallucinate fraud patterns or miss real ones |
| Third break | Asked for plain-English reasoning, the model commented on people's spending behaviour. That could not be shown to a customer and raised compliance and PII problems |
| What fixed it | The engineer and the underwriter sat in the same room. The underwriter said exactly what can be taken out of a bank statement deterministically and what the model must not do |

Lesson: a BRD and PRD passed along a chain missed these problems. Face-to-face translation found them.

**Interview line:** "The value of a forward deployed engineer is in translation. I sit between the business and the engineers, ask plain-language questions about use cases and constraints, and trust each side on what it knows."

## 2. What kind of person this is

- There are three roles: the best AI engineer, the best consultant and the best PM. The "unicorn" FDE who is the best at all three is a myth.
- Be **conversant in all three** and play to your strengths. Keep weaknesses above a hygiene level. If you cannot follow a conversation about deterministic scripts, LLMs or context caching, you cannot stay in the room.
- The right mix depends on where you start (an engineer who can scope and size work is closer to an AI architect). Roles are moving this way: LinkedIn moved to "builder PMs", and BCG has BCG X for AI work.
- Do not judge yourself against being the best at everything.
- **FDE is a mindset:** hold the business and the technical constraint in your head at the same time, in a live client conversation, and make good trade-off decisions in real time.

## 3. Treat a person like an API

Before you talk to anyone, answer five questions. They work like reading API documentation.

| Question | API equivalent |
| --- | --- |
| Who am I talking to? | The object schema |
| What do they speak? | The protocol |
| What do they mean when they speak? | The data dictionary |
| So how should I talk to them? | How to call it |
| What should I not say? | Error handling: what triggers anger or makes them stop cooperating |

## 4. The four personas

| Persona | Role | What you hear |
| --- | --- | --- |
| Champion | Fully aligned and already sold on the idea. Sees the project as their ticket to prove they transformed the department | Enthusiastic: "this is what I wanted" |
| Sponsor | Signs off and holds the budget (the cheque). Measured, diplomatic, political | Money questions and vague answers: "let's think about it" |
| Blocker (gatekeeper) | Sceptical, with reasons to stop it. Often compliance or security. Not in the kickoff | Talks like an expert: "we tried this before, it failed" |
| End user | Uses it daily and knows the edge cases. Adoption depends on them | Curiosity or worry: "how will this affect me?" |

**Rules for using the map**

- **Do not map personas to the org chart.** A VP who looks like your champion may have another agenda or be a blocker. Only the sponsor is usually obvious.
- The mapping is **many to many**. One person can hold two personas, and personas shift: an end user can become a blocker and back, a champion can turn into a blocker.
- Never treat the map as fixed. Trust built while someone was a champion helps when they block.
- Not everyone is in the kickoff, and gatekeepers are often left out. Three months in, the blocker raises a security or PII issue and you are back to zero. Talk to every one of them. The "rule of presence" means you show up and listen.
- A sponsor who says "let's think about it" often means a blocker has not been consulted. Ask the champion directly who the sponsor means.
- Someone who says "we want AI for everything" is usually an overwhelmed champion. Help them prioritise and make it real.
- Blockers make deployments robust. Some of the best deployments finish when the blocker is happy, because they stress-tested it.

**Emotions are data points.** Do not ignore them or handle them separately. People tell you what they feel and want, and those with power use it.

**Two fears drive people**

| Fear | Where it shows |
| --- | --- |
| Losing control | Blockers |
| Vulnerability (needing to look good, being exposed) | End users, and many others |

This is also why people want a consultant to "speak their language". Value that, but do not become a yes man.

## 5. Match style to the person

Two axes: **trust** and **agreement**. At the start of most projects, blockers and end users are low on trust. Work on trust first, and agreement follows.

| Persona | Style | How |
| --- | --- | --- |
| End user | Educational | Show how it makes their life better. They like to learn |
| Champion | Directive | Do not keep selling, they are sold. Ask them for access, data and political cover |
| Blocker | Collaborative | Do not try to educate or prove technical superiority. Validate the fear, ask "what do you need?", "does this solve your cases?", "what is left?" |
| Sponsor | Informative | Hours saved, ROI, money. Not RAG pipelines or accuracy numbers. They often delegate the rest to the champion |

**The trust and agreement matrix** (from the course slide, where the goal is consensus for the left column and action for the right)

| | Lower agreement | Higher agreement |
| --- | --- | --- |
| **Higher trust** | End user: educational, goal consensus. Never say "automation", say "augmentation" and show how the AI reasons | Champion: directive, goal action. Do not re-pitch. Ask for access, data and political cover |
| **Lower trust** | Blocker: collaborative, goal consensus. Validate the fear and co-design the guardrails, for example "What audit logs do you need?" | Sponsor: informative, goal action. Show ROI and skip the architecture, for example "4,000 hours per quarter, 3x ROI" |

I read the rows from the slide image, which showed the trust axis on the left and agreement along the bottom, and checked them against what was said.

**Building trust with a hostile team.** You have three advantages over a busy client team: time, focus and expertise or network. Use them on small things, such as a small spreadsheet tool that makes someone's day easier. It is a long game, and people do turn in about three months.

## 6. What, so what, now what

The message skeleton, asked of yourself before you send anything:

| Part | Meaning |
| --- | --- |
| What | What happened. The facts, with no spin and no interpretation |
| So what | Why it matters to this stakeholder. It changes by role, which is the matrix in action |
| Now what | The specific ask. Action or consensus, depending on the quadrant |

One update, four audiences. The **what** (the facts) is the same. The **so what** and **now what** change.

Example: a ticket triage agent reached 87% accuracy in week 1 of a pilot.

| Audience | So what | Now what |
| --- | --- | --- |
| Champion | On track for 95%, here is the baseline and the trajectory | Unlock the data set for the next step |
| Blocker | The other 13% goes through a human in the loop, nothing is falsely approved, nothing is left to hallucinate | Sit down for 30 minutes and improve it together |
| Sponsor | At this trajectory, full deployment saves about 4,000 hours per quarter and 3x ROI | Approve phase 2 |
| End user | Your queue dropped from 340 to 44 and senior analysts are still needed | Give feedback and time to improve it |

- Do not promise the sponsor 95%. Say what the savings are at the current trajectory and update when it improves. The champion forgives a miss, the sponsor holds you to it.
- Your brain chooses who, what and which style. The wording is the easy part.

**Three habits**

- **Lead with the so what, never the how.** Not "we built a transformer-based classification layer" but "this will cut support resolution time by 40%". Offer the how after.
- **Go in with a hypothesis you say can fail.** Not "tell me about your current process" but "our hypothesis is that 60 to 70% of your tickets are automatable". Enter with something falsifiable.
- **Close the loop.** Not "I will follow up on what we discussed". Before anyone leaves, settle: the decisions made, the owners named, the next steps with dates, and what happens if a step is missed.

## 7. Rules that came up

| Rule | Detail |
| --- | --- |
| Never be political with the client | Every organisation is political, so deal with it by influencing through the champion and sponsor, never directly. Good consultants make the champion do the hard thing |
| Do not judge the client | You are true to the problem and the solution. Everything else is a data point |
| Do not make their hard decisions | For choices such as which jobs to automate, present the situation, the options and your recommendation, then hand it to the client |
| Be honest | Trust and honesty go together, and people can tell. Also hold the client to a bar: if end users are afraid, relay it to the champion and let them solve it |
| Automation or augmentation | End users fear being automated out. Wording matters. "Junior underwriter" agent was chosen to reduce that fear. People are smart and will work it out, so decide early what the champion and sponsor will tell the team |
| Who counts as the end user | If automation shrinks a team of 12 to 6, your end user is the supervisor who manages the change. Be ruthless in scope, because emotional bandwidth is limited |
| Peer, not servant or boss | You are not a yes man and not their extra pair of hands. Set a peer relationship from the start, and call it out when it breaks. Projects fail even when everything is done well |
| Know your walk-away point | Without it a hard trade-off cannot be solved. With it you can decide what to accept |
| Do not fight every battle | If an end user confronts the champion about being replaced, stay silent. If a blocker attacks in a meeting, solve for the blocker now and talk to the champion afterwards |
| Control your own emotions | More important than reading others' |
| Nothing is decided in one conversation | It is a series of turns |
| Frameworks guide you | They do not give the answer. Practice makes them part of how you think |

**Cadence.** Not everything is an email to everyone. Rough rhythm: sponsor about monthly, champion several times a week, a full steering review every 45 days or so, agreed at kickoff. Kickoffs feel bureaucratic, but they bring people together and show they are heard.

**Sales and delivery.** The instructor keeps them separate: sales scopes, then delivery delivers, with a clean hand-off. Another way to handle sales pressure is a free three-week diagnostic that scopes the problem and the value before delivery starts.

## 8. The whole routine

Before writing or speaking:

1. **Role:** who is this?
2. **Fear:** what drives them?
3. **Matrix:** where are they on trust and agreement, and what style fits?
4. **What, so what, now what:** the impact for them.
5. **Send:** with the ask (action or consensus).
6. **Close the loop:** decisions, owners, dates.

Also from the session: emotions are data points, and never be political with the client.

## 9. Quick Q&A

| Question | Answer |
| --- | --- |
| How do you speak about tech to business people without too much jargon? | Use the five questions, then lead with the impact on them |
| What mix of business and technical skill? | Be conversant in all, play to your strengths, no fixed percentage |
| Why do people want consultants to say what they want to hear? | Fear of losing control and of looking bad. Value the alignment but avoid becoming a yes man |
| Can you map personas by job title? | No. Map by behaviour, and expect it to change |
| What if the champion is adamant on a worse approach? | They are turning into a blocker. Be collaborative and listen |
| What if your champion becomes a blocker because of internal issues? | Hold both sides to what was agreed, make trade-offs together, and call out when the peer relationship breaks |
| What if you are the blocker yourself? | There is no framework. Decide what matters to you, set a walk-away point and protect your own energy |
| What if the end user hides the real process out of fear? | The next session covers how to extract the problem |
| Should you tell the sponsor the future accuracy target? | No. Share the current trajectory and update it |
| Is client politics the same as your own company's politics? | No. With your own company you can act directly. With a client only through the champion and sponsor |

## 10. Reading list

- Perfect Consulting (the instructor could not recall the author; my earlier list said "Perfect consultancy")
- The Minto Pyramid Principle, Barbara Minto
- Bulletproof Problem Solving
- The McKinsey Way (called "popcorn": easy reading, light on method)
- Tip from the session: put a book PDF into NotebookLM and make a mind map instead of reading it all.

## Notes

- The session also had a short quiz and a breakout exercise. They are not in the transcript, so they are not covered.
- Left out: the opening conversation about weather and traffic, attendance, session logistics, the instructor's career story (kept only where it explains his view) and questions that were taken offline.
- Topics promised for later sessions: how to extract the real problem from stakeholders, project updates and communication style, scoping and project structure, giving feedback to clients, negotiation and your own company's politics.
- The earlier short notes and the resources list are merged into this file. "No what" in the earlier notes is read here as "now what". The trust and agreement slide is now a table, and the screenshot was removed.
- I could not confirm the exact title of the Perfect Consulting book.
- Captions are rough in places. I read "Vitud" as the instructor's startup, "CAM" as credit assessment memo and "FOIR" as fixed obligations to income ratio.

---

---

[Client Psychology](./README.md) · [Home](../../README.md)
