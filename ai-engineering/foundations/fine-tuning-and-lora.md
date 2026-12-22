# Fine-tuning and LoRA: what an adapter is, how it is stored, and how it gets attached to a model

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Needed for:** [PR #58](./silent-post-training-failures.md) (Silent post-training failures), and research notes 13 and 30
**Read first:** [How models are trained](./how-models-are-trained.md), [LoRA fine-tuning pitfalls](./lora-fine-tuning-pitfalls.md), [Inside one block](./transformers.md#4-inside-one-block)

*Question this note answers: what is a LoRA adapter physically, and how can one "load" and still change nothing?*

## Pretraining vs post-training

- **Pretraining:** the long, expensive first phase. The model learns to predict the next token on trillions of tokens of general text. Result: a **base model** that continues text but does not follow instructions well.
- **Post-training:** everything after that, on far less data. It turns the base model into an assistant, or teaches it a narrow habit. Two families: **supervised fine-tuning** (this note) and **reinforcement learning** ([note 13](./reinforcement-learning-and-reward-hacking.md)).
- **Supervised fine-tuning (SFT):** the same training loop as in note 04, but on chat examples you choose: a user message plus the ideal assistant reply. The conversation is first turned into one string by the **chat template** ([note 24](../inference/chat-templates-and-prompt-parity.md)). The loss is usually counted only on the assistant's tokens, so the model learns to answer, not to imitate users.

## Full fine-tuning vs PEFT

**Full fine-tuning** updates every weight. A common rule of thumb for mixed-precision training with the Adam optimiser is about 16 bytes per parameter (weights, gradients and two optimiser numbers per weight), so a 7B model needs over 100 GB of GPU memory, and each version is a full 14 GB copy at BF16 (see [note 25](../inference/gpu-memory-and-precision.md) for the byte maths).

**Parameter-efficient fine-tuning (PEFT)** freezes the original weights and trains a small add-on. LoRA is the most used PEFT method. The LoRA paper reports about 10,000 times fewer trainable parameters and about 3 times less GPU memory than full fine-tuning of GPT-3 175B. Hugging Face's `peft` library is the standard implementation.

## LoRA in depth

A linear layer such as `q_proj` (the query projection inside attention) holds a weight matrix `W` of shape `[d_out, d_in]`. LoRA leaves `W` frozen and adds two thin trainable matrices:

- `A` with shape `[r, d_in]` and `B` with shape `[d_out, r]`, where the **rank** `r` is small (8, 16, 32).
- The layer now computes `y = W x + (alpha / r) * B (A x)`. **Alpha** is a fixed scaling number you choose; `alpha / r` is the scale.
- `B` starts as all zeros, so at step 0 the adapter adds nothing and the model behaves exactly like the base. Training then moves `A` and `B`.
- **Target modules** are the layers that get an adapter, named by their short names: often `q_proj` and `v_proj`, sometimes all of `q_proj, k_proj, v_proj, o_proj, gate_proj, up_proj, down_proj`.

```mermaid
flowchart LR
    X[x] --> W[W frozen] --> S((add))
    X --> A[A: r x d_in] --> B[B: d_out x r] --> SC[times alpha/r] --> S
    S --> Y[y]
```

**Merged vs separate.** After training you can keep the adapter as its own small file (loaded on top of the base at serving time, so one base can serve many adapters), or **merge** it: compute `W' = W + (alpha / r) * B A` once and save a normal full model (`merge_and_unload()` in PEFT). Merged costs nothing extra at inference but you ship the whole model again.

## How weights are stored and matched by name

A model's weights are saved as a **state dict**: a dictionary from a tensor name to a tensor. The names follow the module tree, for example `model.layers.12.self_attn.q_proj.weight` (layer 12, attention block, query projection). Files are usually **safetensors**: a JSON header listing each name, dtype, shape and byte offset, followed by raw bytes, with no executable code inside.

A PEFT adapter is a folder with `adapter_config.json` (r, alpha, target modules, base model name) and `adapter_model.safetensors`, whose keys look like `base_model.model.model.layers.3.self_attn.q_proj.lora_A.weight`.

**Loading is name matching.** The loader strips its known prefix from each adapter key, then looks for a module with that exact name in the model it has built. A **vision-language** model (one that also accepts images) wraps the text model inside a bigger one, so the same layer is called `model.language_model.layers.3.self_attn.q_proj`. That one extra path segment means no key matches. In [PR #58](./silent-post-training-failures.md) all 80 tensors were skipped and vLLM still logged "Loaded new LoRA adapter".

## Worked example

**Toy size.** Let `W` be 4 x 4 (16 frozen numbers) and `r = 1`. Then `A` is 1 x 4 and `B` is 4 x 1: 8 trainable numbers. Suppose training ends with `A = [0.5, 0, 0, 0]`, `B = [1, 0, 0, 2]` (as a column), alpha = 2, so scale = 2. `B A` is a 4 x 4 matrix that is zero except `0.5` at row 0, column 0 and `1.0` at row 3, column 0. Times the scale: `+1.0` and `+2.0` are added to those two entries of `W`. That is the whole effect of the adapter. If the loader never attaches it, the added matrix is zero and the output equals the base.

**Real size.** A Llama-style 7B model: hidden size 4096, 32 layers. One `q_proj` is 4096 x 4096 = 16,777,216 weights. With `r = 8`: `A` is 8 x 4096 and `B` is 4096 x 8, so 65,536 trainable weights (0.39% of that layer). Targeting `q_proj` and `v_proj` in all 32 layers: 2 x 32 x 65,536 = 4,194,304 weights, about 0.06% of 7B, about 8.4 MB at BF16. The adapter file then holds 2 x 32 x 2 = 128 tensors (an `A` and a `B` per module); every one of those 128 names must match.

**Interview line:** "LoRA freezes the base weights and learns a low-rank update B times A per target layer, so the adapter is megabytes, not gigabytes. It is attached by tensor name, so after any deploy I assert that every adapter key matched a module and that outputs differ from the base."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What does SFT train on? | Chat examples formatted by the chat template, loss usually on assistant tokens only |
| What is PEFT? | Training a small add-on while the original weights stay frozen |
| What do r and alpha control? | r sets the size of A and B; alpha / r scales how strongly the update is applied |
| Why is a fresh adapter harmless? | B starts at zero, so B A adds nothing until trained |
| Merged or separate adapter? | Merged: no runtime cost, ship full weights. Separate: tiny file, many adapters on one base |
| How can an adapter load and do nothing? | Its tensor names do not match the served model's module names, so nothing is patched |

## Using Claude for this work: Anthropic's safeguards from 18 December 2026

Anthropic said on 18 December 2026 that, **starting with its next Opus model**, Claude will block work on **LLM pretraining data, tokenizers, model architectures, optimizers and scaling**, at all model sizes. Most reinforcement learning and kernel work is not blocked on that model, though Anthropic says more blocks may come later. Work on non-LLM models is not the target.

- **In Anthropic's apps**, blocked work falls back to an earlier Claude model automatically, and the user can see it happened.
- **On the API**, the block applies by default; falling back to an earlier model is something developers opt in to.
- Anthropic warns the blocks won't be perfect and may catch work it didn't mean to block.

The post does not name supervised fine-tuning or LoRA, so I can't say whether a LoRA question counts. For client work this matters in two ways: a coding agent on the next Opus may refuse a training-pipeline task, and an API integration should decide up front whether to opt in to fallback or handle the refusal itself.

## Sources

- [LoRA: Low-Rank Adaptation of Large Language Models](https://arxiv.org/abs/2106.09685), Hu et al., Microsoft, 2021
- [LoRA conceptual guide](https://huggingface.co/docs/peft/main/conceptual_guides/lora), Hugging Face PEFT documentation
- [Safetensors](https://huggingface.co/docs/safetensors/index), Hugging Face documentation
- [Our LoRA was all zeros and nothing complained](https://praex.ai/blog/our-lora-was-all-zeros), Davor Jerković, Praex, December 2026
- [Expanding our safeguards on AI research](https://www.anthropic.com/news/expanding-safeguards-ai-research), Anthropic, 18 December 2026

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
