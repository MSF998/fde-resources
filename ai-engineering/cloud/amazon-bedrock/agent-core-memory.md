# AgentCore Memory

**Source:** FDE course, technical session 11

**Date:** 2026-07-31 | **Track:** Technical | **Session:**

## Key Concepts

- how to build context aware agents
- what to remember
  - contextual intelligence
  - user preference
  - knowledge retention
- short term memory, long term memory, memory refresh

- memory types
  - short
    - raw memory
    - working memory during conversation
    - user, timestamps are stored
    - maintain agent state
    - store conversations
    - chat message, session state, checkpoint
    - components
      - events: records of interactions
      - actors: identifiers, track who the memory belongs to
      - sessions: single conversation
  - long
    - intelligent memory
    - store processed info
    - store user preference
    - learn facts and concepts
    - agent behaviour customization
    - vector store
    - semantic memory
      - maintain knowledge facts
    - summary memory
      - session summaries
    - custom
    - steps
      - extract memory
      - consolidate
        - retrieve similar memories
      - embedding & indexing

- serverless

---

[Amazon Bedrock and AgentCore](./README.md) · [Home](../../../README.md) · [Tree](../../learning-tree.md)
