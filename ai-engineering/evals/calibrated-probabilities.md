# Calibrated probabilities: when "90% sure" should mean right 9 times in 10

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Needed for:** [System One models and Jev](../foundations/system-one-models-jev.md)

**Read first:** [Classifier metrics](./classifier-metrics.md), [Statistics for evals](./statistics-for-evals.md), [Tokens, IDs and decoding](../foundations/tokens-ids-and-decoding.md#decoding-how-the-next-token-is-picked)

*Question this note answers: what does it mean for a model's probability to be calibrated, how do I measure it, and how do I use it to decide when code acts alone and when a human reviews?*

## The idea

A model is **calibrated** when its stated probability matches how often it is right. Take every answer it gave with probability around 0.8: about 80% of them should be correct. Calibration is a property of many predictions together, never a promise about one answer.

Calibration and accuracy are different things:

| Model | Accuracy | Calibrated? | What goes wrong |
| --- | --- | --- | --- |
| Says 0.95 on everything, right 70% of the time | 70% | No, overconfident | You cannot tell its good answers from its bad ones |
| Says 0.7 on everything, right 70% of the time | 70% | Yes, but useless for routing | Every answer looks the same |
| Says 0.95 on easy cases (right 94%) and 0.55 on hard ones (right 52%) | Mixed | Yes | Nothing: you auto-act on the first group and review the second |

The third model is what you want. Good calibration plus spread-out probabilities is what lets a threshold separate safe cases from risky ones.

## Why chat LLMs are often badly calibrated

- A pretrained model's next-token probabilities are often reasonably calibrated. The GPT-4 technical report showed the pretrained model was well calibrated on a multiple-choice benchmark and that post-training (RLHF) made it noticeably worse.
- A confidence the model *writes in text* ("I am 95% sure") is generated like any other words. It is not read from the model's probabilities, so treat it as a style, not a measurement.
- Structured outputs (JSON mode, tool calling) fix the **format** of the answer, not its calibration. You get a valid enum value with no trustworthy number attached.
- Modern deep networks in general tend to be overconfident (Guo et al., 2017), which is why post-hoc fixes such as **temperature scaling** exist.

## How to measure it

Measure on a labelled set, like any eval. The [classifier metrics](./classifier-metrics.md) note covers whether the answer is right; these measure whether the probability is honest.

- **Reliability diagram:** put predictions into bins by stated probability (0.5 to 0.6, 0.6 to 0.7, and so on). For each bin, plot average stated probability against actual accuracy. A calibrated model sits on the diagonal. Points below the diagonal mean overconfidence.
- **Expected calibration error (ECE):** the weighted average gap between confidence and accuracy across bins. ECE = sum over bins of (bin size / total) x |accuracy - average confidence|. Lower is better. It depends on how you bin, so always report the bins.
- **Brier score:** the mean of (p - y)^2, where p is the predicted probability of "yes" and y is 1 or 0. It rewards being both right and honest. 0 is perfect; always saying 0.5 scores 0.25.

You need enough cases per bin for the numbers to mean anything. With 30 cases in a bin, accuracy has an interval of roughly plus or minus 15 points (see [statistics for evals](./statistics-for-evals.md)).

## Using it: probability thresholds and routing

Calibrated probabilities turn into a simple, auditable policy:

1. **Act alone** when p is above a high threshold (for example 0.9).
2. **Send to a human** when p is in a middle band.
3. **Take the default or reject** when p is below a low threshold.

Pick thresholds by risk, not one number for everything. Closing a duplicate ticket can run at 0.8; issuing a refund might need 0.97. Because the model is calibrated, the expected error rate of the auto-acted group is roughly 1 minus its average probability, so you can tell a client up front what error rate they are signing up for and how many cases reach a reviewer.

**Probability vs confidence.** Some APIs return both. Probability is the chance given to each option. A single "confidence" number usually summarises how concentrated the whole distribution is (1 when all probability is on one option, 0 when it is spread evenly). High concentration is not the same as "the chosen answer is right", so threshold on the probability of the option you will act on, and use confidence as a second signal.

## Worked example

A ServiceNow router labels 1,000 tickets, and you compare with human labels:

| Stated probability | Tickets | Average stated | Actual accuracy | Gap |
| --- | --- | --- | --- | --- |
| 0.9 to 1.0 | 600 | 0.95 | 0.88 | 0.07 |
| 0.7 to 0.9 | 300 | 0.80 | 0.78 | 0.02 |
| 0.5 to 0.7 | 100 | 0.60 | 0.55 | 0.05 |

ECE = 0.6 x 0.07 + 0.3 x 0.02 + 0.1 x 0.05 = 0.042 + 0.006 + 0.005 = **0.053**.

The top bin is overconfident: it claims 95% but delivers 88%. If you auto-route everything above 0.9, about 12% of those 600 tickets (72) go to the wrong team, not the 30 the stated number implies. Either raise the threshold, recalibrate on this data (temperature scaling, or isotonic regression on the outputs), or accept 12% and send the 0.7 to 0.9 band to a reviewer.

**Brier for one case:** the model says p = 0.9 that a ticket is urgent and it is not. (0.9 - 0)^2 = 0.81, a heavy penalty for confident error. Had it said 0.6, the penalty would be 0.36.

**Interview line:** "Structured output gives me a valid label, not a trustworthy probability. Before a model's score drives an automatic action, I check calibration on labelled data with a reliability diagram and ECE, recalibrate if needed, and set a threshold per action by risk, with a review band in the middle."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is calibration? | Stated probability matches observed accuracy across many predictions |
| Is a calibrated model accurate? | Not necessarily: it is honest about how often it is right |
| What is ECE? | Weighted average gap between confidence and accuracy across probability bins |
| What is the Brier score? | Mean of (p - y)^2; lower is better, 0.25 for always saying 0.5 |
| Does RLHF help calibration? | It often hurts it; the GPT-4 report showed worse calibration after post-training |
| Is "I'm 95% sure" in text a calibrated number? | No, it is generated text, not a measured probability |
| How do you fix overconfidence after training? | Temperature scaling or isotonic regression fitted on labelled data |

## Sources

- [On Calibration of Modern Neural Networks](https://arxiv.org/abs/1706.04599), Chuan Guo, Geoff Pleiss, Yu Sun and Kilian Q. Weinberger, 2017 (reliability diagrams, ECE, temperature scaling).
- [GPT-4 Technical Report](https://arxiv.org/abs/2303.08774), OpenAI, 2023 (calibration before and after post-training).
- [Probability calibration](https://scikit-learn.org/stable/modules/calibration.html), scikit-learn user guide (calibration curves, Brier score, isotonic regression).
- [Confidence](https://docs.typesafe.ai/confidence), TypeSafe docs (probability vs confidence, risk-based thresholds).

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
