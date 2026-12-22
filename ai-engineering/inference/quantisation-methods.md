# Quantisation methods: how 16-bit weights become 4-bit, and what can break

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Needed for:** [PR #58](../foundations/silent-post-training-failures.md) (Silent post-training failures), [PR #49](./inference-memory-calculator.md) (Inference memory calculator)
**Read first:** [GPU memory and precision](./gpu-memory-and-precision.md), [How models are trained](../foundations/how-models-are-trained.md), [Weights, precision and architecture](../foundations/notes.md#weights-precision-and-architecture)

*Question this note answers: what do AWQ, GPTQ, NF4, W4A16 and GGUF mean, and how do you check a quantised model before shipping it?*

## Why quantise

**Quantisation** stores each weight in fewer bits. A 32B model is 64 GB at BF16 (2 bytes per weight) but about 16 GB at 4 bits, so it fits on one 24 GB card. Decode speed is mostly limited by how fast weights are read from memory (note 25), so smaller weights are also faster. The cost is rounding error, which can hurt some skills more than others.

## Scale and zero point

You cannot store 0.3 in 4 bits. Instead you store a small integer `q` (0 to 15 for unsigned 4-bit) plus, for a whole group of weights, a **scale** and a **zero point**:

- quantise: `q = round(w / scale) + zero_point`, clipped to 0..15
- dequantise: `w_approx = (q - zero_point) * scale`

**Symmetric** schemes drop the zero point and centre on 0. The scale is set from the range of the weights in the group, which is why one extreme value (an **outlier**) hurts everyone in its group.

## Granularity: who shares a scale

| Granularity | One scale per | Trade-off |
| --- | --- | --- |
| Per-tensor | Whole weight matrix | Cheapest; one outlier ruins everything |
| Per-channel | Each output row | Common for 8-bit |
| Group-wise | Each run of `g` weights in a row (group size 128 is typical) | Best for 4-bit; extra storage: a 16-bit scale per 128 weights is 0.125 bits per weight |

## What gets quantised

- **Weight-only, W4A16:** weights stored in 4 bits, activations (the numbers flowing between layers) stay 16-bit. The kernel dequantises weights on the fly. Saves memory and speeds up decode.
- **Weight and activation, W8A8 (INT8 or FP8):** both are 8-bit, so the GPU's 8-bit matrix units do the maths. Faster prefill too, but activations have outliers, so it needs care.
- **Calibration data:** a few hundred real prompts run through the model to measure typical activations. GPTQ and AWQ need it; vLLM's INT4 guide starts at 512 samples. Calibration that does not look like your traffic (no code if you serve code) can quietly hurt.

## The main methods

| Method | How it works | Typical use |
| --- | --- | --- |
| **GPTQ** | Quantises one layer at a time and uses approximate second-order information to adjust the remaining weights to cancel each rounding error. Needs calibration | 3 to 4 bit checkpoints for GPU serving |
| **AWQ** | Finds the roughly 1% of weight channels that matter most, judged from activations, and scales them up before rounding so they keep precision. Needs calibration, no backprop | 4-bit GPU serving |
| **bitsandbytes NF4** | Quantises at load time with no calibration. NF4 is a 4-bit type whose 16 levels are spread for normally distributed weights | The frozen base in **QLoRA** fine-tuning |
| **GGUF** | llama.cpp's file format with block types: `Q8_0` uses blocks of 32 weights with one scale; `Q4_K` averages 4.5 bits per weight | CPU, Mac and consumer GPU inference |
| **FP8** | 8-bit floating point; about half the memory of BF16 with accuracy usually close to it | W8A8 on recent NVIDIA GPUs |

Tools: `llm-compressor` (writes GPTQ/AWQ/FP8 checkpoints in the `compressed-tensors` format that vLLM loads), AutoAWQ, `bitsandbytes`, llama.cpp's `llama-quantize`.

## Worked example

Five weights in one group: `[-0.8, -0.1, 0.0, 0.3, 1.2]`, unsigned 4-bit (0..15).

- scale = (1.2 - (-0.8)) / 15 = 0.1333; zero point = round(0.8 / 0.1333) = 6
- `q` = `[0, 5, 6, 8, 15]`; dequantised: `[-0.8, -0.133, 0.0, 0.267, 1.2]`. Worst error 0.033. Fine.

Now one outlier: the last weight is 12.0 instead of 1.2.

- scale = 12.8 / 15 = 0.853; zero point = 1
- `q` = `[0, 1, 1, 1, 15]`; dequantised: `[-0.853, 0.0, 0.0, 0.0, 11.95]`

The three small weights collapsed to zero. With group size 128, the damage stays inside that one group; with per-tensor scaling it would spread over the whole matrix. This is the mechanism behind "outliers" and why AWQ protects salient channels.

## What can go wrong, and how to evaluate

- **Narrow skills break first.** In [PR #58](../foundations/silent-post-training-failures.md), AWQ 4-bit on dense Qwen3-32B scored 57.93% on HumanEval against 87.80% for an NF4 control. 59 failures were `SyntaxError` from one extra `)` or `]`, while prose and refusal checks stayed at 100%. Closing brackets are low-margin tokens (note 23): a small shift in logits flips them.
- **Config does not match the model.** The checkpoint's `quantization_config` lists target and ignored modules by name; a prefix mismatch can match zero modules (see [note 30](./serving-fine-tuned-and-quantised-models.md)).
- **BOS sensitivity:** vLLM's guide warns quantised models can react to a missing or doubled BOS token.

Evaluate every quant against the BF16 original on the client's own tasks, plus executed code tests (HumanEval or MBPP) with `SyntaxError` counts if the model writes code. Perplexity alone is a sanity check, not a release gate.

**Interview line:** "Quantisation trades bits for rounding error, and the error lands unevenly: in one case 4-bit AWQ kept prose perfect but broke closing brackets in a third of code tasks. I pick group-wise 4-bit with calibration data like the real traffic, then gate on executed task evals against the 16-bit baseline."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What are scale and zero point? | The numbers that map small integers back to real weight values for a group |
| Why use group-wise scales? | An outlier only damages its own group of, say, 128 weights |
| What does W4A16 mean? | 4-bit weights, 16-bit activations |
| GPTQ vs AWQ? | GPTQ corrects rounding error layer by layer; AWQ protects the most important channels; both need calibration |
| What is NF4 for? | 4-bit loading with no calibration, used as the frozen base in QLoRA |
| How do you test a quant? | Compare to the 16-bit model on real tasks, and run code for any code workload |

## Sources

- [GPTQ: Accurate Post-Training Quantization for Generative Pre-trained Transformers](https://arxiv.org/abs/2210.17323), Frantar et al., 2022
- [AWQ: Activation-aware Weight Quantization for LLM Compression and Acceleration](https://arxiv.org/abs/2306.00978), Lin et al., MIT, 2023
- [QLoRA: Efficient Finetuning of Quantized LLMs](https://arxiv.org/abs/2305.14314), Dettmers et al., 2023
- [GGUF](https://www.huggingface.co/docs/hub/en/gguf), Hugging Face Hub documentation

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
