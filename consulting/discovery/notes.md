# Discovery and Problem Definition (SPIN)

**Source:** FDE course, consultancy session (Week 3, instructor Gaurav Srivastava)
**Track:** Consultancy | **Session:** Week 3, follows [Client psychology](../client-psychology/notes.md)

Last session was about people. This one is about discovery: turning a vague "build us a chatbot" into a defined problem before any PRD, architecture or code. The next session turns this into the RAPID framework, which is the client-shareable document.

The session ran as a role play. The instructor played each stakeholder and volunteers played the FDE.

---

## How to run discovery (the method)

The Mera Store scenario below is only the worked example. This is the method, in order. Each step points to the section that shows it in action.

```mermaid
flowchart TD
    A[Vague mandate from the first sponsor] --> B[1. Get the mandate and the hints]
    B --> C[2. Draft a PPS map in your head]
    C --> D[3. Pick four primaries]
    D --> E[4. Get introduced, talk to each]
    E --> F[5. Run SPIN conversations]
    F --> G[6. Fill the problem definition sheet]
    G --> H{Gaps or untested guesses?}
    H -->|yes| E
    H -->|no| I[Discovery done, move to RAPID]
```

### Step by step

| Step | What you do | Details |
| --- | --- | --- |
| 1. First meeting | Meet whoever called you in (usually the CEO). Say little about tech. Note the words they repeat (the "hints"), the metric they worry about, and their deadline | Section 6, Arjun. Goal: the big picture, the implication and need, rapport, an introduction to the sponsor |
| 2. Draft the map | Before more meetings, sketch People, Process, System: who touches the work, the workflow as trigger, task, decision, handoff, and what systems and failure modes exist. It will be mostly blank. That is fine | Section 4 |
| 3. Pick four primaries | One each of sponsor, champion, blocker, user. Mark everyone else adjacent | Section 2 |
| 4. Get introduced | Ask "can you connect me to Priya?" instead of sending your own invite. Ask each person "who else should I talk to?" | Section 5, last rules |
| 5. Run the conversations | Open with situation questions, listen, mirror emotion, let the problem come out, then let them say the implication and the need | Sections 5 and 6 |
| 6. Fill the sheet | After each conversation write what you learned into the problem definition sheet. Mark guesses as hypotheses | Section 7 |
| 7. Test and loop | Take a guess from one person to another ("Priya says NPS, does Rahul feel it?"). Go back to people with "here is what I heard" | Section 5, close each call |
| 8. Stop | Stop when all sheet fields are filled and tested, not when the calendar says so. If late, escalate, do not start building | Section 3 |

### What to do in each conversation

1. **Before:** know their role, what they likely care about (see client psychology), and what you want from them (map, problem, metric, or introduction).
2. **Open:** acknowledge their time and pressure. Do not pitch, and do not use technical words.
3. **Situation:** "Walk me through what happens today." Ask what triggered this, what changed, who else is involved.
4. **Problem:** follow the pain they mention. "What happened then?" Repeat their own words back.
5. **Implication:** only when they have named the problem, ask what it costs in numbers (NPS, tickets, hours, money).
6. **Need payoff:** "What would good look like?" Capture the success metric in their words.
7. **Close:** "I am speaking to others and will come back." Ask who else to see. Write the notes the same day.

### What to listen for

- Hints that repeat (a metric, a fear, a past failure).
- Names that are dropped (a blocker, an earlier vendor, a person to see next).
- Workarounds off the system (the phone call to the supplier).
- Numbers: volume, time, cost. Get them from the user, cross-check with the champion.
- Emotion: it is data, mirror it.

### Common mistakes

| Mistake | Fix |
| --- | --- |
| Starting with your solution or tech vocabulary | Hold it until discovery is done |
| Treating the person who called you in as the sponsor | Check who has time and budget to fight for you |
| Jumping to implication | Situation, then problem, then let them say it |
| Chasing the villain (Kabir) | Log the constraint, do not do their politics |
| Skipping the user | The real process lives with the user |
| Starting to build while discovery is open | Escalate and finish the sheet first |

---

## 1. The scenario used all session

| Item | Detail |
| --- | --- |
| Company | Mera Store, D2C retail, 400 employees, growing fast |
| Trigger | New logistics supplier brought in to cut shipping cost; the supplier's tracking API fails; support tickets up 34% |
| Mandate | CEO read an AI report, wants a support chatbot live in 6 weeks |
| Pressure | Diwali is 11 weeks away and will spike volume |
| Numbers dropped later | Orders went from 40,000 to 1.1 lakh a month; NPS fell from 41 to 34; 1 NPS point is about 90 lakh revenue a month; "where is my order" (WISMO) is about 60% of tickets |

### The 10 stakeholders

| Person | Role | What matters to them |
| --- | --- | --- |
| Arjun | CEO | Read the AI report, wants the mandate done, brand and NPS, "AI transformation" story |
| Kabir Rao | Supply chain head | Switched the supplier to save cost, the tracking API broke |
| Priya Sharma | VP Customer Experience | Owns support P&L, fixed budget, three metrics: NPS, CSAT, cost per ticket |
| Sneha Verma | Head of HR | Seasonal warehouse hiring drive |
| Vikram Singh | Head of IT and Security | Not invited to the kickoff, auditing cloud after a phishing scare |
| Neha Gupta | Head of e-commerce platform | Owns the Shopify storefront, page speed, click-through |
| Rahul Desai | Support team lead | Runs the daily team, agents quitting, reports metrics daily |
| Ananya Patel | Senior L1 agent | Handles the calls, knows the real workflow |
| Tarun Bajaj | Pop-up stores and in-person returns | Returns up due to supplier quality |
| Meera Menon | Chief legal counsel | Reviews third party contracts, busy with a trademark dispute |

---

## 2. Step 1: pick four primaries

Map **one primary** for each of the four roles. The reason is to protect your time: within two days of a project starting, 20 people will want to be involved, and you cannot talk to all of them with the same intensity.

| Role | Answer | Why |
| --- | --- | --- |
| Sponsor | **Priya** | Holds the budget, delegated the problem, gets the credit if it works, will fight the blocker for you |
| Champion | **Rahul** | The problem hurts him most, he holds the team and the metrics, he will go "gaga" when it is solved |
| Blocker | **Vikram** | IT and security, left out of the kickoff, audit under way, prior vendor trouble hinted at |
| User | **Ananya** | Closest to the work, knows the real process |

### The traps and secondary people

| Person | Why not primary | How to treat them |
| --- | --- | --- |
| **Arjun** (CEO) | Sponsor-adjacent. Already delegated, will not give daily time | Manage him through Priya, make Priya look good. Use him for the big picture, the implication and need, and to open the door to Priya |
| **Kabir** | Did the damage and moved on. Deployment happens in the support team | Trap. Everyone will blame him, but a chatbot is not deployed with him. Chasing him becomes politics |
| **Neha** | Final deployment dependency, not a design-phase person | Get the sponsor and champion to get it done with her later. Take a quick sense of her only |
| **Tarun** | Little overlap. If anything, scope creep (offline, VR) | Keep informed |
| **Sneha** | Becomes relevant only if the chatbot misses Diwali and hiring is needed | Periphery |
| **Meera** (legal) | Biggest trap for now. Matters later at contract | Do not fight her today, the sponsor manages that |

**Interview line:** "Four primaries: sponsor who fights for it and looks good, champion in pain, blocker who can stop it, user who knows the work. Everyone else is adjacent and gets managed through them."

### Champion vs sponsor (Q&A)

A learner argued Arjun is the champion because he pushes AI and can argue for more time. The instructor's definition:
- **Sponsor (and sponsor-adjacent):** timelines, money, metrics, fights the board and the blocker.
- **Champion:** owns the problem, the pain you are solving, the person who is happiest when it works.

Names matter less than the mindset. In a small company the CEO may be the sponsor. In a large one the budget is split and the department head who owns it is the sponsor. Ask whether that person has time to fight battles for you.

---

## 3. Why discovery matters

- Without a defined problem, about **80%** of projects fail or come back to bite you.
- Anything in the world (PRD, BRD, RAPID, sprint plan) starts **after** discovery.
- At BCG: "50% of the case is decided in the first two weeks, when you scope."
- A week spent on scoping is worth more than four weeks of correcting later.
- If you are running late defining the problem, **escalate immediately**. Do not start any sprint before the problem is defined.
- Never take a client's BRD at face value. Roughly 95% of the time they live the problem but cannot define it. Push back and make a virtue of it.

### The barge story (why)

A steel plant near Mumbai had delays because material came by barge and tides limited when barges could enter. The instructor's team built a tide and inventory optimisation model for a month. Then the barge staff said a tool already existed, but it needed real-time barge tracking via walkie-talkies. The plant lost 15 walkie-talkies in a year, procurement stopped issuing them, and the tool died. The fix was to get walkie-talkies back (a 40,000 dollar approval).

Lessons:
- The cheap answer was known to people on the ground. Nobody asked the right question.
- Value is getting the budget passed and convincing procurement, not the clever model.
- The expensive part was that the "hero initiative" collapsed a month in, while three other initiatives were already in deployment. Discovery and deployment are sequential for a reason.
- If it goes bad, you manage expectations and damage control (covered in a later session).

---

## 4. The discovery map: People, Process, System (PPS)

Before you define the problem, map where it could be. Keep all three in mind. Your own bias is the trap: the instructor ignored the system, engineers tend to talk only about the system.

| Layer | What to find out | Chatbot example |
| --- | --- | --- |
| **Process** | Map the workflow as trigger, task, decision, handoff | Trigger: customer asks where an order is. Task: agent looks it up. Decision: what to tell them. Handoff: resolved, or escalated |
| **People** | Who does each step, who owns the P&L, whose job changes, who is missing or badly trained | Agents, Rahul, Priya |
| **System** | Tech stack, constraints, failure modes | Supplier tracking API drops at peak, dashboard shows "in transit" or nothing |

Also ask: where does the data move, what are the workarounds, where does the handover break, where is judgment applied.

---

## 5. SPIN: how to get people to talk

Trust is the currency (last session). SPIN gives the order of questions. It is **a map, not a script**: real conversations jump around.

| Letter | Question type | Notes |
| --- | --- | --- |
| **S** Situation | Facts, baseline: what is happening, how do you do it today | Start here. People love to talk. Show real curiosity. Listen. Do not camp here (gossip, politics) and steer back to your PPS map |
| **P** Problem | What is breaking, what hurts | Comes from the **champion and user**. The sponsor only gives the metric view |
| **I** Implication | What happens if it continues, what does it cost | **Always a quantified business metric.** Latency of 2 seconds means nothing, cost per ticket and NPS do |
| **N** Need payoff | If it were fixed, what does it look like, what does success mean | Emotional and goal cues. Tells you how to position the project |

Rules from the session:
- **People must say implication and need themselves.** If you jump in with "so you are losing X", it falls flat and they close down.
- Do not lead. Ask "what happened, then what?" Do not say "I know the problem".
- Translate technical gains back to business metrics the sponsor cares about.
- The sponsor is two levels from the problem. What they call "the problem" is usually the implication or need.
- Process and system rarely come from the sponsor or CEO. They come from people on the ground.
- The first conversations (CEO, sponsor) are for opening the map of people. Ask "who else should I talk to?" and ask for the introduction rather than sending your own invite.
- Close each conversation with "I am talking to others, I will come back to you if I need more." You will go back several times.

---

## 6. The role plays, one persona at a time

### Arjun (CEO): big picture, end of the sales cycle

What went wrong: an FDE started with "we built a RAG pipeline". Arjun only cares that the company is seen as an AI leader and drops hints about reports and the market.
- Do not use technical vocabulary ("RAG pipeline") with any of these stakeholders until discovery is over. They lose interest.
- Arjun will probe your background and want gossip about past clients. Redirect professionally: "every company has its own culture, we maintain client confidentiality, we adapt to each client." Do not badmouth anyone.
- Hints to catch: NPS repeated again and again, and CAC to LTV. Poor NPS means fewer repeat purchases and the economics fail. NPS (Net Promoter Score) is a survey measure of how many people say good things about you.
- What you want from him: the overall space, the implication and need, rapport and credibility, and **an introduction to Priya**.
- A good implication question: what does one point of NPS cost you? (He may not know, Priya will.)
- His real need: this is the start of his AI transformation journey and his promise to the board. Note it, but do not dive in, that creates scope creep ("while you are at it, do supply chain too").
- Do not treat him as having multiple personalities. Pick the persona and use it.

### Priya (VP CX): sponsor

- Opens with doubt: two vendors already failed (one claimed 94% accuracy, but only for English). She is under pressure.
- She **drops the blocker**: "something happened with Vikram" when asked about the earlier contract. Catch that.
- Her metrics are the language of your proposal: **NPS (41 to 34), CSAT, cost per ticket**. Success: NPS back to about 41, cost per ticket down 30%. She does not care about latency or RAG.
- She fears hallucination (a bot giving random advice, viral on Twitter).
- A learner started selling ("we did the same for another client") and got a scope creep request: "do returns and exchanges too". Be less salesy below the CEO. Your credibility comes from understanding her problem and using her vocabulary.
- If you do not know a term (NPS, CSAT), **do not ask her**, note it and look it up later. Asking costs credibility.
- Do not ask questions you already know the answer to just to feel smart.
- Ask "who else" beyond the person she names.

### Rahul (support lead): champion

- Opens with an emotional rant: star agent quit, sick leaves, no time.
- Mistake in the role play: no acknowledgement, jumped straight to analytical questions. He would chase you away.
- **Emotions are data. Mirror them.** "Your best agent left yesterday? What happened?" Let them vent for about 5 minutes, then catch the nuggets.
- Mirroring works because it gets him to give the real problem: WISMO is 60% of queries, the supplier API drops, agents cannot answer, they say "we will get back to you", NPS drops, agents repeat work and burn out.
- If you jump to an implication question before mirroring, he will never answer.
- He will blame Kabir. Of course he does. Do not get pulled into it.
- You will get the most emotional cues from the champion and the user.

### Ananya (L1 agent): user

- Opens low status: "I am just an agent, I have SLAs, why talk to me?"
- First, **validate her**: she is the expert, everything depends on her adopting it. Tone is conciliatory and educational. How you do it depends on your style (a canteen chat can work). No fixed framework.
- Best process map comes from the user. Ask: "what do you do when a call comes?"
- The hidden nugget: when the dashboard is blank, she calls the supplier on the phone and calls the customer back. This **off-system workflow** exists nowhere in data or dashboard, and Rahul does not know it. Rahul measured "2 minutes became 4". Ananya knows it is a whole unknown workflow.
- If you put an LLM on top without that, it will hallucinate answers the agent used to find by phone.
- Do not ask her about NPS or CSAT. Ask about steps, time, numbers. Her exact numbers are your baseline, triangulate with the champion.
- Fear: AI replaces me ("another company fired all agents"). Position the bot as handling repeat questions and leaving her the complex ones.

### Vikram (IT and security): blocker

Not role played in this session (time ran out). Covered next time, per the instructor.

---

## 7. The output: Problem Definition Sheet

All SPIN conversations feed one internal artifact. Discovery is not over until you can fill it.

| Field | Chatbot example |
| --- | --- |
| **Decision makers** | Priya (sponsor). Vikram (blocker, can stop it) |
| **Success criteria** | NPS back to about 41, cost per ticket down 30%, live before Diwali, no extra headcount ask |
| **Forces on decision makers** | Priya: fixed budget, vendors that failed, fear of hallucination |
| **Boundaries and constraints** | Only WISMO (tracking) queries, not returns and exchanges. Bilingual (Hindi and English) gap in the earlier vendor |
| **Timeframe** | 6 weeks, Diwali in 11 weeks |
| **Accuracy needed** | Needs a guardrail, since about 20% of cases need the supplier phone call that exists nowhere in the data |

Rules:
- It is **internal**. Do not give it to the client as is ("Priya is driven by fear of vendor failure" is not for her eyes). The client-shareable version comes next session as **RAPID** (responsibilities, accountability, dependencies).
- It is iterative. You will not fill it in one conversation. Some days the sponsor is travelling and you talk to Rahul first. Hypotheses get tested across conversations.
- Everything after it (PRD, BRD, RAPID, sprint) rests on it.

### Scoping with a supplier dependency (Q&A)

WISMO is 60% of queries, but the failing supplier is maybe 10% of orders. Scope: the bot solves WISMO for the other suppliers, and for the failing supplier it depends on Kabir's team fixing the API. Log it as a **constraint and dependency** to be written into the contract. Do **not** start solving the supplier's API. The supplier is not your client, and that would be a different scope. This is how you contract the outcome: "for these suppliers, these query types, we will do X, for this one, we will not".

---

## 8. Quick Q&A

| Question | Answer |
| --- | --- |
| Do I need to be done before starting delivery? | Yes. Do not start before the problem definition is complete. Escalate if late |
| What if the client hands you a ready BRD? | Never take it at face value. Push back and reframe |
| What is the day one priority? | Define the problem. Trust is built by asking the right questions and letting them co-create the answer |
| What if one person holds several roles? | Keep the same guidance (blocker, collaborative, champion, directive). Real life is not linear, treat it as guidelines |
| Is this the sales process? | No. This is post-sales. Arjun's conversation is the tail of sales. Proposals and SOWs are a separate session |
| Do I need domain knowledge first? | Not much. Pick up the language on the job. Ask friendly users, not the primary client. Experience comes from apprenticeship, shadowing a manager on discovery sessions |
| Where to read cases? | Consulting case books and case interview prep (Victor Cheng) |

---

## 9. Reading list from the session

- Flawless Consulting (Peter Block), recommended for the consultant mindset
- Bulletproof Problem Solving (Chapter 2: the problem definition sheet)
- Victor Cheng, case interview books and videos (practice scoping)
- The Pyramid Principle (one of the three books from last session)

---

## 10. Closing a discovery call (30-minute template)

1. Set the agenda.
2. Situation, then problem questions.
3. Spend time on implication and need payoff.
4. Close the loop: what happens next, who else to see.

Homework: another case study with personas, done in pairs, to practise the persona calls and fill in a problem definition sheet.

---

## Notes

- The transcript is machine generated and has Hindi-English mixing. Names were partly garbled, so they were reconstructed from the scenario (Kabir Rao, Priya Sharma, Rahul Desai, Ananya Patel, Vikram Singh, Neha Gupta). "Pyramid" book and "Flawless Consulting" were inferred from the chat and spoken titles.
- The slide table (Arjun to Meera, sponsor/champion/blocker/user assignments) was read out, not shown, so the rationale column is a reconstruction of what was said.
- The instructor said "the problem will be told by champion and user" and "implication comes from your map". The one-line definitions above compress those statements.
- Left out: breakout room logistics, poll mechanics, LMS and recording chatter, the instructor's personal advice on career, patience and the AI consulting start-up he is building (kept only the point that FDE roles are splitting into BD/PM, data, and agent engineering).
- Added beyond the source: the Interview line in section 2 and the Quick Q&A phrasing. The "How to run discovery" section at the top is my synthesis of the session, ordered as a playbook. The step order, the per-conversation checklist and the mistakes table are my arrangement of what the instructor said, not his slide.

---

[Discovery and Problem Definition](./README.md) · [Home](../../README.md)
