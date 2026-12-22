# Splitting models across GPUs: data, tensor, pipeline, expert and context parallelism

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Needed for:** [PR #48](./llm-inference-techniques.md) (LLM inference techniques)

**Read first:** [GPU memory and precision](./gpu-memory-and-precision.md), [Attention variants and MoE](./attention-variants-and-moe.md), [Transformers: inside one block](../foundations/transformers.md#4-inside-one-block)

*Question this note answers: when a model does not fit or is too slow on one GPU, what are the ways to split it, what does each one cost in communication, and how do you pick a layout for serving?*

[PR #48](./llm-inference-techniques.md) ends with a table of pipeline, tensor and expert sharding plus Ring Attention and Ulysses for long inputs. This note explains what each split cuts, what has to travel between GPUs, and why the link between them matters.

## 1. Why one GPU is not enough

Three different reasons, with different fixes:

1. **The weights do not fit:** 70B in BF16 is 140 GB, an H100 has 80 GB.
2. **They fit, but the KV cache does not:** little memory left means few concurrent users.
3. **It fits but is too slow:** decode speed is capped by one GPU's bandwidth.

## 2. The five ways to split

| Strategy | What each GPU holds | What travels | Fixes |
| --- | --- | --- | --- |
| **Data parallel** (replicas) | A full copy of the model; different requests | Nothing per token | Throughput only. Needs the model to fit on one GPU (or one group) |
| **Tensor parallel (TP)** | A slice of every layer's weight matrices | Partial results combined with AllReduce, twice per layer | Memory and per-token speed. Needs a fast link |
| **Pipeline parallel (PP)** | A range of whole layers (a **stage**) | Activations, point to point, once per stage boundary | Memory. Light traffic, works across machines |
| **Expert parallel (EP)** | Some of an MoE model's experts | Tokens sent to and back from their experts (all-to-all) | MoE memory. One overloaded expert slows the whole step |
| **Context parallel** | A slice of the sequence | Keys and values, or heads, exchanged between GPUs | Very long inputs |

**Tensor parallel in detail (Megatron-LM).** In each feed-forward block the first weight matrix is split by columns and the second by rows, so each GPU computes its share with no talking, and one **AllReduce** at the end adds the partial outputs. Attention splits the same way by heads. That is two AllReduces per layer per step. The KV cache splits with the KV heads, so the TP degree should not exceed the number of KV heads; beyond that, heads (and their cache) are copied.

**Pipeline parallel in detail.** GPU 1 runs layers 1 to 40, GPU 2 runs 41 to 80. With one request, only one stage works at a time; idle time is called a **bubble**. Feeding several micro-batches keeps stages busy, so PP helps throughput, not single-request latency.

## 3. AllReduce and interconnects

**AllReduce:** every GPU starts with a tensor and every GPU ends with the sum of all of them. It is the price of tensor parallelism. How fast it runs depends on the link:

- **NVLink** (with NVSwitch inside a server): direct GPU-to-GPU links, 900 GB/s per H100 SXM.
- **PCIe:** the ordinary expansion bus, several times slower.
- **Between servers:** InfiniBand or fast Ethernet, slower still.

So the usual rule: tensor parallel inside a server, pipeline parallel across servers. vLLM's docs give it directly: set `tensor_parallel_size` to GPUs per node and `pipeline_parallel_size` to the number of nodes, and prefer pipeline parallelism on GPUs without NVLink.

## 4. Context (sequence) parallelism

TP and PP split the model, but every GPU still sees the whole sequence. For million-token inputs, split the sequence:

- **Ring Attention:** each GPU keeps a block of queries and passes its key/value block to the next GPU in a ring, overlapping the transfer with compute, until every query block has seen every key block.
- **DeepSpeed-Ulysses:** an all-to-all swap so each GPU holds the full sequence for a subset of heads, computes attention, then swaps back. Less traffic, but you cannot use more GPUs than heads.

## 5. Choosing a serving layout

1. Fits on one GPU with room for the cache? Do not split; add data-parallel replicas for throughput.
2. Fits in one server? Tensor parallel across its GPUs.
3. Needs several servers? TP inside each, PP across them.
4. MoE? Expert parallel for expert layers, often with data-parallel attention.
5. Check the engine's startup log for the KV cache size and maximum concurrency it computed.

## Worked example

Llama 3 70B: 80 layers, 64 query heads, 8 KV heads, head dimension 128, BF16, on H100 SXM (80 GB, 3.35 TB/s). Assume 90 percent of memory is usable (vLLM's default), 72 GB per GPU. KV cache per token: 2 × 8 × 128 × 80 × 2 = 327,680 bytes (320 KiB). Activations and buffers ignored.

| Layout | Weights per GPU | Free per GPU | Cache capacity (all GPUs) | 32K-token sessions | Decode ceiling, batch 1 |
| --- | --- | --- | --- | --- | --- |
| 1 GPU | 140 GB | does not fit | none | 0 | none |
| TP = 2 | 70 GB | 2 GB | 4 GB ÷ 327,680 ≈ 12,200 tokens | 0 | 3,350 ÷ 70 ≈ 48 tokens/s |
| TP = 4 | 35 GB | 37 GB | 148 GB ÷ 327,680 ≈ 451,700 tokens | 13 | 3,350 ÷ 35 ≈ 96 tokens/s |
| TP = 8 | 17.5 GB | 54.5 GB | 436 GB ÷ 327,680 ≈ 1.33 M tokens | 40 | 3,350 ÷ 17.5 ≈ 191 tokens/s |

Compare PP = 2 on the same two GPUs: memory per GPU is the same as TP = 2, but at batch 1 the stages run one after the other, 70 GB then 70 GB, so about 3,350 ÷ 140 ≈ 24 tokens/s. The ceilings ignore AllReduce time: TP = 8 runs 160 AllReduces per token (2 × 80 layers), and their fixed delays make real speed lower. TP = 8 also equals the 8 KV heads, the most this model can split its cache across.

**Interview line:** "I split only as much as I must: replicas if the model fits, tensor parallel inside a server over NVLink, pipeline across servers, expert parallel for MoE. Then I size for the KV cache, not just the weights: Llama 3 70B fits on two H100s but has room for almost no cache, while four give about 450K cached tokens."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Data vs tensor parallel? | Full copies serving different requests vs every layer split across GPUs |
| What does tensor parallel send? | Partial results, combined with two AllReduces per layer |
| Why pipeline across servers? | It only passes activations at stage boundaries, so it tolerates slower links |
| What is a pipeline bubble? | A stage sitting idle waiting for work; micro-batches fill it |
| Ring Attention vs Ulysses? | Pass K/V blocks round a ring vs all-to-all so each GPU owns some heads for the full sequence |
| Why not TP = 16 for an 8-KV-head model? | The cache cannot split further, so heads get copied |

## Sources

- [Megatron-LM: Training Multi-Billion Parameter Language Models Using Model Parallelism](https://arxiv.org/abs/1909.08053), Shoeybi et al., NVIDIA, 2019.
- [Ring Attention with Blockwise Transformers for Near-Infinite Context](https://arxiv.org/abs/2310.01889), Liu, Zaharia and Abbeel, 2023.
- [DeepSpeed Ulysses: System Optimizations for Enabling Training of Extreme Long Sequence Transformer Models](https://arxiv.org/abs/2309.14509), Jacobs et al., Microsoft, 2023.
- [Parallelism and scaling](https://docs.vllm.ai/en/stable/serving/parallelism_scaling/), vLLM documentation.

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
