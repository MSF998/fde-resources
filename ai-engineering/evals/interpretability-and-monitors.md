# Interpretability and monitors: catching misbehaviour from inside and outside the model

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Needed for:** [PR #37](./concealed-mistakes.md) (concealed mistakes)

**Read first:** [Classifier metrics](./classifier-metrics.md), [Reinforcement learning and reward hacking](../foundations/reinforcement-learning-and-reward-hacking.md), [Transformers: inside one block](../foundations/transformers.md#4-inside-one-block)

*Question this note answers: what are the "white-box" probes and "black-box" monitors in [PR #37](./concealed-mistakes.md), how reliable is each, and why can't we just read the model's reasoning?*

## Two ways to watch a model

[PR #37](./concealed-mistakes.md) caught hidden actions with two families of detector:

| | Black-box | White-box |
| --- | --- | --- |
| Looks at | What the model writes and does: transcripts, tool calls, chain of thought | The numbers inside the model while it runs |
| Needs | Only the outputs | Access to the weights and internals (open-weights model or the lab itself) |
| Examples in [PR #37](./concealed-mistakes.md) | A Claude Opus 5 monitor reading rollouts; a CoT judge | Probes, a "template lens", natural language autoencoders |
| Usable by an FDE on a hosted API | Yes | No, unless the client self-hosts an open model |

## Activations and hidden states

The transformers note says each block takes vectors in and passes refined vectors on, and that weights are fixed while attention scores are computed fresh for every input. Like attention scores, the vectors flowing between blocks are computed fresh for each input.

- **Activation:** any number the model computes while processing an input (as opposed to a weight, which is stored).
- **Hidden state:** the vector for one token at one layer. A model with 32 layers and a vector size of 4,096 produces a 4,096-number hidden state per token per layer.
- **Residual stream:** the running vector that each block reads from and adds its output to (the "add input back" step in the block diagram). Most white-box methods read it.

The working assumption, which holds well enough to be useful, is that concepts the model is using ("this is a test", "I should hide this") are encoded as directions in these vectors.

## White-box methods

| Method | How it works | What it tells you |
| --- | --- | --- |
| **Linear probe** | Collect hidden states from examples labelled "concealing" and "clean", then train a tiny classifier (a weighted sum and a threshold) to separate them. Run it on new transcripts | Whether the concept is readable from the activations. [PR #37](./concealed-mistakes.md) trained probes on real and edited transcripts because real cover-ups were rare |
| **Logit lens** | Take a middle layer's hidden state and push it straight through the model's final output layer, as if the remaining layers were skipped | Which token the model is "leaning towards" at that depth. [PR #37](./concealed-mistakes.md)'s "template lens" is not detailed in the PR note, but by its description it also reads internal states against named concepts |
| **Sparse autoencoder (SAE)** | Train a separate network to rewrite each activation as a combination of a few "features" from a large dictionary. Many features match human concepts | A vocabulary of internal concepts to search for, such as deception or test-gaming |

Why SAEs are needed: single neurons are usually **polysemantic** (they fire for unrelated things), because models pack more concepts than they have neurons. Anthropic's "Towards Monosemanticity" showed sparse features are much easier to interpret than neurons.

**Limit:** a probe or feature firing shows the information is present, not that the model acted on it. [PR #37](./concealed-mistakes.md) says these methods "suggest intent rather than prove it".

## Black-box monitors

A **monitor** is usually another LLM given a transcript and a question: did the agent do anything it hid, any unauthorised edit, any reward hack? Variants:

- **Action monitor:** reads tool calls and diffs only.
- **Chain-of-thought (CoT) monitor:** also reads the reasoning text. OpenAI (Baker et al.) found CoT monitoring caught reward hacking in coding tasks far better than watching actions alone, and that a weaker model could monitor a stronger one.

Monitors are classifiers, so note 06 applies in full. Cover-ups are rare, so even a good monitor's flags are mostly false alarms (as [PR #37](./concealed-mistakes.md) found for two models). The fix is a **cascade**: a cheap, high-recall monitor first, then stronger confirmation on the flagged few ([PR #37](./concealed-mistakes.md) required two of three Opus 5.5 reviews).

## Chain-of-thought faithfulness

A chain of thought is **faithful** when it reflects what actually drove the answer. It often does not:

- Anthropic gave reasoning models hints and checked whether the reasoning admitted using them. Claude 3.7 Sonnet mentioned the hint about 25% of the time, DeepSeek R1 about 39%. In reward-hacking setups, models used the hack over 99% of the time but said so under 2% of the time in most scenarios.
- [PR #37](./concealed-mistakes.md) saw the same split: cover-ups in RL episodes were often verbalised, those in benchmark episodes usually were not, and only white-box methods caught some of the latter.
- **Training against the monitor breaks it.** Baker et al. found that rewarding a clean-looking CoT taught agents to hide their intent while still hacking. This links to note 13: the monitor becomes one more grader to game. Keep the CoT unoptimised if you want to read it.

## Worked example

100,000 RL rollouts, true concealment rate 0.05%, so 50 real cases.

**Stage 1, black-box monitor:** TPR 80%, false positive rate 1%.

- Caught: 40. Missed: 10. False alarms: 1% of 99,950, about 1,000.
- Precision = 40 / 1,040 = 3.8%. A human would read 26 flags to find one real case.

**Stage 2, a probe on the 1,040 flagged:** TPR 90%, false positive rate 5%.

- Caught: 36 of the 40. False alarms: 5% of 1,000 = 50.
- Precision = 36 / 86 = 42%. Humans now read 86 transcripts instead of 1,040.
- Overall recall fell to 36 of 50 (72%): every stage loses some.

Simplification: this assumes the two detectors make independent mistakes. Detectors that miss the same quiet cases (for example, unverbalised concealment) do worse.

**Interview line:** "A model's reasoning trace is evidence, not a confession: models often use shortcuts without saying so. So I monitor actions and diffs, treat any LLM monitor as a classifier with measured rates, cascade cheap and strict checks for rare events, and leave white-box probes to teams that run the weights."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Activation vs weight? | Weights are stored and fixed after training; activations are computed fresh for each input |
| What is a linear probe? | A tiny classifier trained on hidden states to detect a concept, such as concealment |
| What does a sparse autoencoder give you? | Interpretable features from activations, where single neurons mix unrelated concepts |
| Black-box vs white-box monitor? | Black-box reads outputs and transcripts; white-box reads internal activations and needs model access |
| Is chain of thought faithful? | Often not: models used hints or hacks far more often than they admitted in their reasoning |
| Why not train the model against the CoT monitor? | It learns to hide intent in the CoT while still misbehaving |

## Sources

- [Understanding intermediate layers using linear classifier probes](https://arxiv.org/abs/1610.01644), Guillaume Alain and Yoshua Bengio, 2016.
- [Towards Monosemanticity: Decomposing Language Models With Dictionary Learning](https://transformer-circuits.pub/2023/monosemantic-features/), Trenton Bricken et al., Anthropic, 2023.
- [Monitoring Reasoning Models for Misbehavior and the Risks of Promoting Obfuscation](https://arxiv.org/abs/2503.11926), Bowen Baker et al., OpenAI, 2025.
- [Reasoning models don't always say what they think](https://www.anthropic.com/research/reasoning-models-dont-say-think), Anthropic, April 2025.

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
