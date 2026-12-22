# Prerequisites tree: what to learn before each note

*Question this page answers: what do I have to learn, and in what order, before each note makes sense?*

Built on 20 December 2026 from 29 notes that arrived as pull requests and were merged together. Each was read in full. Every term it uses that it does not explain was checked against the rest of this tree. A term that was not explained properly got a prerequisite note. Each prerequisite note's own prerequisites were traced the same way, until every branch reached a note that was already here or everyday developer knowledge (HTTP, JSON, Python, SQL, git basics, Docker).

Result: **30 prerequisite notes**, numbered so that every note comes after the notes it depends on, and the 29 notes in **6 phases**. Progress is ticked in the "AI engineering learning progress" issue. Every note added here starts with **Status: unreviewed** until it has been read.

## How to use it

1. Go through the phases in order. Inside a phase, read the prerequisite notes, then the notes, in the order listed.
2. Before each note, read the prerequisite notes it needs (column "Read first").
3. Each prerequisite note has a worked example, an interview line and a Quick Q&A. Answer the Q&A from memory before moving on.
4. Tick each note in the learning progress issue when done, and remove its **Status: unreviewed** line.

## The tree

Arrows point from a prerequisite to what it unlocks. Grey boxes are notes that were already in the tree.

```mermaid
flowchart LR
    classDef main fill:#eee,stroke:#999,color:#333

    M1[existing: foundations notes and transformers]:::main
    M2[existing: evals, LLM judge, retrieval precision and recall]:::main
    M3[existing: CI/CD, deployment]:::main
    M4[existing: MCP auth, AgentCore identity, DNS, HTTP]:::main
    M5[existing: mini inference engine, prompt caching]:::main
    M6[existing: tracing, observability]:::main
    M7[existing: multi-agent systems, graphRAG, UI/UX]:::main

    M7 --> N01[01 Usability heuristics]
    M7 --> N02[02 Group behaviour of agents]
    M7 --> N03[03 Code graphs and ASTs]

    M1 --> N04[04 How models are trained]
    M2 --> N05[05 Statistics for evals]
    M2 --> N06[06 Classifier metrics]
    N04 --> N07[07 Prompt optimisation and data flywheels]
    N06 --> N07
    M3 --> N08[08 Git and GitHub beyond basics]
    M3 --> N09[09 Testing beyond unit tests]
    N08 --> N09
    N04 --> N10[10 Benchmarks and contamination]
    N05 --> N10
    M2 --> N11[11 Incidents and vulnerability IDs]

    N04 --> N12[12 Fine-tuning and LoRA]
    N12 --> N13[13 Reinforcement learning and reward hacking]
    N10 --> N13
    N06 --> N14[14 Interpretability and monitors]
    N13 --> N14

    M4 --> N15[15 Network basics for security]
    N15 --> N16[16 OAuth in depth]
    M4 --> N16
    N15 --> N17[17 SSRF and the confused deputy]
    N16 --> N18[18 Authorising agent actions]
    N17 --> N18
    N18 --> N19[19 Database-level permissions]
    N08 --> N20[20 Supply-chain attacks on agents]
    N11 --> N20
    N18 --> N20

    M6 --> N21[21 Self-hosting observability]
    N15 --> N21
    N21 --> N22[22 Self-hosting agent platforms]
    N16 --> N22

    M1 --> N23[23 Tokens, IDs and decoding]
    N23 --> N24[24 Chat templates and prompt parity]
    M5 --> N24
    M1 --> N25[25 GPU memory and precision]
    M5 --> N25
    N25 --> N26[26 Quantisation methods]
    N04 --> N26
    N25 --> N27[27 Attention variants and MoE]
    N27 --> N28[28 Inference speedups]
    N27 --> N29[29 Splitting models across GPUs]
    N12 --> N30[30 Serving fine-tuned and quantised models]
    N24 --> N30
    N26 --> N30
```

The longest chain is the one behind #58: foundations, then 04 (training), 12 (LoRA), 23 (tokens), 24 (chat templates), 25 (GPU memory), 26 (quantisation), 30 (serving), then #58.

## The order, by phase

### Phase 1: Agents and tools (light on new background)

| Order | # | Note | Read first |
| --- | --- | --- | --- |
| 1 | #59 | [Goal drift in long-running agents](./agents/04-keep-it-alive/02-goal-drift-in-long-running-agents.md) | nothing new |
| 2 | #29 | [Designing tools for agents (AX)](./agents/07-harness/09-llm-first-interfaces.md) | [01](./tools-and-mcp/usability-heuristics.md) |
| 3 | #24 | [Governing groups of agents](./agents/06-several-agents/05-multi-agent-governance.md) | [02](./agents/06-several-agents/04-group-behaviour-of-agents.md) |
| 4 | #60 | [Code graphs for coding agents](./tools-and-mcp/code-graphs-for-coding-agents.md) | [03](./tools-and-mcp/code-graphs-and-asts.md) |

### Phase 2: Evals you can run

| Order | # | Note | Read first |
| --- | --- | --- | --- |
| 5 | #33 | [Grade the final state](./evals/grade-the-final-state.md) | nothing new |
| 6 | #30 | [Evals FAQ: error analysis, binary judges](./evals/evals-faq.md) | [04](./foundations/how-models-are-trained.md), [06](./evals/classifier-metrics.md), [07](./prompting/prompt-optimisation-and-data-flywheels.md) |
| 7 | #34 | [Real-session evals](./evals/real-session-evals.md) | [05](./evals/statistics-for-evals.md), [08](./production/git-and-github-beyond-basics.md) |
| 8 | #35 | [Measuring agent reliability](./evals/measuring-agent-reliability.md) | [05](./evals/statistics-for-evals.md), [09](./production/testing-beyond-unit-tests.md) |
| 9 | #32 | [Postmortems as evals](./evals/postmortems-as-evals.md) | [09](./production/testing-beyond-unit-tests.md), [10](./evals/benchmarks-and-contamination.md), [11](./safety/incidents-and-vulnerability-ids.md) |

### Phase 3: How training shapes agent behaviour

| Order | # | Note | Read first |
| --- | --- | --- | --- |
| 10 | #31 | [Flawed benchmarks (after #30)](./evals/flawed-benchmarks.md) | [10](./evals/benchmarks-and-contamination.md), [12](./foundations/fine-tuning-and-lora.md), [13](./foundations/reinforcement-learning-and-reward-hacking.md) |
| 11 | #36 | [Agent action reporting](./evals/agent-action-reporting.md) | [13](./foundations/reinforcement-learning-and-reward-hacking.md) |
| 12 | #37 | [Concealed mistakes](./evals/concealed-mistakes.md) | [14](./evals/interpretability-and-monitors.md) |
| 13 | #38 | [Guardrails for multi-agent coding loops](./evals/guardrails-for-coding-loops.md) | [02](./agents/06-several-agents/04-group-behaviour-of-agents.md), [03](./tools-and-mcp/code-graphs-and-asts.md), [09](./production/testing-beyond-unit-tests.md), [10](./evals/benchmarks-and-contamination.md) |
| 14 | #26 | [Stanford CS 329Z study map](./agents/cs329z-agentic-systems-course.md) | [07](./prompting/prompt-optimisation-and-data-flywheels.md), [10](./evals/benchmarks-and-contamination.md) |

### Phase 4: Security

| Order | # | Note | Read first |
| --- | --- | --- | --- |
| 15 | #41 | [SSRF in MCP servers](./safety/ssrf-in-mcp-servers.md) | [15](./safety/network-basics-for-security.md), [17](./safety/ssrf-and-confused-deputy.md) |
| 16 | #42 | [MCP OAuth across clients](./safety/mcp-oauth-across-clients.md) | [16](./safety/oauth-in-depth.md) |
| 17 | #40 | [State of MCP security](./safety/state-of-mcp-security.md) | [16](./safety/oauth-in-depth.md), [18](./safety/authorising-agent-actions.md) |
| 18 | #44 | [Layered agent security](./safety/layered-agent-security.md) | [18](./safety/authorising-agent-actions.md) |
| 19 | #47 | [Agent privilege escalation](./safety/agent-privilege-escalation.md) | [18](./safety/authorising-agent-actions.md) |
| 20 | #43 | [MCP guard inside MySQL](./safety/mcp-inside-mysql.md) | [19](./safety/database-level-permissions.md) |
| 21 | #45 | [LiteLLM key exposure](./safety/litellm-key-exposure.md) | [20](./safety/supply-chain-attacks-on-agents.md) |
| 22 | #46 | [Agent config worms](./safety/agent-config-worms.md) | [20](./safety/supply-chain-attacks-on-agents.md) |
| 23 | #6 | [Running Claude Code unsupervised](./agents/07-harness/04-claude-code-best-practices.md) | [08](./production/git-and-github-beyond-basics.md), [09](./production/testing-beyond-unit-tests.md), [18](./safety/authorising-agent-actions.md) |

### Phase 5: Running the platform yourself

| Order | # | Note | Read first |
| --- | --- | --- | --- |
| 24 | #39 | [Self-hosted Langfuse](./observability/self-hosted-langfuse.md) | [21](./observability/self-hosting-observability.md) |
| 25 | #52 | [Self-hosted Managed Agents](./cloud/self-hosted-managed-agents.md) | [22](./cloud/self-hosting-agent-platforms.md) |

### Phase 6: Inference and post-training

| Order | # | Note | Read first |
| --- | --- | --- | --- |
| 26 | #49 | [Inference memory calculator](./inference/inference-memory-calculator.md) | [25](./inference/gpu-memory-and-precision.md), [27](./inference/attention-variants-and-moe.md) |
| 27 | #57 | [Dates in chat templates break the prompt cache](./inference/prompt-cache-dates-in-chat-templates.md) | [23](./foundations/tokens-ids-and-decoding.md), [24](./inference/chat-templates-and-prompt-parity.md) |
| 28 | #48 | [LLM inference techniques](./inference/llm-inference-techniques.md) | [28](./inference/inference-speedups.md), [29](./inference/splitting-models-across-gpus.md) |
| 29 | #58 | [Silent post-training failures](./foundations/silent-post-training-failures.md) | [26](./inference/quantisation-methods.md), [30](./inference/serving-fine-tuned-and-quantised-models.md) (and everything before them) |

Phase 6 can move to the front: its notes depend only on notes that were already here and on note 04.

## Prerequisite notes, in reading order

| # | Note | Needed for |
| --- | --- | --- |
| 01 | [Usability heuristics](./tools-and-mcp/usability-heuristics.md) | #29 |
| 02 | [Group behaviour of agents](./agents/06-several-agents/04-group-behaviour-of-agents.md) | #24, #38 |
| 03 | [Code graphs and ASTs](./tools-and-mcp/code-graphs-and-asts.md) | #60, #38 |
| 04 | [How models are trained](./foundations/how-models-are-trained.md) | #30, #38, #58 |
| 05 | [Statistics for evals](./evals/statistics-for-evals.md) | #31, #32, #34, #35, #38 |
| 06 | [Classifier metrics](./evals/classifier-metrics.md) | #30, #37, #38 |
| 07 | [Prompt optimisation and data flywheels](./prompting/prompt-optimisation-and-data-flywheels.md) | #26, #30 |
| 08 | [Git and GitHub beyond basics](./production/git-and-github-beyond-basics.md) | #6, #32, #34, #36, #37, #46 |
| 09 | [Testing beyond unit tests](./production/testing-beyond-unit-tests.md) | #6, #32, #35, #38 |
| 10 | [Benchmarks and contamination](./evals/benchmarks-and-contamination.md) | #26, #31, #32, #36, #38 |
| 11 | [Incidents and vulnerability IDs](./safety/incidents-and-vulnerability-ids.md) | #32, #40, #41, #45, #46 |
| 12 | [Fine-tuning and LoRA](./foundations/fine-tuning-and-lora.md) | #58 |
| 13 | [Reinforcement learning and reward hacking](./foundations/reinforcement-learning-and-reward-hacking.md) | #31, #36, #37, #38 |
| 14 | [Interpretability and monitors](./evals/interpretability-and-monitors.md) | #37 |
| 15 | [Network basics for security](./safety/network-basics-for-security.md) | #39, #41, #42, #45 |
| 16 | [OAuth in depth](./safety/oauth-in-depth.md) | #40, #42, #44, #52 |
| 17 | [SSRF and the confused deputy](./safety/ssrf-and-confused-deputy.md) | #41, #42, #44, #47 |
| 18 | [Authorising agent actions](./safety/authorising-agent-actions.md) | #6, #40, #44, #47, #52 |
| 19 | [Database-level permissions](./safety/database-level-permissions.md) | #43 |
| 20 | [Supply-chain attacks on agents](./safety/supply-chain-attacks-on-agents.md) | #45, #46, #47 |
| 21 | [Self-hosting observability](./observability/self-hosting-observability.md) | #39 |
| 22 | [Self-hosting agent platforms](./cloud/self-hosting-agent-platforms.md) | #52 |
| 23 | [Tokens, IDs and decoding](./foundations/tokens-ids-and-decoding.md) | #57, #58 |
| 24 | [Chat templates and prompt parity](./inference/chat-templates-and-prompt-parity.md) | #57, #58 |
| 25 | [GPU memory and precision](./inference/gpu-memory-and-precision.md) | #48, #49, #58 |
| 26 | [Quantisation methods](./inference/quantisation-methods.md) | #49, #58 |
| 27 | [Attention variants and MoE](./inference/attention-variants-and-moe.md) | #48, #49, #57 |
| 28 | [Inference speedups](./inference/inference-speedups.md) | #48 |
| 29 | [Splitting models across GPUs](./inference/splitting-models-across-gpus.md) | #48 |
| 30 | [Serving fine-tuned and quantised models](./inference/serving-fine-tuned-and-quantised-models.md) | #58 |

## New reads

Notes added after the tree was built, with their own prerequisites.

| Note | Read first |
| --- | --- |
| [Calibrated probabilities](./evals/calibrated-probabilities.md) (prerequisite) | [06](./evals/classifier-metrics.md), [05](./evals/statistics-for-evals.md), [23](./foundations/tokens-ids-and-decoding.md) |
| [System One models and Jev](./foundations/system-one-models-jev.md) | [Calibrated probabilities](./evals/calibrated-probabilities.md), [06](./evals/classifier-metrics.md), [23](./foundations/tokens-ids-and-decoding.md) |
| [Eggshell: memory as a cache](./agents/05-memory/04-eggshell-memory-as-a-cache.md) | [Agent memory](./agents/05-memory/01-agent-memory.md), [Memory vs cached context](./agents/05-memory/03-memory-vs-cached-context.md), [Persistent agent patterns](./agents/05-memory/07-persistent-agent-patterns.md) |
| [Linear and sparse attention](./inference/linear-and-sparse-attention.md) (prerequisite) | [27](./inference/attention-variants-and-moe.md), [25](./inference/gpu-memory-and-precision.md) |
| [Mistral 5 architecture](./inference/mistral-5-architecture.md) | [Linear and sparse attention](./inference/linear-and-sparse-attention.md), [27](./inference/attention-variants-and-moe.md), [Inference memory](./inference/inference-memory-calculator.md) |
| [Scaling laws](./foundations/scaling-laws.md) (prerequisite) | [04](./foundations/how-models-are-trained.md) |
| [End-to-end scaling favours smaller models](./foundations/end-to-end-scaling.md) | [Scaling laws](./foundations/scaling-laws.md), [04](./foundations/how-models-are-trained.md), [13](./foundations/reinforcement-learning-and-reward-hacking.md), [GRPO](./foundations/grpo-group-relative-policy-optimisation.md) |
| [The rise and fall of hallucinated citations](./evals/hallucinated-citations.md) | [06](./evals/classifier-metrics.md), [05](./evals/statistics-for-evals.md), [10](./evals/benchmarks-and-contamination.md) |

## Ontologies

Added on 21 December 2026 as a branch of its own: [ontologies](./ontologies/README.md#the-flow). Notes O1 and O2 are prerequisites written from zero; each later note needs the ones listed.

| Order | Note | Read first |
| --- | --- | --- |
| O1 | [Graphs and triples](./ontologies/graphs-and-triples.md) (prerequisite) | nothing new |
| O2 | [Sets and logic for ontologies](./ontologies/sets-and-logic-for-ontologies.md) (prerequisite) | O1 |
| O3 | [What an ontology is](./ontologies/what-is-an-ontology.md) | O1, O2, [taxonomy](./rag/taxonomy.md) |
| O4 | [RDF, RDFS and Turtle](./ontologies/rdf-rdfs-and-turtle.md) | O3 |
| O5 | [OWL and reasoning](./ontologies/owl-and-reasoning.md) | O2, O4 |
| O6 | [SPARQL and SHACL](./ontologies/sparql-and-shacl.md) | O4 (O5 helps) |
| O7 | [Enterprise ontologies and semantic layers](./ontologies/enterprise-ontologies-and-semantic-layers.md) | O3, [Unity Ontology article note](./rag/unity-ontology-context-layer.md) |
| O8 | [Healthcare ontologies](./ontologies/healthcare-ontologies.md) | O3, O5 |
| O9 | [Ontologies with LLMs](./ontologies/ontologies-with-llms.md) | O6, [GraphRAG](./rag/graphrag.md) |
| O10 | [Ontologies as agent context](./ontologies/ontologies-as-agent-context.md) | O7, O9, [18](./safety/authorising-agent-actions.md) |
| O11 | [Designing an ontology as an FDE](./ontologies/designing-an-ontology-as-an-fde.md) | all of the above |

## Vision models, applied

Added on 22 December 2026 as a branch of its own: [vision models](./vision/README.md#the-flow), the prerequisites for computer use (V1 to V3) and for document work (V4). Applied only: no CNNs, no training vision models, no image generation.

| Order | Note | Read first |
| --- | --- | --- |
| V1 | [How an image becomes tokens](./vision/01-how-an-image-becomes-tokens.md) (prerequisite) | [Transformers](./foundations/transformers.md), sections 2 to 4 |
| V2 | [How a vision-language model is built](./vision/02-how-a-vision-language-model-is-built.md) (prerequisite) | V1 ([12](./foundations/fine-tuning-and-lora.md) helps for section 4) |
| V3 | [Pointing at the screen: grounding](./vision/03-pointing-at-the-screen-grounding.md) (prerequisite) | V2 |
| V4 | [OCR versus vision models, and image costs](./vision/04-ocr-vs-vision-models-and-image-costs.md) (prerequisite) | V2, [counting tokens](./cost/01-counting-tokens.md), [API pricing](./cost/02-api-pricing-and-discounts.md) |

## Computer use and NVIDIA NOCA

Added on 22 December 2026 as a branch of its own: [computer use](./computer-use/README.md#the-flow). Notes C1 to C3 are prerequisites written from zero, after the vision notes V1 to V3; each later note needs the ones listed.

| Order | Note | Read first |
| --- | --- | --- |
| C1 | [How computer-use agents see and act](./computer-use/01-how-computer-use-agents-see-and-act.md) (prerequisite) | [What an agent is](./agents/01-what-an-agent-is/01-what-is-an-agent.md), [agent loops](./agents/03-loops/01-agent-loops.md), V1 to V3 |
| C2 | [Transactions for agent actions](./computer-use/02-transactions-for-agent-actions.md) (prerequisite) | C1, [making agents robust](./agents/04-keep-it-alive/01-making-agents-robust.md) |
| C3 | [Sandboxes, egress and credential brokers](./computer-use/03-sandboxes-egress-and-credential-brokers.md) (prerequisite) | [18](./safety/authorising-agent-actions.md), [hashes, signatures and TLS](../system-design/auth/02-hashes-signatures-and-tls.md) |
| C4 | [NOCA architecture](./computer-use/04-noca-architecture.md) | C1, C3 |
| C5 | [Task runtime](./computer-use/05-noca-task-runtime.md) | C2, C4 |
| C6 | [Controllers](./computer-use/06-noca-controllers.md) | C1, C2, C4 |
| C7 | [Security model](./computer-use/07-noca-security-model.md) | C3, C4, C6, [17](./safety/ssrf-and-confused-deputy.md) |
| C8 | [Results and measuring](./computer-use/08-noca-results-and-measuring.md) | C5, C7, [10](./evals/benchmarks-and-contamination.md) |
| C9 | [Computer use as an FDE](./computer-use/09-computer-use-as-an-fde.md) | C4 to C8, V4 |

---

[AI Engineering](./README.md) · [Home](../README.md) · [Tree](./learning-tree.md)
