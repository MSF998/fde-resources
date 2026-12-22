# Classifier metrics: how to tell whether a judge or monitor can be trusted

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Needed for:** [PR #30](./evals-faq.md) (evals FAQ), [PR #37](./concealed-mistakes.md) (concealed mistakes), [PR #38](./guardrails-for-coding-loops.md) (guardrails for coding loops)

**Read first:** [Retrieval: tuning it (precision and recall at k)](../rag/retrieval.md#5-tuning-it-the-experiment-grid), [Evals: LLM as judge](./evals.md#llm-as-judge), [Statistics for evals](./statistics-for-evals.md)

*Question this note answers: when an LLM judge or monitor says "fail", how often is it right, how many failures does it miss, and how do I correct the rate it reports?*

## A judge is a classifier

[PR #30](./evals-faq.md)'s authors renamed "LLM judge" to "classifier for evals". Any check that sorts outputs into two bins (pass or fail, safe or concealing) is a **binary classifier**, and it makes two kinds of mistake. The evals note already defines precision and recall for extraction tasks, and the retrieval note uses them at k. Here they are applied to the judge itself.

**Convention in this note:** "positive" means the thing being hunted, a **failure** (or a cover-up, for a monitor). Some tools, such as `judgy` below, call "pass" positive instead; the maths is the same if you stay consistent.

## The confusion matrix

Compare the judge's verdict with a human label on the same cases:

| | Human says fail | Human says pass |
| --- | --- | --- |
| **Judge says fail** | True positive (TP): a real failure caught | False positive (FP): a false alarm |
| **Judge says pass** | False negative (FN): a missed failure | True negative (TN): a good output passed |

| Metric | Formula | Question it answers |
| --- | --- | --- |
| **Precision** | TP / (TP + FP) | When it flags, how often is it right? |
| **Recall, or true positive rate (TPR)** | TP / (TP + FN) | Of the real failures, how many does it catch? |
| **True negative rate (TNR), or specificity** | TN / (TN + FP) | Of the good outputs, how many does it pass? |
| **False positive rate** | FP / (FP + TN) = 1 - TNR | Of the good outputs, how many does it wrongly flag? |
| **Accuracy** | (TP + TN) / all | Share of verdicts that match the human. Misleading when one class is rare |

TPR and TNR describe the judge alone, so they stay roughly the same whatever the failure rate in your traffic (as long as the kinds of failure do not change). Precision does not: it depends on how common failures are.

## The base rate problem

The **base rate** (or prevalence) is how common the positive class really is. When failures are rare, almost all cases are good ones, so even a small false positive rate produces more false alarms than there are real failures. This is why:

- [PR #30](./evals-faq.md) warns that with rare failures, "even a small false-alarm rate creates many needless reviews".
- In [PR #37](./concealed-mistakes.md), confirmed concealment ran from under 0.001% to 0.25% of rollouts, and for two models most of the monitor's flags were false alarms.
- [PR #38](./guardrails-for-coding-loops.md)'s three-agent test judge caught about 5% of bugs (low TPR) and about half its findings were false alarms (low precision): bad on both counts.

Accuracy hides all of this. If 1% of outputs fail, a judge that always says "pass" is 99% accurate and catches nothing.

## Checking a judge against humans

1. Label 100 to 200 cases by hand for one failure mode, with enough of both classes ([PR #30](./evals-faq.md): 30 to 50 Pass and 30 to 50 Fail in each of dev and test).
2. Tune the judge prompt on the dev split; measure TPR and TNR once on the held-out test split (note 04 explains why).
3. Report both rates. "Agrees with humans 90% of the time" is not enough, because raw agreement looks high when one class dominates.
4. Choose the trade-off by cost: a safety monitor favours high TPR and pays in false alarms; a judge that pages a human favours high precision.

## Correcting a judge-estimated rate

If the judge misses some failures and invents others, the share of traffic it flags is biased. With the judge's TPR and TNR from the labelled test set:

flagged rate = TPR x true rate + (1 - TNR) x (1 - true rate)

Solve for the true rate:

true rate = (flagged rate + TNR - 1) / (TPR + TNR - 1)

This is known in epidemiology as the Rogan-Gladen correction. It only works when TPR + TNR is above 1 (better than a coin flip), and TPR and TNR are themselves estimates from a small set, so the corrected rate needs an interval too. The `judgy` library from the AI evals course does the correction and a bootstrap interval.

## Worked example

10,000 production traces, 1% truly fail (100 traces). The judge has TPR 90% and TNR 95%.

| | Count |
| --- | --- |
| Failures caught (TP) | 90% of 100 = 90 |
| Failures missed (FN) | 10 |
| False alarms (FP) | 5% of 9,900 = 495 |
| Good outputs passed (TN) | 9,405 |

- Precision = 90 / (90 + 495) = 15.4%. About 85 of every 100 flags are false alarms, from a judge that sounds good.
- Accuracy = (90 + 9,405) / 10,000 = 95%, worse than "always pass" at 99%.

**Correction.** Another week, the judge flags 12% of traces. True rate = (0.12 + 0.95 - 1) / (0.90 + 0.95 - 1) = 0.07 / 0.85 = 8.2%. Reporting "12% fail" would overstate the problem by half.

**Interview line:** "I treat an LLM judge as a classifier. I measure its true positive and true negative rates on a held-out, human-labelled set, expect precision to collapse when failures are rare, and correct the rate it reports before I show it to a client."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Precision vs recall? | Precision: of the flags, how many are real. Recall (TPR): of the real failures, how many are flagged |
| What is TNR? | Of the good outputs, the share the judge passes. Also called specificity |
| Why do rare failures make false alarms dominate? | Good outputs vastly outnumber bad ones, so a small false positive rate on them outnumbers the true catches |
| Why not report accuracy? | With a 1% failure rate, "always pass" scores 99% and catches nothing |
| How do you correct a judge's flagged rate? | (flagged + TNR - 1) / (TPR + TNR - 1), valid when TPR + TNR is above 1 |
| Where do TPR and TNR come from? | A held-out set of cases labelled by a domain expert, not the dev set used to tune the judge |

## Sources

- [Classification: Accuracy, recall, precision, and related metrics](https://developers.google.com/machine-learning/crash-course/classification/accuracy-precision-recall), Google Machine Learning Crash Course.
- [Who Validates the Validators? Aligning LLM-Assisted Evaluation of LLM Outputs with Human Preferences](https://arxiv.org/abs/2404.12272), Shreya Shankar, J.D. Zamfirescu-Pereira, Bjoern Hartmann, Aditya Parameswaran and Ian Arawjo, 2024.
- [judgy: estimating success rates with LLM judges](https://github.com/ai-evals-course/judgy), AI evals course (Shreya Shankar), GitHub.

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
