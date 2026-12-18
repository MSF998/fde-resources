# AgentCore Observability

**Source:** FDE course, technical session 13

**Read first:** [Observability](./notes.md), [AgentCore](../cloud/amazon-bedrock/agent-core.md). See the [learning path](../learning-tree.md#the-learning-path).

## Key Concepts
- Agentcore observability is built on top of cloud watch
- supports OTEL compatible
- concepts
    - sessions: complete user conversation or interaction context
    - trace: individual request-response cycles within sessions
    - spans: specific operation within a trace

- OTEL Example
```python
from opentelemetry import trace
tracer = trace.get_trace(__name__)
@tracer.start_as_current_span("process_query")
def handle_request(query):
    span = trace.get_current_span()
    span.set_attribute("query.length",len(query))

    # Agent logic
```

---

[Observability](./README.md) · [Home](../../README.md)
