# GPU memory and precision: how big a model is in bytes, and why decode waits on memory

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Needed for:** [PR #48](./llm-inference-techniques.md) (LLM inference techniques), [PR #49](./inference-memory-calculator.md) (inference memory calculator), [PR #58](../foundations/silent-post-training-failures.md) (silent post-training failures)

**Read first:** [Weights, precision and architecture](../foundations/notes.md#weights-precision-and-architecture), [How an inference engine works](./mini-inference-engine.md#three-ideas-everything-else-builds-on)

*Question this note answers: how many bytes does each number format use, how much GPU memory does a model need, and why is generating tokens limited by memory bandwidth rather than by arithmetic?*

You know weights are learned numbers and that fewer digits per weight make a model smaller. This note puts exact sizes on that, then explains the hardware facts that PRs #48 and #49 lean on: HBM, SRAM, bandwidth and arithmetic intensity.

## 1. Number formats

A floating-point number has a **sign** bit, **exponent** bits (how large or small it can be: the range) and **mantissa** bits (how many significant digits: the precision). Integers have no exponent, so they need a separate **scale** to represent real values (see [quantisation methods](./quantisation-methods.md)).

| Format | Bits | Bytes per value | Layout (sign/exponent/mantissa) | What to remember |
| --- | --- | --- | --- | --- |
| FP32 | 32 | 4 | 1/8/23 | Training master copy; rarely used for serving |
| FP16 | 16 | 2 | 1/5/10 | Fine precision, small range (largest value 65,504), can overflow |
| BF16 | 16 | 2 | 1/8/7 | Same range as FP32, less precision. Default for modern open weights |
| FP8 | 8 | 1 | E4M3 (1/4/3) or E5M2 (1/5/2) | Recent NVIDIA GPUs (Ada and Hopper onward) compute in it natively |
| INT8 | 8 | 1 | integer, -128 to 127 | Needs a scale per tensor, channel or group |
| INT4 | 4 | 0.5 | integer, -8 to 7 (16 levels) | Needs scales; most of the "4-bit" checkpoints in [PR #58](../foundations/silent-post-training-failures.md) |

**Memory for weights = parameter count × bytes per value.** Scales and zero points add a few percent for INT4 and INT8; ignore them for first estimates.

Training needs far more than serving. A common rule of thumb for full fine-tuning with the Adam optimiser in mixed precision is about 16 bytes per parameter (2 for BF16 weights, 2 for gradients, 4 for an FP32 master copy, 4 + 4 for Adam's two running averages), before activations. That is why parameter-efficient methods such as LoRA exist.

## 2. GB vs GiB

GB is 10^9 bytes; GiB is 2^30 = 1,073,741,824 bytes, about 7.4 percent more. Tools mix them: model files and vendor sheets usually say GB, PyTorch and many logs say GiB (often printed as "GB"). Pick one per calculation.

## 3. The GPU memory hierarchy

| Level | H100 SXM figure | Role |
| --- | --- | --- |
| **HBM** (high-bandwidth memory) | 80 GB at 3.35 TB/s | Off-chip but on the package. Holds weights, KV cache, activations |
| **L2 cache** | 50 MB | Shared on-chip cache |
| **Shared memory / SRAM** | up to 228 KB per SM, 132 SMs (about 30 MB total) | Fast on-chip scratchpad a kernel manages itself |
| Registers | per thread | Fastest, tiny |

An **SM** (streaming multiprocessor) is one of the GPU's compute units. The pattern: HBM is over a thousand times larger than on-chip memory but much slower to read. Fast kernels load a tile into SRAM once, do as much work on it as possible, and write back once.

A **kernel** is a function launched on the GPU and run by thousands of threads in parallel, for example one matrix multiply. Each kernel reads its inputs from HBM and writes outputs to HBM, so **fusing** several steps into one kernel saves round trips. FlashAttention is a fused kernel ([inference speedups](./inference-speedups.md)).

## 4. Bandwidth, arithmetic intensity and the two bounds

- **Memory bandwidth:** bytes per second HBM can deliver (3.35 TB/s on H100 SXM).
- **Compute throughput:** floating-point operations per second. H100 SXM lists 1,979 BF16 TFLOPS with sparsity, so about 989 TFLOPS dense.
- **Arithmetic intensity:** FLOPs a piece of work does per byte it reads. NVIDIA's guide compares it with the GPU's **ops:byte ratio** (compute ÷ bandwidth). Below that ratio the work is **memory-bound** (waiting on bytes); above it, **compute-bound** (waiting on arithmetic).

H100 ratio: (989 × 10^12) ÷ (3.35 × 10^12) ≈ 295 FLOPs per byte.

**Why decode is memory-bound.** At batch size 1, each decode step multiplies every weight by one vector: one multiply and one add (2 FLOPs) per 2-byte BF16 weight, so about 1 FLOP per byte. That is roughly 300 times below the H100's ratio, so the GPU mostly waits for weights to arrive. Batching B requests reuses each weight B times, raising intensity to about B FLOPs per byte, which is why batching is the main lever for throughput. Prefill processes thousands of prompt tokens per weight read, so it is compute-bound. (Simplification: the KV cache is read per request and does not get this reuse.)

## Worked example

Weight memory for a 7B and a 70B model (decimal GB, GiB in brackets):

| Format | 7B | 70B |
| --- | --- | --- |
| FP32 (4 bytes) | 28 GB (26.08 GiB) | 280 GB (260.77 GiB) |
| BF16 (2 bytes) | 14 GB (13.04 GiB) | 140 GB (130.39 GiB) |
| FP8 / INT8 (1 byte) | 7 GB (6.52 GiB) | 70 GB (65.19 GiB) |
| INT4 (0.5 bytes) | 3.5 GB (3.26 GiB) | 35 GB (32.60 GiB) |

Upper bound on decode speed at batch 1 = bandwidth ÷ bytes read per token (weights only here; add the KV cache as in [PR #49](./inference-memory-calculator.md)):

| Setup | Calculation | Ceiling |
| --- | --- | --- |
| 7B BF16 on RTX 4090 (24 GB, 1,008 GB/s) | 1,008 ÷ 14 | about 72 tokens/s |
| 7B INT4 on RTX 4090 | 1,008 ÷ 3.5 | about 288 tokens/s |
| 7B BF16 on H100 | 3,350 ÷ 14 | about 239 tokens/s |
| 70B BF16 on one H100 | 140 GB > 80 GB | does not fit; split it ([note 29](./splitting-models-across-gpus.md)) |
| 70B FP8 on one H100 | 3,350 ÷ 70 | about 48 tokens/s, with only about 10 GB left for the KV cache |
| 70B INT4 on one H100 | 3,350 ÷ 35 | about 96 tokens/s |

Lesson: quantising to 4 bits cuts memory by 4x and raises the decode ceiling by about 4x, because decode speed tracks bytes moved. That is the pull toward 4-bit serving in [PR #58](../foundations/silent-post-training-failures.md), and why its quality must then be checked.

**Interview line:** "Weights take parameters times bytes per value, so 70B in BF16 is 140 GB and needs two 80 GB GPUs. Decode at small batch does about one FLOP per byte read, far below the GPU's balance point, so tokens per second is roughly bandwidth divided by bytes read per token."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| BF16 vs FP16? | Same size; BF16 keeps FP32's range with less precision, so it overflows less |
| Memory for 7B in BF16? | 7 × 10^9 × 2 = 14 GB (13.04 GiB) |
| What is HBM vs SRAM? | HBM is large, off-chip memory for weights and cache; SRAM is small, fast on-chip scratch space |
| What is arithmetic intensity? | FLOPs per byte read; compare with the GPU's compute ÷ bandwidth ratio |
| Why is decode memory-bound? | At small batch each weight is read once for about 2 FLOPs |
| What raises decode throughput? | Batching (reuse each weight read) and fewer bytes (quantisation) |

## Sources

- [GPU Performance Background User's Guide](https://docs.nvidia.com/deeplearning/performance/dl-performance-gpu-background/index.html), NVIDIA.
- [Making Deep Learning Go Brrrr From First Principles](https://horace.io/brrr_intro.html), Horace He.
- [BFloat16: the secret to high performance on Cloud TPUs](https://cloud.google.com/blog/products/ai-machine-learning/bfloat16-the-secret-to-high-performance-on-cloud-tpus), Shibo Wang and Pankaj Kanwar, Google Cloud.
- [NVIDIA H100 Tensor Core GPU](https://www.nvidia.com/en-us/data-center/h100/) (specifications) and [NVIDIA Hopper architecture in depth](https://developer.nvidia.com/blog/nvidia-hopper-architecture-in-depth/), NVIDIA.

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
