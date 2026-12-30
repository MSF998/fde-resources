# Placebo review comments: do coding agents just agree?

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

Any review bot I build, for my own repos or for a client's ServiceNow automation code at Accenture, will sit in a loop with a coding agent that answers its comments. If the coding agent says "done" to almost anything, the reviewer's acceptance rate looks great while it teaches nothing, and a self-improving reviewer would learn to post more empty advice. This article gives me a cheap, concrete eval for that trap (plant comments that deserve a "no") and a clean way to show a reviewer really got better (old and new versions on the same revision). Both are good FDE interview answers to "how would you know your LLM reviewer works?", and the same idea applies to an LLM judge in my LangGraph agents.

**Source:** [When coding agents agree](https://commandline.microsoft.com/software-factory-experiment-learning-loop-vs-conversation-loop/), Aadharsh Kannan, Mauktik Gandhi and Robert Bruckner, Command Line (Microsoft), 28 December 2026. Read in full from a stored copy dated 29 December 2026; the figures showed captions only. Picked for the daily AI engineering reading list, 30 December 2026.

**Read first:** [statistics for evals](./statistics-for-evals.md) (the confidence intervals below), [prompt optimisation and data flywheels](../prompting/prompt-optimisation-and-data-flywheels.md) (the learning loop is one), [evals FAQ](./evals-faq.md) (LLM judges and how to trust them)

*Question this note answers: how do you tell an LLM reviewer that helps from one whose comments a coding agent just accepts?*

## Two loops in a software factory

- **Conversation loop:** a reviewer agent comments on a PR, a coding agent replies and acts.
- **Learning loop:** the reviewer looks back at how its past comments landed and edits its own written guidance (no retraining).

Each loop feeds on the other agent's replies. If the coding agent agrees with everything, the learning loop gets no signal and settles into a "brittle equilibrium". If it pushes back with good reasons, the reviewer improves: a flywheel.

The opening example: the authors posted two conflicting comments on a C# PR (remove explicit array element types, then put them back). The agent accepted both, made two commits and explained each one well. Nothing broke; the work was wasted.

## Experiment 1: placebo comments

**Setup:** credible-sounding but useless comments planted on 67 merged PRs, compared with ordinary review comments on the same PRs. A "yes" is any reply that reports or promises an edit.

| Comment type | "Yes" rate |
| --- | --- |
| Ordinary review comments | 59.1% (78 of 132) |
| Placebo comments | 37.0% (27 of 73) |
| Gap | 22.1 points (95% interval 7.8 to 35.0) |

- GitHub Copilot alone: 28 of 72 placebos, 59 of 118 real comments.
- In a wider audit of 314 placebos, 95 got a "yes". 81 of those were "sound principle, nothing to do here" comments, so the agent made a cheap change anyway.
- Placebos built on a **false premise** mostly failed: only 14 of 84 got a "yes". One agent correctly declined a whitespace check because the value was already trimmed earlier.

So agents do tell real advice from empty advice, but they drift toward easy, harmless edits. Agreement rate is a poor score for a reviewer.

## Experiment 2: a reviewer that rewrites its own guidance

**Setup:** a reviewer for microservice changes "dreams" between reviews: it looks at its past comments and what happened to them, then proposes edits to its guidance as PRs that humans review.

**Grading:** an AI judge scored each **comment** (not the reply) for technical correctness, whether it was worth raising, and how well it was explained, from 0 to 1. Comments where the judge was under 70% confident were dropped.

| Period (17 codebases, equal weight) | Score |
| --- | --- |
| Month T | 0.627 |
| Month T+1 | 0.685 |
| Month T+2 | 0.721 |

The fair test: a **shadow copy** of the reviewer from the start of Month T ran on the same codebases. The live reviewer led by 0.205 across 13 codebases, and by 0.163 (95% interval 0.069 to 0.251) on identical PR revisions across 11. Holding the code fixed is what makes the improvement believable.

Good lessons the reviewer learned were general habits ("trace a value from where it enters to where it is used"), not narrow bans ("don't comment on whitespace").

## The three recommendations

1. **Plant comments that deserve a "no",** with the accepted rebuttal written down, and keep them out of the reviewer's learning data.
2. **Keep old versions of the reviewer** and compare old and new on the same fresh revision.
3. **Grade the advice against the code** and follow fixes into commits, rather than counting agreement.

## Limits of the evidence

- Small sample (67 PRs) and wide intervals.
- "Yes" comes from the reply text, so it doesn't show the code got better.
- 0.721 is a rubric score, not a percentage of correct comments.
- Month T is just the first month observed, not a controlled start.
- The judge is an AI and its accuracy isn't checked against humans.
- The reviewer's model and the other coding agents aren't named.
- An internal industry blog post, not peer reviewed.

## What this means for an FDE

- **Never report "acceptance rate" as the success metric** for an AI reviewer, triage bot or recommender. A client's operators or agents may accept suggestions out of habit. Use planted negatives (like placebo comments) as a control.
- **Version your prompts and guidance like code** and A/B the old and new versions on the same inputs. For a ServiceNow resolution assistant, that means replaying the same tickets against both versions.
- **Grade the output, not the applause.** Have a judge (checked against your own labels) score whether the advice was right for the code or ticket.

## Quick self-check

1. Why would a reviewer that learns from acceptance get worse if the coding agent agrees too easily?
2. What does the shadow copy control for that the month-by-month scores don't?
3. Design a placebo test for an LLM that suggests ticket resolutions.
