# LFM3 with DFlash2 drafters: tree-based speculative decoding on 4-bit edge models

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

My personal apps (the hifz examiner and the voice notes app) are meant to run a small model on my own phone, and the first thing that kills on-device AI is speed. This post shows a 1.7B model on a phone going from 40 to 178 tokens a second with no change to the output, by adding a small drafter and checking a tree of guesses in one pass. It turns speculative decoding from a datacentre trick into something I can plan for on a phone. For FDE work it gives me a measured answer to "can we run this on the device, and how fast?", which comes up whenever a healthcare client cannot send data to the cloud.

**Source:** [LFM3-DFlash2: hardware-aware draft trees for edge devices](https://huggingface.co/blog/LiquidAI/lfm3-dflash2), Liquid AI team article on the Hugging Face blog, 21 December 2026. Read from a stored copy dated 21 December 2026. Picked for the daily AI engineering reading list, 23 December 2026.

**Read first:** [Inference speedups](./inference-speedups.md) (section 2, speculative decoding), [Quantisation methods](./quantisation-methods.md), [GPU memory and precision](./gpu-memory-and-precision.md)

*Question this note answers: how does tree-based speculative decoding speed up a small 4-bit model on a laptop or phone, and what do the numbers depend on?*

## The idea in one paragraph

Speculative decoding lets a cheap **drafter** guess the next few tokens and the real (**target**) model check them all in one forward pass, keeping the guesses up to the first one it disagrees with. DFlash drafts a whole block of tokens in one pass. DFlash2 keeps several candidates per position, and this release arranges the likeliest candidates into a **tree**: one long branch when the drafter is confident, several short branches when it is not. The target checks the whole tree in one pass. Because the check rejects anything the target would not have produced, the output matches the target alone; the drafter only changes speed.

## How the draft tree works

| Part | What it does |
| --- | --- |
| **Drafter** | 338.8M parameters, drafts 15 tokens per pass (block size 16) |
| **Candidates** | Several possible tokens kept for each position, scored by the probability of the full path to them |
| **Tree shape** | Built from the most probable paths, so it adapts: deep when confident, wide when unsure |
| **Tree size** | 15 nodes on the Apple M5 Max, 34 on the phone, chosen for each device's spare compute |
| **Verification** | One target forward pass over the whole tree; each node sees only the prompt and its own ancestors (a tree-shaped attention mask) |
| **Correctness** | Greedy: keep a token only if it is the target's top pick. Sampling: a modified rejection-sampling rule keeps the target's exact output distribution |

The new part compared with [plain speculative decoding](./inference-speedups.md#2-speculative-decoding-verify-several-tokens-per-weight-read) is that a tree lets one verification pass test several guesses for the same position, so a wrong first guess does not waste the whole draft.

## Where 4-bit comes in

- Real deployments run the target in 4-bit, so the drafter was tuned for that: training used outputs from the 16-bit (BF16) target, but checkpoints were chosen by measured **acceptance with the 4-bit target**, not by validation loss.
- On the Mac the target is Liquid AI's public 4-bit checkpoint made with quantisation-aware distillation; on the phone it is a 4-bit format built for the Snapdragon NPU.
- The authors say both 4-bit targets stay close enough to BF16 that one drafter serves both. If a quantised target drifted further, acceptance would fall and so would the speedup.

## The numbers (the authors' own engine, batch size 1)

| Model | Device | Tree size | With drafter | Without | Speedup |
| --- | --- | --- | --- | --- | --- |
| LFM3-1.7B (text) | Apple M5 Max | 15 | 1,353 tok/s | 400 tok/s | 3.4x |
| LFM3-VL-2B (vision) | Apple M5 Max | 15 | 1,283 tok/s | 426 tok/s | 3.0x |
| LFM3-1.7B (text) | Galaxy S26 Ultra NPU | 34 | 178 tok/s | 40 tok/s | 4.5x |
| LFM3-VL-2B (vision) | Galaxy S26 Ultra NPU | 34 | 195 tok/s | 51 tok/s | 3.8x |

- Sampling settings: temperature 0.1, top-k 50. Greedy decoding on the Mac is faster still (1,596 tok/s for text).
- Accepted tokens per verification pass: 5.4 on the phone, 5.1 on the Mac. The bigger tree on the phone buys more accepted tokens per pass.
- Phone figures are sustained speeds on a warm device, with every pass on the NPU.

## Why the phone gains more

Decoding one token at a time leaves most of a chip's compute idle while it waits on memory. A phone NPU is especially memory-bound at batch size 1, so it has spare compute to verify a bigger tree almost for free. That is why the phone uses a 34-node tree and gets the largest speedup. On chips with less spare compute (Liquid AI names M4-class Macs) a big tree stops being free, and they point to their smaller **DSpark** drafters instead. This is the same rule as in [inference speedups](./inference-speedups.md): speculative decoding helps while decode is memory-bound and fades once the hardware is busy.

## Limits of the evidence

- All numbers come from Liquid AI's own inference engine, only at batch size 1.
- The Apple engine needs M5 or A19 chips and newer; older hardware is not covered.
- Vision gains are smaller than text gains.
- No training data size, hyperparameters or results on other phones. My own phone is older than the S26 Ultra, so I would expect smaller gains and should measure before planning on them.
- Drafters are specific to these two target models; a different target needs its own drafter.

## What this means for an FDE

- When a client needs on-device or on-premises inference, a small 4-bit model plus a matched drafter is a real option; ask for tokens per second on their exact hardware, not a vendor's newest chip.
- Measure acceptance (tokens accepted per pass) on the client's own prompts. Drafters trained on general text accept less on narrow domains such as clinical notes.
- Speculative decoding keeps outputs identical, so it does not need a new quality eval, only a speed test. Quantisation does change outputs, so the 4-bit target still needs its own eval.

**Interview line:** "Speculative decoding has a small drafter guess several tokens and the real model verify them in one pass, keeping the exact same output. Tree drafts check several guesses per position at once. On a phone NPU, which has spare compute at batch size 1, Liquid AI got a 1.7B 4-bit model from 40 to 178 tokens a second. I'd measure acceptance on the client's own prompts and hardware before promising that."

## Interview question

*A clinic wants a note-summarising model to run on staff tablets with no cloud calls, and the current model is too slow. What do you try?*

Answer outline: pick a small model and quantise it to 4-bit, then evaluate quality on clinic-style notes; add speculative decoding with a drafter matched to that model, tuned for the 4-bit target; size the draft tree for the tablet's spare compute; measure tokens per second and acceptance on real prompts at batch size 1; keep the quality eval for quantisation separate, since speculative decoding does not change outputs.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What does a drafter do? | Guesses upcoming tokens cheaply for the target model to verify |
| Does speculative decoding change the output? | No, the check keeps the target's exact output distribution |
| What does the tree add? | Several guesses per position checked in one pass, shaped by confidence |
| Biggest reported speedup? | 4.5x for LFM3-1.7B on a Galaxy S26 Ultra NPU (40 to 178 tok/s) |
| Why tune the drafter on the 4-bit target? | That is what runs in practice, and acceptance against it decides the speedup |
| When does it stop helping? | When the chip has no spare compute, such as large batches or older edge chips |

## Sources

- [LFM3-DFlash2: hardware-aware draft trees for edge devices](https://huggingface.co/blog/LiquidAI/lfm3-dflash2), Liquid AI on the Hugging Face blog, 21 December 2026, stored copy retrieved 21 December 2026. All numbers above are Liquid AI's.
