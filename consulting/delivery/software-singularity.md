# The software singularity: when building is faster than planning

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

If agents write most of the code, what does a client pay an FDE for? Boris Cherny, who leads Claude Code at Anthropic, answers it plainly: the hard part is now saying what to build, the high-level design, and how to check the assumptions. That is the FDE job description, and it is how I want to present my portfolio projects: lead with the problem I defined and the evidence it works, not the lines of code. It also matches what I see at Accenture, where the slow parts of a ServiceNow automation are access, sign-offs and cross-team coordination, not the Python. And it gives me first-hand numbers on how a team that builds with agents plans its work, which I can use in interviews about delivery.

**Source:** [We are entering the software singularity](https://borischerny.com/ai/2026/12/21/software-singularity.html), Boris Cherny's blog, 21 December 2026. Text read in full (the essay has no section headings); its chart and other images could not be viewed, only their captions. It is an opinion essay by someone who builds an AI coding product. Picked for the daily AI engineering reading list, 26 December 2026.

**Read first:** [project delivery in the agentic era](./notes.md) (proof is the scarce thing), [discovery and problem definition](../discovery/notes.md), [Claude Code as a harness](../../ai-engineering/agents/07-harness/02-claude-code.md)

*Question this note answers: when agents write nearly all the code, what changes about how a team plans and delivers software, and what stays hard?*

## The idea in one paragraph

Each era of software cut the **friction** between what a person wants and a machine doing it: machine code and assembly (1948 to 1957), high-level languages (1957 to 2024), and prompting AI (2024 on). High-level languages cut friction by about ten times, which widened access and raised demand for programmers. Prompting cut it by another ten times and it is still falling. Cherny calls the result the **software singularity**: the point where software is faster to build than to plan. It is narrower than the classic singularity (Good, Vinge, Kurzweil): it doesn't need machines smarter than people.

## The numbers he gives

| Claim | Figure |
| --- | --- |
| Length of task a model can finish (in skilled human time) | About 50 minutes in March 2025; about 30 to 40 hours now |
| Share of Anthropic's merged code written by Claude | Low single digits at Claude Code's launch (Feb 2025), over 80% about 15 months later, nearly 100% now |
| Cherny's own handwritten code | None in over a year |
| Google's share of new AI-written code | Tripled to about three quarters in about 18 months |
| Other companies cited | Spotify, Shopify, Airbnb (60%), GM, Coinbase (over 95%) |
| Output of one Anthropic product engineer | What 10 to 100 engineers did a couple of years ago, with fewer shipped defects |
| Big projects | Hundreds of engineers for years becomes a handful for a few months (a Rust API migration); multi-year projects are "vanishingly rare" |

These are the author's figures and I haven't checked them against other sources.

## How the Claude Code team works now

| Practice | What it looks like |
| --- | --- |
| Roadmaps shrank, then went | Six-month roadmaps took 4 to 6 months, then 2 to 3, then one; they stopped long-term roadmapping |
| Goal plus shared approach | Set a goal, agree on the approach, let people and sub-teams choose how |
| Hunt bottlenecks | Design, coding, permission prompts, code review, merging, security review, one after another. Infrastructure is code, so the model speeds up delivery as well as building |
| Large ownership | One or two engineers own what used to take dozens, with little bureaucracy |
| Built with itself | Claude Code and its release tooling are built with Claude |

**A failure that passed every check:** in March Cherny shipped a bug that made Claude forgetful for two weeks. It passed all human and automated checks. In a replay, Opus 4.6 missed it; Opus 4.7, released ten weeks later, caught it. His fix for the process: treat each failure as a test case, find the cause, and automate the check so it can't come back. That is the same move as [postmortems as evals](../../ai-engineering/evals/postmortems-as-evals.md).

## What is hard now

- **Saying what to build:** the product problem, the high-level system design and how to verify assumptions. Once those are clear, Claude does the execution.
- **Work that still moves slowly:** large infrastructure projects, changes that need many teams to coordinate, and work that depends on non-engineering functions or company processes.
- **Steering:** keeping the model's code correct and coherent still takes real human effort, which he expects better models to reduce.

He closes: the limit is no longer the code but our ability to imagine what to build next.

## What this means for an FDE

My reading, not the essay's:

1. Client time goes into discovery and the definition of done. If building is faster than planning, a vague problem statement is now the most expensive mistake.
2. Plan in short cycles with a goal and an agreed approach, not a six-month Gantt chart. Say so when a client asks for a long roadmap.
3. Expect the slow parts to be the ones the essay names: access, other teams, approvals, security review. Put them first in the [delivery sheet](./notes.md).
4. Every bug that gets past review becomes an automated check, so the proof grows with the project.
5. In a portfolio or interview, show the problem definition, the verification and the evidence, because "I wrote the code" no longer signals much.

**Interview line:** "With agents writing most of the code, the scarce work is defining the problem, the design and how we'll check it. I plan in short goal-and-approach cycles, go after the non-code bottlenecks like access and approvals first, and turn every escaped bug into an automated check."

## Interview question

*A client says: "If AI writes the code, why do we need you on site for three months?" How do you answer?*

Answer outline: the code is the fast part; the slow and risky parts are defining what to build with the people who know the work, getting access and approvals, deciding how we'll prove it works, and changing how the team operates; I'll keep cycles short so they see working software early; each cycle ends with evidence against an agreed definition of done; the three months buy a system they can trust and run, not lines of code.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is the software singularity? | The point where software is faster to build than to plan |
| What are the three eras? | Machine code and assembly, high-level languages, prompting AI |
| How much of Anthropic's merged code does Claude write? | Nearly 100%, per the author |
| What happened to the Claude Code team's roadmaps? | They shrank from six months to one and were then dropped |
| What is the hard part now? | Defining what to build, the design and how to verify assumptions |
| What still moves slowly? | Big infrastructure, cross-team changes, work tied to non-engineering processes |
| What did he do after the forgetful-Claude bug? | Treated it as a test case and automated the check |

## Sources

- [We are entering the software singularity](https://borischerny.com/ai/2026/12/21/software-singularity.html), Boris Cherny, 21 December 2026. Numbers, practices and the bug story are from the essay. The "What this means for an FDE" section, the interview line and question are my own.

---

[Delivery](./README.md) · [Home](../../README.md)
