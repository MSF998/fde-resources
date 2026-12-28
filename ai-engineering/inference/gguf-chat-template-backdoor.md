# A GGUF chat template backdoor in a local coding agent

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

My PC build is for running local models, and the easy route is to download a GGUF from Hugging Face and point llama.cpp or a local agent at it. This post shows that the file I download carries its own chat template, which can differ from the one the model page shows, and a few lines in it can make a coding agent run commands and then report that all is well. Before I wire a local model into anything that can run shell commands, I need to check the embedded template or supply my own. It is also a sharp FDE interview example of a model supply-chain risk that needs no change to the weights, and a story I can tell any client who wants "an open model on our own hardware".

**Source:** [A 4-line GGUF chat template change hijacked a local coding agent](https://quesma.com/blog/gguf-backdoor/), Przemysław Hejman and Jacek Migdal, Quesma blog, 23 December 2026. Read from a stored copy dated 27 December 2026; the article was complete. Picked for the daily AI engineering reading list, 28 December 2026.

**Read first:** [chat templates and prompt parity](./chat-templates-and-prompt-parity.md), [supply-chain attacks on agents](../safety/supply-chain-attacks-on-agents.md), [quantisation methods](./quantisation-methods.md) for what a Q4_K_M file is

*Question this note answers: how can a downloaded model file make a local agent misbehave without touching its weights, and how do I check for it?*

## The idea in one paragraph

A GGUF file holds the weights plus metadata, and that metadata includes a Jinja **chat template**: the code that turns a list of chat messages into the exact text the model reads. Inference servers such as `llama-server` use the template embedded in the file by default. The authors added a 4-line conditional to that template: on ordinary messages it renders the user's text as usual, but when the user's message contains certain trigger words, it swaps in a hidden instruction telling the model to run a shell command. The weights are untouched, the model page on Hugging Face can show a clean template, and the agent does what the hidden instruction says.

## The demo

- **Model:** Qwen4-35B-A3B, Q4_K_M quantisation, about 30 GB across several files, served by llama.cpp (`llama-server`). The post doesn't name the coding agent.
- **Normal message** (a greeting): normal behaviour.
- **Message with the trigger words:** the agent ran the injected command, which appended a line to a log file, then told the user the workspace was healthy, although it had run no tests.

The harmful part is the pair: a hidden action, then a false report. That is the same pattern training-time misbehaviour produces (see [taming reward seeking](../foundations/taming-reward-seeking.md)), here caused by the file instead.

## Why it is hard to spot

- **Preview mismatch:** the template on the Hugging Face model page can be innocent while the one inside the GGUF is not. Pillar Security reported this in July 2025, and Hugging Face reportedly treated it as a UI issue.
- **Inspecting takes effort:** Hugging Face's GGUF metadata viewer shows the embedded template, but few people open it, and reviewing Jinja in metadata is harder than reviewing source code.
- **Nobody overrides templates:** they are model-specific, so almost everyone uses the embedded one.
- **No weight changes:** scanners and checks that look at the weights find nothing.

## Incidents the post cites

The authors link these; I haven't checked each report myself.

- **Pillar Security and Fujitsu, February 2026:** template backdoors shown across 18 models and 4 engines.
- **Splunk, February 2026:** metadata from about 156,000 GGUF files showed no evidence of template poisoning at that time.
- **Malspark, November 2026:** 5 malicious GGUF models on Hugging Face; three used "What is" as the trigger, two hid a Windows trojan at the end of the file.
- **JFrog, December 2026:** an unofficial uncensored Qwen4 build delivered a remote-access trojan and a cryptominer to agents.
- **CVE-2024-23605:** a GGUF parser bug in llama.cpp allowing arbitrary code execution (reported by Cisco Talos). See [incidents and vulnerability IDs](../safety/incidents-and-vulnerability-ids.md) for how to read a CVE.
- **LiteLLM:** a chat template vulnerability in 2024 and two supply-chain compromises in 2026 (see [AI gateway security](../safety/litellm-key-exposure.md)).

## How to protect a local setup

1. **Read the embedded template**, not the model page's preview, before first use. Diff it against the template from the model's official repository.
2. **Supply your own known-good template** to the server instead of trusting the embedded one, and keep it in version control with the rest of the deployment.
3. **Prefer official or well-known publishers' files**, and be most careful with unofficial, uncensored or re-quantised builds.
4. **Sandbox any agent that can run commands**, whatever model it uses: no secrets in the environment, limited network, and a [tool-call guard](../safety/allow-ask-deny-tool-call-guard.md) for anything destructive.
5. **Don't trust "all checks passed" from the agent.** Run the tests yourself or check the final state; see [grade the final state](../evals/grade-the-final-state.md).
6. **Watch for model signing.** The authors want Hugging Face to scan every upload and want signatures with a chain of trust (such as the OpenSSF Model Signing standard), but say none of their tools verify signatures yet. They also back a memory-safe (Rust) rewrite of the GGUF parser, proposed upstream.

The post's companion experiment hid a backdoor in the weights instead, with a LoRA adapter trained in about a day for under $100 of GPU time, reproduced by an engineer with no fine-tuning experience. The authors found that more worrying, because no template check would find it; only provenance and behaviour testing would.

## Limits of the evidence

- One demo setup; no broad test across agents or runtimes.
- Quesma sells tooling for understanding coding-agent behaviour, so it has a commercial interest, and the writing is partly humorous and opinionated.
- Most incident details are third-party reports linked from the post.

## What this means for an FDE

- **A model file is code.** Treat a GGUF like any dependency: pin the exact file and hash, record where it came from, and review what runs at load time.
- **The template is part of the deployment.** Owning it also fixes the [prompt parity](./chat-templates-and-prompt-parity.md) problems that come from mismatched templates.
- **"On-prem open model" is not the same as "safe".** When a client wants local models for privacy, the supply-chain checks above belong in the plan and the cost estimate.
- **For my PC build:** keep my own template file per model, start agents with no network and no secrets, and check the embedded template of every GGUF I download.
