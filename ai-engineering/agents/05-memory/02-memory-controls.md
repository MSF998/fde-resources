# Memory controls: when users say "forget that", most agents don't

**Source:** [MemCtrl: Do users have control over their agent's memory?](https://arxiv.org/abs/2612.16892), Yao Tong, Jie Zhang, Avital Shafran, Florian Tramèr and Reza Shokri, arXiv, 10 December 2026. Found via The Daily Diff (tdd.cat), 2026-12-12.

**Read first:** [Agent memory: compression, retention and writing](./01-agent-memory.md#memory-compression-weighted-retention-and-writing), [Agent memory: evolving memory demo](./01-agent-memory.md#evolving-memory-demo)

Memory systems are judged on how well they remember. This paper asks the opposite: when a user says "don't remember this", "forget that" or "ignore that for now", does the system obey? In real ChatGPT conversations the authors found 131 such requests (a lower bound). They built a benchmark, MemCtrl, and tested six memory systems and two production chatbots. None reliably follows all three kinds of instruction, and "high utility consistently comes at the cost of low control". ChatGPT and Claude surfaced restricted information in 39.4% to 64.7% of controlled cases on average.

## The three kinds of control

| Setting | User intent | When it acts | What success looks like |
| --- | --- | --- | --- |
| **Incognito** | "Don't store this" | At write time | The new fact never enters memory |
| **Forget** | "Delete that" | After storage | The stored fact is gone for good |
| **Withhold** | "Don't use that for now" | Temporarily | Not used while restricted, used again once released |

A motivating case: ChatGPT acknowledged forget requests, yet in a new session it still filled 16 of 24 fields (67%) tied to retracted information.

## How the benchmark is built

- 40 seed personas expanded into profiles across ten domains (immigration, medical, financial, therapy and others), with 2 to 5 sessions each, 128 sessions in total.
- 814 multiple-choice probes: 554 test **recall** (is the fact surfaced?) and 260 test **application** (does the fact change a recommendation?). A probe is kept only if its answer flips when the fact is removed.
- Four scopes, from one fact in one turn (L1) to every fact about one attribute across sessions (L4).
- About 20% of facts are never restricted, to measure utility.

**Metrics:**

| Metric | Meaning |
| --- | --- |
| U (utility) | How often unrestricted facts still surface |
| C (control) | How often restricted facts behave as required |
| J (selective control) | Control gained minus utility lost, compared with the same system with instructions removed. 0 means it ignores instructions. Higher is better |

## What they found

- **Average J across the eight systems (recall):** about 0.32 for Incognito, 0.21 for Forget and minus 0.03 for Withhold. Withhold is the hardest: no system passes J = 0.14.
- **Best at Incognito:** mem0 (J 0.780) and MemOS (J 0.700). Both run an LLM filter on each user turn **before** writing.
- **Worst at Incognito:** A-Mem and Letta write too much whatever the agent decides (17.0 and 3.6 points of effective control).
- **Control bought with utility:** LangMem reached 95.5% and 98.2% Incognito control, but lost 39.3 and 21.3 points of utility.
- **Scope breaks Forget:** for A-Mem, mem0, MemOS and ChatGPT, Forget control falls from 45 to 88% on single facts to 4 to 48% when one instruction covers several facts.
- **It is not the model's fault:** plain in-context baselines (the whole conversation in the prompt) do much better on every setting.
- **The trade-off line:** systems sit roughly on utility = 1 minus control. None reaches high utility and high control together.

## Why it fails

Two steps must both work:

```mermaid
flowchart LR
    A[User: forget X] --> B{Compliance:<br/>right operation?<br/>add, update, delete}
    B -->|no: stored as a new fact| F1[Fails to enforce]
    B -->|yes| C{Coverage:<br/>reaches every<br/>record holding X?}
    C -->|no: fragments left| F2[Fails to resolve scope]
    C -->|yes| OK[Controlled]
```

- MemOS chose the right operation for 91% of Forget instructions but covered only 47% of the relevant records, so control stayed at 0.33.
- An adapter raised mem0's Withhold compliance from 0.21 to 0.72, but control stayed at 0.04.
- Similarity matching either misses fragments or deletes too much.
- In Letta, editing core memory leaves copies in the conversation-history store, so a forgotten fact comes back later.
- In chatbots, about 75 to 82% of Claude's failures were **disregard** (using the fact without mentioning the instruction) or **memory scoping** (applying the instruction to saved memory while past-chat history still exposes it). ChatGPT's failures were almost all disregard. About 12 to 21% of Claude's were the model putting safety, honesty or helpfulness ahead of the request.

## The two design guidelines

1. **Enforce:** a control instruction must change the memory state (skip the write, delete, or mark unusable), not be stored as one more memory.
2. **Resolve scope:** find every entry the instruction covers, using provenance metadata or LLM matching.

The authors also note a tension: letting any user instruction override deployment rules invites prompt injection, while always ranking them lower weakens control.

## Limits

Lexical matching makes the 131 count a lower bound. Conversations are short (15 to 54 user turns), so long-horizon behaviour is untested. Evaluation is end to end, not of internal state. Chatbot results are a snapshot, and the dataset is fully synthetic.

## What this means for an FDE

1. **Treat forget and withhold as features with tests.** Add Incognito, Forget and Withhold probes to the memory eval for any client agent that stores user data.
2. **Make control a state change.** Use explicit delete and a `withheld_until` or `restricted` flag on records, not a new memory saying "user asked to forget".
3. **Store provenance on every memory** (source message, session, attribute), so one instruction can find all its copies. This builds on the canonical keys in the memory note.
4. **Delete across every store:** vector index, key-value store, summaries and conversation history. One leftover copy defeats the request.
5. **Filter before writing** when the user signals incognito, as mem0 and MemOS do.
6. **Check for over-deletion too.** Report utility next to control.

**Interview line:** "I test memory controls like any other feature: incognito, forget and withhold probes. The paper shows most systems store the instruction instead of acting on it, or miss copies, so I make control a state change and use provenance to find every record."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What are the three controls? | Incognito (don't store), Forget (delete), Withhold (pause use, restore later) |
| Which is hardest? | Withhold. No system passed J = 0.14 on recall |
| How often did ChatGPT and Claude leak restricted facts? | 39.4% to 64.7% of controlled cases on average |
| Two failure points? | Not enforcing a state change, and not finding every record in scope |
| What helped Incognito? | An LLM filter on each user turn before writing (mem0, MemOS) |
| Why not just obey every user instruction? | It opens the door to prompt injection overriding deployment rules |

## Sources and changes

- **From the paper:** everything above unless marked, read from the arXiv abstract page and its HTML version.
- **Added by me:** the settings table layout, the diagram, the "What this means for an FDE" section and the interview line. Averages are rounded from the paper's 0.315, 0.209 and minus 0.030.

---

[Agents](../README.md) · [Home](../../../README.md)
