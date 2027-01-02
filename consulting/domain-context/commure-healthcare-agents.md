# How Commure deploys AI agents in healthcare

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

Healthcare is the domain I chose for FDE work, and this is a first-hand account from the CTO of a company that already runs agents inside US hospitals and practices. It shows where agents earn money in healthcare today: not the scribe, but the billing back office (appeals, payer portals, claims). It also describes Commure's forward deployed engineers in the words I want to use about myself: someone who works with a hospital leader who wants AI results, solves that hospital's problem, and turns the fix into a product feature. The billing work maps closely to what I already do at Accenture: a ServiceNow ticket that gets triaged, worked and closed is the same shape as a denied claim that gets checked, appealed and paid. That gives me a clean story for interviews: "I've built agents for a back-office queue with human sign-off; healthcare revenue cycle is another queue."

**Source:** [How AI Agents are Transforming Healthcare | Dhruv Parthasarathy, Commure](https://latent.space/p/how-ai-agents-are-transforming-healthcare-dhruv-parthasarathy-commure/), Latent Space, hosted by Basil Chatha, 30 December 2026, an 87-minute podcast with a written article. **Only partly loaded:** the article text, show notes and timestamps loaded in full, but the transcript on the page stops partway, around the 58-minute mark (the page itself marks it as cut for length). Later topics (agent against agent, Summa Health, Epic, buying cycles, engineering) come from the article text only. This is a company founder describing his own product, so the numbers are his claims, not audited figures. Picked for the daily AI engineering reading list, 2 January 2027.

**Read first:** [US healthcare for AI builders](./us-healthcare.md) (payers, providers, coding and money), [verticals and horizontals](./verticals-and-horizontals.md), [project delivery in the agentic era](../delivery/notes.md). Useful beside it: [making agents robust: human in the loop](../../ai-engineering/agents/04-keep-it-alive/01-making-agents-robust.md#human-in-the-loop-hitl), [healthcare ontologies](../../ai-engineering/ontologies/healthcare-ontologies.md).

*Question this note answers: where do AI agents actually work in a US healthcare business today, where does a human still sign, and what does an FDE do there?*

## Who is talking

- **Dhruv Parthasarathy**, cofounder and CTO of Commure. He started Athelas about ten years ago with an FDA-cleared home blood-count device (image classification on a blood smear).
- Athelas started billing for its own device, found billing was unreliable across the industry, and grew into billing for whole practices, then intake, charting and its own electronic health record (EHR).
- Athelas merged with Commure in October 2023. Athelas served independent practices (up to about 200 providers); Commure served large systems. The show notes cite a May 2026 round at a $7B valuation, led by General Catalyst, which also owns Summa Health in Ohio, a Commure customer for scribing and some coding.

## The problem, in the guest's words

| Problem | What he says |
| --- | --- |
| Underpayment | A payer agrees to pay $20 for a service and pays $15; the practice has to notice |
| First-pass rate | Well-run practices get 80 to 90% of claims accepted first time, so 10 to 20% come back |
| "Asymmetric warfare" | A denial costs the insurer little and the practice a lot of staff time to fight |
| Rates | Medicare's fee schedule is the anchor; private payers often pay about 1.1 to 1.3 times that |
| Coding | A high-complexity visit pays about 1.5 times a medium one, and the doctor must sign off the final codes |
| Prior authorisation | One large payer alone can have thousands of policy variations |
| Fewer independent practices | About 60% of doctors were independent in 2012, 42% by 2024; paperwork and hiring billers are part of why |

## Where agents work, and where a human signs

| Step in the patient journey | What the AI does | Human role |
| --- | --- | --- |
| Intake | Voice agents answer calls; AI reads faxed referrals. Calling back fast wins the patient | Staff handle what the agent can't |
| Coverage | Checks active insurance, whether the plan is accepted, whether prior auth is needed; collects balances up front | |
| Pre-visit | Pulls prior notes, labs and the intake call into a brief for the doctor | Doctor reads it |
| Visit note | Ambient AI listens and drafts the note | **Doctor signs the note** |
| Coding | AI suggests billing codes | **Doctor approves the codes** |
| Appeals | About 70% of appeals are written and sent by agents | |
| Payer portals | About 90% of claim-status checks are done by agents | |

- **Agent against agent:** insurers now run agents too. His view is that the provider's edge is running around the clock. Some payer contracts ban bot calls and can be cancelled if a bot is detected, so each practice must weigh that risk.
- **Get the claim right first:** he argues the money is in submitting a clean claim at the start, not in automating follow-up calls. Phone automation is low leverage because the person on the line is far from the decision.
- **Staff are moved, not cut:** large systems have mostly changed hiring; some billers moved to the front desk or patient growth.

## Strategy points

- **He wouldn't start a scribe company now.** Scribes are a mature category and EHR vendors ship their own; you need a broader platform.
- **Hospitals are buying** AI call centres, referral management, ambient scribing and AI billing. CEOs ask their billing teams why output hasn't gone up.
- **The EHR question:** he expects hospitals to want one system for everything, which puts anyone building on top of Epic on a path to compete with it. He wants part of the roughly half of the market not on Epic.

## The FDE part

- Commure has used forward deployed engineers for at least three years. He compares the role to Palantir's.
- The FDE works with hospital leaders who want AI results but don't know what to buy.
- **What he hires for:** an engineer who can take one hospital's solution and generalise it into a product feature, not one who builds a custom fix per client.
- **How they build:** a prototype often takes a day. Because AI makes good and bad decisions both go faster, the team now spends more time on product and technical design before building.
- Roles have blurred; frontend engineers work across the stack.

## What the page doesn't give

No model names, architecture, eval methods or metrics, and no review process beyond the doctor signing codes and notes. The 70% and 90% figures have no stated denominator or error rate.

## What this means for an FDE

- **Lead a healthcare pitch with the revenue cycle, not the scribe.** Appeals, claim status and clean claims are queue work with money attached, which is where my ticket-resolution experience transfers.
- **Design the sign-off in from day one.** A doctor must approve codes and notes; put that approval step and its audit trail in the architecture, the same way a ServiceNow change needs an approver.
- **Measure what he didn't publish:** first-pass acceptance rate, appeal win rate, days a claim sits unpaid, and the agent's error rate on appeals it sent alone.
- **Check the payer contract before automating calls.** A bot ban is a business risk, not a technical one; raise it in discovery.
- **Generalise on purpose.** For each fix at one client, write down which part is the client's and which part is the product. That is the skill he says he hires for, and a good interview story.

## Quick self-check

1. Why does he say the money is in the clean first claim rather than the follow-up call?
2. Which two steps in his flow always end with a doctor's approval, and why can't an agent skip them?
3. How would you check his claim that agents write 70% of appeals, if you were the hospital's FDE?
4. Map the stages of a denied claim to the stages of a ServiceNow incident. What carries over from your work, and what is new?
5. What does "turn one hospital's fix into a product" mean in practice, and how would you show it in a portfolio project?

---

[Domain context](./README.md) · [Home](../../README.md)
