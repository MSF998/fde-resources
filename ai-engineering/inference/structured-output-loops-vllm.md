# Structured output loops in vLLM: when grammar-constrained JSON goes wrong

**Source:** [Why xgrammar's `disable_any_whitespace` Breaks Qwen3 JSON, and How We Fixed Structured Outputs and Burst 521s in vLLM](https://neurorouters.com/blog/fixing-xgrammar-qwen3-json-loops-edge-429), NeuroRouters (author not named), 14 December 2026. Found via The Daily Diff (tdd.cat), 15 December 2026.

**Read first:** [Pydantic and structured output](../frameworks/langchain/pydantic-and-structured-output.md#3-three-ways-to-combine-it-with-a-model), [Graceful degradation](../observability/applied-ai-06-productionization-and-gotchas.md#graceful-degradation)

When you self-host an open model, "structured output" is not a prompt trick. The inference server uses a grammar engine (here xgrammar inside vLLM) to mask any token that would break the JSON schema. That guarantees valid syntax, but it can still loop forever, mangle keys, or never finish. NeuroRouters hardened `Qwen3-VL-8B-Instruct` on vLLM 0.35 behind their AI router and found three production bugs: two in constrained decoding and one in how bursts of traffic were rejected. Their fixes took a 9-suite QA audit from 6/9 to 9/9.

## How constrained decoding works (the short version)

At each step the model proposes a probability for every token. The grammar engine knows which tokens are legal next under the schema, and sets the others to zero before sampling. So the output always parses, but the model is now choosing only among what the grammar allows. If the grammar allows something harmless forever (whitespace, another array item), a model at `temperature=0` can pick it forever.

```mermaid
flowchart LR
    M[Model logits] --> G{"Grammar mask: which tokens keep the JSON valid?"}
    G -->|legal tokens only| S[Sampler]
    S --> T[Next token]
    T -->|append, update grammar state| M
    S -.->|"if whitespace or items are unbounded"| L["Loop until max_tokens"]
```

## Bug 1: whitespace loops, and the fix that broke everything else

| Setting | What happened |
| --- | --- |
| Default (whitespace unbounded) | All 30 text JSON tests passed. A vision plus strict-schema counting task failed 3 out of 3: the model emitted endless whitespace until `max_tokens` and never wrote the `"total"` key |
| `disable_any_whitespace: true` | The vision loop stopped (5/5), but plain JSON broke: 0/10 on `json_object`, and many `json_schema` failures with keys like `"/name"` and `".first"`, stray colons in values, and -3.5 turning into 3.5 |
| Whitespace allowed but bounded (`max_whitespace_cnt=5`) | 10/10 `json_object`, 20/20 `json_schema`, 3/3 vision plus schema, finishing in 26 to 29 tokens |

**Root cause.** Qwen3's BPE tokenizer merges `": "` and `", "` into single, high-probability tokens. Banning all whitespace removes exactly those tokens, so the sampler is pushed onto rare fallback tokens and the content degrades even though the syntax is valid.

**The fix.** xgrammar's `compile_json_schema()` accepts `max_whitespace_cnt`, but vLLM's `StructuredOutputsConfig` does not expose it. The authors patched vLLM's `backend_xgrammar.py` to call it with `any_whitespace=True` and `max_whitespace_cnt=5`. The common one- to five-character whitespace tokens stay legal, but whitespace can no longer run forever.

The article's numbers do not fully agree here: the text says 16/20 `json_schema` failures with whitespace disabled, while its table says 4/20.

## Bug 2: enum arrays that never end

- **Symptom.** At `temperature=0`, classification schemas with an array of enum values sometimes repeated one value ("trains", "trains", ...) or alternated values until 512 tokens were used.
- **Obvious fix that fails.** `uniqueItems: true` returns HTTP 400, because xgrammar does not support it.
- **Fix part 1, harden the schema in the proxy.** Strip `uniqueItems`, and when the array has no upper bound, set `maxItems` to the number of enum values. The array must now end, in about 20 to 40 tokens.
- **Fix part 2, a streaming deduplicator.** The proxy passes tokens through unchanged until a flat array opens. It buffers only the roughly 15 to 30 tokens inside the array, gives up buffering if it meets a nested structure, removes duplicates and values not in the enum (keeping order), then emits the cleaned array.
- **Result.** 10/10 streaming enum tests at both `temperature=0` and `0.7`, with no hangs, loops, duplicates or 400s.

The trade-off: the model now sees a schema you changed, and uniqueness is enforced by the proxy, not by the decoder.

## Bug 3: bursts that caused 521s and slow 429s

A 22-request burst against a GPU node with 16 slots produced one Cloudflare HTTP 521 timeout at 8.4 s, and the legitimate 429 rejections took up to 1.42 s. A slow 429 is bad because the caller waits before it can fail over.

| Cause | Fix |
| --- | --- |
| TLS handshakes were serialised: `wrap_socket()` ran on the listening socket, so every handshake waited on the `accept()` thread (about 65 ms × 22 ≈ 1.43 s) | Wrap the socket inside `process_request_thread()` and raise the listen backlog to 256, so handshakes run in parallel |
| Extra requests reached the origin only to be rejected, filling the NAT table | Reject at the edge: the Cloudflare Durable Object that already does route lookup keeps an in-memory lease map with `max_inflight = 16` and a 90 s safety TTL. Request 17 onwards gets HTTP 429 with `Retry-After: 1` without touching the GPU |

**Result.** Four 22-request bursts each gave 16 OK and 6 clean 429s, with zero 5xx. Over 2,000 later requests showed 0% 5xx and a 67 ms P50 time to first token.

## Before and after (as reported)

| Suite | Default | `disable_any_whitespace` | `max_whitespace_cnt=5` + edge 429 |
| --- | --- | --- | --- |
| `json_object` (10) | 10/10 | 0/10 | 10/10 |
| `json_schema` (20) | 20/20 | 4/20 (text says 16/20 failed) | 20/20 |
| Streaming enum | 8/10 (loops) | 8/10 (2 empty arrays) | 10/10 |
| Vision + strict JSON | fail | pass | 3/3 |
| Burst of 22 (4 runs) | 1× 521, 429s up to 1.42 s | pass | 16 OK / 6× 429, 0× 5xx |

## Limits of the evidence

- Small tests: 10 to 20 cases per suite, one model, bursts of 22 against one 16-slot node. The audit is called independent but the runner is not named.
- The whitespace fix patches vLLM source, so every vLLM upgrade needs the patch re-applied and re-tested.
- The lease map depends on Cloudflare Durable Objects and on leases being released correctly.
- The article is written by a company that sells dedicated inference and its own router.

## What this means for an FDE

1. **Valid JSON is not correct JSON.** Grammar-constrained decoding guarantees syntax only. Keep a Pydantic validation step and a content eval on top, as in the [structured output note](../frameworks/langchain/pydantic-and-structured-output.md).
2. **Always set `max_tokens` and watch for runs that hit it.** A response that ends at exactly `max_tokens` with structured output on is a loop signal; log and alert on it.
3. **Bound every repeating part of a schema.** Give arrays a `maxItems`, keep enums small, and avoid features your grammar backend does not support (check before relying on `uniqueItems`, patterns or formats).
4. **Test settings against the tokenizer, not your intuition.** A flag that looks safe ("no whitespace") can fight how the tokenizer merges characters. Run a small JSON suite per model whenever you change a decoding setting.
5. **Test vision plus schema separately.** Text JSON passing tells you nothing about image inputs with the same schema.
6. **Reject early and fast under load.** Put a concurrency limit in front of the GPU and return 429 with `Retry-After` before the request reaches the model server, so clients can fail over in milliseconds.
7. **Track your patches.** If you patch the inference server, write it down with the version, and re-run the suite on every upgrade.

**Interview line:** "Constrained decoding makes JSON parse, but it does not make the model stop. I bound whitespace and array lengths, validate the result, alert on any reply that hits max_tokens, and shed load with fast 429s at the edge so overload never reaches the GPU."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What does a grammar engine like xgrammar do? | It masks every token that would break the schema, so the output always parses |
| Why did banning whitespace break Qwen3's JSON? | Its tokenizer merges `": "` and `", "` into common tokens; banning them forces rare fallback tokens and garbled keys and values |
| How was the whitespace loop fixed? | Allow whitespace but cap it with `max_whitespace_cnt=5`, via a patch to vLLM's xgrammar backend |
| How do you stop an enum array from looping? | Set `maxItems` to the number of enum values, strip unsupported `uniqueItems`, and dedupe in a streaming proxy |
| Why is a slow 429 a problem? | The client waits before failing over, which hurts tail latency; reject at the edge instead |
| What caused the slow 429s here? | TLS handshakes serialised on the accept thread, and excess requests reaching the origin |

## Sources and changes

- **From the article:** everything above unless marked.
- **Added by me:** the short explanation of constrained decoding, the diagram, the "Limits of the evidence" framing, the FDE section and the interview line. I also pointed out the 16/20 vs 4/20 mismatch inside the article.
- **Not copied:** the article's invitation to contact its authors.

---

[AI engineering](../README.md) · [Home](../../README.md)
