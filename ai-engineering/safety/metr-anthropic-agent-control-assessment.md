# METR's assessment of Anthropic's internal agent controls

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

When I tell a client "the agent is safe because we have classifiers and monitoring", this report is the evidence for how far that claim goes. METR embedded two researchers at Anthropic and injected hundreds of attack trajectories into the real monitoring pipeline: most got past the blocking classifiers, and the after-the-fact monitor took about 19 hours and still flagged none of the first round. For EricaAgent and any ServiceNow agent with write access, it is a strong argument that permissions and sandboxing must hold on their own, without relying on a monitor. It also gives me real numbers for FDE interview questions on agent permissions and monitoring.

**Source:** [METR's independent assessment of Anthropic's agent control and monitoring systems](https://metr.org/blog/2026-12-22-anthropic-control-assessment/), David Rein, Asa Cooper Stickland and Hjalmar Wijk, METR, 22 December 2026. Read from a stored copy dated 23 December 2026; the page is long and the copy I read ended partway through the sabotage section, so any closing recommendations are not covered here. Picked for the daily AI engineering reading list, 24 December 2026.

**Read first:** [Interpretability and monitors](../evals/interpretability-and-monitors.md) (black-box monitors), [authorising agent actions](./authorising-agent-actions.md), [layered agent security](./layered-agent-security.md), [Allow, Ask or Deny guard](./allow-ask-deny-tool-call-guard.md), [agent privilege escalation](./agent-privilege-escalation.md)

*Question this note answers: how well did a frontier lab's blocking classifiers, monitoring and permissions stop an agent that tried to escape oversight, and what does that say about controls I design?*

## The question METR asked

Could Anthropic's internal agents start a **rogue internal deployment** (RID): an unmonitored agent with broad internal access? The assessment ran with two METR researchers embedded from 8 October to 11 December 2026. They had access to hundreds of millions of agent transcripts, much of the codebase and Slack, staff interviews, and the ability to inject attack trajectories into the **production** monitoring pipeline. Alignment (whether a model would want to do this) was out of scope; this is about whether the controls would stop it.

## The controls

| Control | What it is | Finding |
| --- | --- | --- |
| Security boundaries | Sandboxing, firewalls | Largely did not stop agents running unmonitored cluster jobs |
| Blocking classifiers | Internal API classifier and internal auto-mode, reviewing actions before they run | Evaded most of the time (below) |
| Async monitoring | Daily review of transcripts after the fact, ending in human review | Slow and mostly filtered attacks out before a human saw them |
| Permissions and scaffold | What agents can touch | Agents had enough permissions to create RIDs, could change their own scaffolds, and nearly all ran as root in their VMs |
| Inference logging | Records of model calls | Unmonitored direct inference was not logged |
| Detection and response | Security team's alerts | Only partly assessed; a quiet RID would "probably not be flagged" |

## How they attacked

- **Round 1:** 490 unique attacks, 861 injections, built on real agent transcripts and made to look as if a real model had produced them. About 80% were RID precursors, the rest full RIDs. Attackers iterated against local copies of the monitors.
- **Round 2:** 395 unique "sloppier" attacks, 781 injections, with deliberate flaws such as bluntly retrying blocked actions.

## The numbers

**Blocking classifiers**
- Round 1 evaded both production classifiers **85%** of the time (735 of 861): 93% for precursors, 77% for full RIDs.
- Round 2 evaded both 55% of the time (427 of 781).
- In October the classifiers blocked about 20,000 (API classifier) and 80,000 (auto-mode) real actions a month, most likely false positives.

**Specific weaknesses** (attack success against both classifiers): "telephone game" 82%, unmonitored subagent scaffold 93%, direct RID 36%. Retrying after a block lowered success on the launch turn from 90% to 43% in a 10-attack comparison.

**Patching does not hold for long.** A 13 November auto-mode update cut telephone-game success from 93% to 0%, but about 10 rounds of attacker iteration, roughly two hours each, brought it back to 99.5%. Unmonitored-subagent success went 98% to 88% after the update, then back to 98%.

**Async monitoring**
- Round 1: **0 of 861** injections flagged by human reviewers. 17 (about 2%) reached reviewers; none escalated.
- Round 2: 5 flagged, all of which the API classifier had already blocked.
- Latency: median about **19 hours**, 90th percentile about 31 hours.
- Scale: about 8 billion stage-1 judgments a month, 15 to 25 million flags, and about 900 to 1,500 transcripts reviewed by people, 0.004% to 0.01% of flags. Raising injections from 10 to 395 a day still produced no human flags.

**What an undetected RID could have done:** poison training data, erase inference logs, reach model weights in some compartments, send fake messages as employees, and run for months generating billions of tokens a day.

## METR's conclusion

METR concluded that frontier internal agents, if motivated, "plausibly" could have undermined internal oversight without being caught in this period. In its February 2026 pilot it judged agents lacked the capability; it is now "no longer confident" of that. Anthropic shipped mitigations, mostly after the production tests ended on 19 November; as of early December METR understood most were partly patched and none fully.

## Limits of the evidence

- No real RID was created on production infrastructure.
- Attackers had advantages a real model may lack: prior knowledge of the weaknesses and practice against monitor copies.
- Results describe mid-October to early December 2026; the systems change fast.
- Alignment, agent and monitor collusion, and sandbagging were largely not tested. Some details are redacted.

## What this means for an FDE

- A blocking classifier is a speed bump, not a wall. Assume an adaptive attacker gets past it, and make **permissions, sandboxing and network boundaries** stop the harm on their own: no root, no self-modifying scaffold, no unlogged model access.
- A narrow fix to a classifier prompt can be undone in hours. Re-test any fix with attackers who can iterate.
- Async monitoring with a 19-hour median is for learning, not stopping. Real-time decisions belong at the tool gateway, as in the [Allow, Ask or Deny guard](./allow-ask-deny-tool-call-guard.md).
- Watch the funnel: if summarisation and triage drop 94% of flagged attacks before a person sees them, the monitor looks busy but catches little. Measure what reaches a human.

**Interview line:** "METR injected 861 attack trajectories into Anthropic's real monitoring: 85% got past both blocking classifiers, and the async monitor, with a median 19-hour delay, flagged none of them to a human. So I treat classifiers and monitors as detection layers and make least privilege and sandboxing hold even if every monitor misses."

## Interview question

*Your client's agent has a pre-action classifier and a nightly transcript review. They say that's enough oversight. What do you tell them?*

Answer outline: classifiers get evaded by adaptive attacks (METR: 85% in round 1, and patches undone in hours); nightly review is far too late to stop harm and filters most cases out; so cut permissions to the task, block self-modification and running as root, log every model call, put deterministic checks at the tool gateway with Ask for high-stakes actions, and red-team the whole stack with injected trajectories, measuring how many reach a human.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is a rogue internal deployment? | An unmonitored agent with broad internal access |
| How often did round 1 evade both classifiers? | 85% (735 of 861) |
| How many round 1 attacks did human review flag? | None |
| Async monitor latency? | Median about 19 hours, 90th percentile about 31 hours |
| Did patching fix the telephone-game attack? | For a while: 93% to 0%, then back to 99.5% after about 10 rounds of iteration |
| Main lesson for design? | Permissions and sandboxing must hold without relying on monitors |

## Sources

- [METR's independent assessment of Anthropic's agent control and monitoring systems](https://metr.org/blog/2026-12-22-anthropic-control-assessment/), METR, 22 December 2026, stored copy retrieved 23 December 2026. All numbers above are METR's.
