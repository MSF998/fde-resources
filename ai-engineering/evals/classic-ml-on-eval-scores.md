# What classic machine learning finds in your eval scores

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

When my ServiceNow ticket-resolution agent's evals pass 82% of the time, the pass rate alone doesn't tell me what the failing 18% have in common, or whether the judge itself is scoring something odd. This article trains an ordinary gradient-boosted tree to copy each evaluator's verdicts from plain trace features (tool calls, documents retrieved, turns, errors, length), then reads the tree to see what drives pass and fail. That is cheap, needs no extra LLM calls, and finds bugs in the judge as well as in the agent. It is also a strong FDE interview answer to "your eval says 82%, now what?"

**Source:** [What classic machine learning finds in your eval scores](https://www.langchain.com/blog/machine-learning-eval-scores), Joel Strickland, LangChain, 21 December 2026. Read in full from a stored copy dated 31 December 2026. **The heatmap, response curves and SHAP plots are images and did not load as data**, so exact per-feature values come only from the captions and text. The post gives no accuracy figures for the surrogate models. Picked for the daily AI engineering reading list, 1 January 2027.

**Read first:** [classifier metrics](./classifier-metrics.md) (the surrogate is a classifier), [statistics for evals](./statistics-for-evals.md), [calibrated probabilities](./calibrated-probabilities.md), [evals FAQ](./evals-faq.md) (error analysis and binary judges), [evals in LangSmith](./langsmith-evals.md) (online evaluators and feedback)

*Question this note answers: how can a classic ML model explain what drives your LLM evaluators' pass and fail verdicts, and show when an evaluator is wrong?*

## The idea: a surrogate per evaluator

1. **Labels:** each trace's pass or fail from an online evaluator, a decision model or human review. Prefer random production traces over a curated offline set, so the failure rate is real.
2. **Features:** counts of behaviour (tool calls, documents retrieved, turns, errors) and output measures (tokens, run time, question and answer length). No LLM calls needed. For meaning-based evaluators, add text embeddings.
3. **Model:** one classifier per evaluator that predicts its verdict from the trace. The post uses a gradient-boosted tree (scikit-learn's `HistGradientBoostingClassifier`).
4. **Check it:** hold out whole conversations (`GroupShuffleSplit`) and see whether the traces it ranks as riskiest fail more often than random ones.
5. **Read it:**
   - **Permutation importance** across evaluators: which features matter, and in which direction.
   - **Accumulated local effects (ALE)** curves: how the pass chance changes as one feature grows.
   - **SHAP** per trace: which features pushed this trace towards pass or fail.

The surrogate copies the evaluator, mistakes included. That is the point: where it learns something strange, the evaluator is doing something strange.

## The worked example: Chat LangChain

Chat LangChain is a documentation assistant. Data: 10 September to 10 October 2026.

| Finding | Numbers from the post |
| --- | --- |
| Completeness is driven mostly by answer length | Levels off at about 400 characters |
| Conciseness falls as answers grow | Drops after about 700 characters, so 400 to 700 satisfies both |
| Long conversations lose completeness | Past about six assistant messages, the chance of a complete answer falls from about half to under a third |
| User satisfaction is driven mostly by a link in the answer | Predicted pass chance 87% without a link, 99% with one |
| Errored runs are a big hidden cost | About a sixth of traces errored with no answer, and they used more than half of all tokens; SHAP pushed them about 50 points down on completeness |

**Bugs it found in the evaluators, not the agent:**

- **Conciseness passed almost every empty answer.** An errored run with no answer is "concise". Completeness failed the same traces.
- **Task completion failed about three in four answers given without a search** (about a third with a search), but many of those were greetings, tests or off-topic messages, where "task completion" has no clear meaning.
- **The link effect is ambiguous:** links may help users, or the evaluator may just reward them. Only a test with and without links settles it.

**What the author chose to test next:** fix the error path, define how evaluators treat greetings and off-topic messages, try answers of 400 to 700 characters, cap agent loops, and A/B links.

## The recipe in the companion script

From the post's script (needs `langsmith` 0.14.14 or later):

- Pull up to 5,000 root traces from the last 30 days.
- Score below 0.5 is a fail.
- Hold out 20% of conversations.
- Report the failure rate in the top 10% of predicted risk, and print permutation importances.
- Write predictions back to unscored traces as model feedback, so the surrogate also flags likely failures that were never judged.
- Needs at least 50 labelled traces with both passes and fails; a few hundred for useful results.

A minimal version of my own for a ticket agent, to show the shape (not from the post):

```python
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance
from sklearn.model_selection import GroupShuffleSplit

# X: one row per trace; y: 1 if the evaluator failed it; groups: conversation id
features = ["tool_calls", "kb_articles_retrieved", "cmdb_lookups", "turns",
            "errors", "total_tokens", "run_seconds", "answer_chars", "cited_kb"]
train, test = next(GroupShuffleSplit(test_size=0.2, random_state=0).split(X, y, groups))
model = HistGradientBoostingClassifier().fit(X.iloc[train], y.iloc[train])

risk = model.predict_proba(X.iloc[test])[:, 1]
top = risk >= sorted(risk)[int(len(risk) * 0.9)]
print("fail rate overall:", y.iloc[test].mean(), "in top 10% risk:", y.iloc[test][top].mean())

imp = permutation_importance(model, X.iloc[test], y.iloc[test], random_state=0)
for name, score in sorted(zip(features, imp.importances_mean), key=lambda p: -p[1]):
    print(f"{name:24s} {score:.3f}")
```

## What to be careful about

- **Associations, not causes.** A feature that predicts failure may not cause it. Every finding becomes a hypothesis to A/B test before shipping a change.
- **It can't tell you whether an answer is good**, only what the evaluator rewards. A biased judge gives a biased surrogate.
- The post's length features are word counts, and the embedding step is described but not in the code.
- One product, one month, no reported surrogate accuracy.

## What this means for an FDE

- **Run it after every eval round on a client project.** For a ServiceNow agent, likely features are ticket category, priority, number of KB searches, whether the resolution cites a KB article, CMDB lookups, reassignments and errors.
- **Look for judges that pass empty or errored runs.** That check alone would have caught the conciseness bug.
- **Report the error path's cost separately.** If a sixth of runs error and burn half the tokens, that is the first fix, before any prompt tuning.
- **Feed findings into a golden dataset** as regression cases, change one thing at a time, and compare pass rates with a confidence interval.

## Quick self-check

1. Why train a model to copy the evaluator rather than to predict whether the answer is actually correct?
2. What does holding out whole conversations protect you from?
3. The surrogate says answers with links pass user satisfaction 99% of the time. What two explanations are there, and how would you tell them apart?
4. List six features you would extract from an EricaAgent trace for this analysis.
