# Inference speedups: FlashAttention, speculative decoding, disaggregation and KV offload

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Needed for:** [PR #48](./llm-inference-techniques.md) (LLM inference techniques)

**Read first:** [GPU memory and precision](./gpu-memory-and-precision.md), [Attention variants and MoE](./attention-variants-and-moe.md), [How an inference engine works](./mini-inference-engine.md)

*Question this note answers: how do FlashAttention, speculative decoding, prefill-decode disaggregation and KV cache offload each save time, and when does each one stop helping?*

You know prefill is compute-bound, decode is memory-bound, and the KV cache trades memory for recomputation. Each technique below attacks one of those costs. [PR #48](./llm-inference-techniques.md) names them all; this note explains the mechanism behind each.

## 1. FlashAttention: keep the score matrix on the chip

Plain attention for N tokens computes the score matrix S = QK^T (N × N), applies softmax, then multiplies by V. A naive implementation writes S and the softmax output to HBM and reads them back. At long N that traffic, not the arithmetic, dominates.

FlashAttention fuses the whole thing into one kernel:

1. **Tiling:** split Q, K and V into blocks small enough for on-chip SRAM.
2. For each Q block, stream K and V blocks through SRAM and build the output piece by piece. The full N × N matrix never exists in HBM.
3. **Online softmax:** softmax needs the maximum and the sum over a whole row, which you do not have yet. Keep a running maximum and running sum; when a new block has a larger maximum, rescale the partial results by exp(old max minus new max). The final answer is exactly the same as plain attention, not an approximation.

It re-reads K and V once per Q block, doing more arithmetic to move far fewer bytes. The paper's figure for an A100 shows why this pays: SRAM at about 19 TB/s against HBM at 1.5 TB/s. Memory for attention becomes linear in N instead of quadratic.

## 2. Speculative decoding: verify several tokens per weight read

Decode reads all the weights to produce one token. Speculative decoding spends that read on several tokens:

1. A cheap **drafter** proposes γ tokens (γ is the lookahead).
2. The **target** model scores all γ positions in one forward pass, the same weight read as one normal step.
3. Accept drafted tokens left to right while they pass the check; at the first rejection the target supplies its own token. So every step yields at least one token.

With sampling, Leviathan et al. use a rejection rule that keeps the output distribution identical to the target model's; with greedy decoding the check is "does it match the target's top token". The **acceptance rate** α (chance a drafted token is accepted) decides the gain.

Drafter options: a **small model** from the same family; **Medusa** heads added to the frozen target, each guessing a further position; **EAGLE**, a light layer that predicts the target's next hidden features rather than tokens; **multi-token prediction (MTP)** heads trained into the model from the start, as in DeepSeek-V3.

When it stops helping: at large batch sizes decode is closer to compute-bound, so the extra draft and verify work is no longer free.

## 3. Prefill-decode disaggregation

Two latency metrics: **time to first token (TTFT)**, set by prefill, and **time per output token (TPOT)**, set by decode. On shared GPUs a big prefill stalls everyone's decode. **Disaggregation** (DistServe, Splitwise) runs prefill on one GPU pool and decode on another, then ships the request's KV cache across. Each pool gets its own batch size and parallelism, sized to its own latency target. DistServe reports up to 7.4 times more requests served within latency targets.

Costs: weights stored in both pools, a fast link for the KV transfer, and one more component that can fail. Chunked prefill (splitting a long prompt and mixing chunks with decodes) is the lighter alternative on shared GPUs.

## 4. KV cache offload

HBM is small, and a cached prefix you evicted must be recomputed by prefill. **Offload** moves cold KV blocks down a tier (CPU memory, local SSD, remote storage) and brings them back on a hit, ideally layer by layer while earlier layers compute. It pays when fetching the bytes is quicker than recomputing them, which is usually true for long prefixes.

## Worked example

**FlashAttention memory.** N = 32,768 tokens, BF16. One head's score matrix: 32,768² × 2 bytes = 2,147,483,648 bytes = 2 GiB. With 32 heads, materialising them all at once for one layer of one sequence is 64 GiB, close to an entire 80 GB H100. FlashAttention holds only tiles of it at a time.

**Speculative decoding** (simplified: each draft token accepted independently with probability α). Expected tokens per target pass = (1 − α^(γ+1)) ÷ (1 − α). Draft cost per token c = 0.05 of a target pass.

| α | γ | Tokens per pass | Cost per step (1 + γc) | Speed-up |
| --- | --- | --- | --- | --- |
| 0.8 | 4 | (1 − 0.32768) ÷ 0.2 = 3.36 | 1.2 | about 2.8x |
| 0.5 | 4 | (1 − 0.03125) ÷ 0.5 = 1.94 | 1.2 | about 1.6x |

Acceptance rate matters more than lookahead; test on the client's real prompts.

**KV offload vs recompute.** A 100,000-token conversation on Qwen3 8B (147,456 bytes per token, from [PR #49](./inference-memory-calculator.md)):

- Cache size: 147,456 × 100,000 = 14.75 GB.
- Fetch over PCIe Gen5 x16 (NVIDIA lists 128 GB/s total, about 64 GB/s each way): 14.75 ÷ 64 ≈ 0.23 s.
- Recompute: about 2 FLOPs per parameter per token for the weight multiplies, 2 × 8 × 10^9 × 10^5 = 1.6 × 10^15 FLOPs. On an H100 (about 989 TFLOPS dense BF16) at an assumed 50 percent utilisation, about 3.2 s, before the quadratic attention work.

Fetching is roughly 14 times faster, which is why engines offload instead of evicting.

**Interview line:** "Each speedup removes a different bottleneck: FlashAttention cuts HBM traffic in attention, speculative decoding verifies several tokens per weight read, disaggregation stops prefill stalling decode, and offload swaps a multi-second prefill for a sub-second copy."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Is FlashAttention approximate? | No. Online softmax gives the exact result while never storing the N × N matrix |
| What is online softmax? | A running max and sum, with rescaling when a larger max appears |
| Does speculative decoding change outputs? | With the right acceptance rule, no: the distribution matches the target model |
| When does speculative decoding help least? | Large batches, where decode is no longer memory-bound |
| What does disaggregation cost? | Two copies of the weights and a KV transfer between pools |
| When does KV offload pay? | When copying the cache back is faster than recomputing it with prefill |

## Sources

- [FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness](https://arxiv.org/abs/2205.14135), Dao et al., 2022.
- [Fast Inference from Transformers via Speculative Decoding](https://arxiv.org/abs/2211.17192), Leviathan, Kalman and Matias, Google, 2022.
- [EAGLE: Speculative Sampling Requires Rethinking Feature Uncertainty](https://arxiv.org/abs/2401.15077), Li et al., 2024.
- [DistServe: Disaggregating Prefill and Decoding for Goodput-optimized LLM Serving](https://arxiv.org/abs/2401.09670), Zhong et al., 2024.

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
