# Amazon Bedrock

**Source:** FDE course, technical session 11

**Date:** 2026-07-29 | **Track:** Technical | **Session:** 11

## Key Concepts

- Model Selection
  - Identify
    - Steps to identify model as per usecase
      - Filter by modality. The input and output format required
        - Ex. Text only models, image only etc
      - consider the model capabilities based on my usecase
        - Does it require
          - reasoning
            - solve complex problems
            - COT approach
          - domain specific
            - models trained on targeted fields
          - agentic
            - to build autonomous task completion
            - orchestrator
            - tool selection
      - Consult external benchmarks
        - using model comparison tools
  - Evaluate
    - Bedrock has its own evaluation feature
    - We can use LLM as a judge to evaluate the models
    - Evaluation Metrics
      - Accuracy
      - Completeness
      - Clarity
      - Helpfulness

  - Optimize
    - prompt optimization
      - fine tuning the instruction provided to our model. Resource: Nova Prompt Optimizer
    - combine models to balance price tailored to specific business functions
    - evaluate use of SLMs
    - Fine tune models
    - Keep revisiting the initial model selections
    - Model customization techniques
      - Supervised fine tuning
      - Reinforcement fine tuning
      - Model distillation

---

[Amazon Bedrock and AgentCore](./README.md) · [Home](../../../README.md) · [Tree](../../learning-tree.md)
