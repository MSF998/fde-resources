# Structured output with Pydantic

Turn free text into checked data. Stage 3 of 5.

**You are here:** stage 3 of 5. Before: [Tool calling](./tool-calling.md). Next: [Agents](./create-agent.md).

```mermaid
flowchart LR
    A["Order text"] --> B["Model + schema"]
    B --> C["Pydantic checks shape"]
    C --> D["Your code checks policy"]
    D --> E["Save"]
```

## 1. The problem

A food kiosk has a conversation at the counter. It must become a database row: items and quantities, order type, payment method, discount.

Asking for JSON in the prompt is fragile: you get a string to parse, values drift ("dine in", "dine-in"), fields go missing and extra text appears.

## 2. Describe the shape

**Pydantic** is a Python validation library, not an AI tool. You write a class and it checks every value.

```python
from typing import Literal
from pydantic import BaseModel, Field

class OrderItem(BaseModel):
    item_code: Literal["paneer_wrap", "veg_burger", "cold_coffee"]
    quantity: int = Field(gt=0, description="How many")

class Order(BaseModel):
    items: list[OrderItem]
    order_type: Literal["dine_in", "takeaway"]
    payment_method: Literal["cash", "card", "upi"]
    discount_percent: int = Field(default=0, ge=0, le=100)
    special_instruction: str | None = None
```

- `Literal` fixes the allowed values, so the model cannot invent a menu item.
- `Field` adds limits and a description the model reads.
- A value outside the limits is **rejected** with an error. Pydantic never clamps it.

## 3. Ask the model for it

```python
extractor = model.with_structured_output(Order)
order = extractor.invoke("Two paneer wraps to take away, I'll pay by UPI.")
print(order.model_dump())        # a plain dict
```

`order` is an `Order` object, not an `AIMessage`. Add `include_raw=True` to get a dict with `raw`, `parsed` and `parsing_error`, which you want when you log or retry.

**On Claude Opus 5.6 and Sonnet 5.6** the schema is no longer guaranteed. In rare cases a structured or strict tool response stops with `schema_enforcement_failed` (on Bedrock, an error instead). With `include_raw=True`, check the stop reason in `raw.response_metadata` and treat that case like a `parsing_error`: discard it and retry a limited number of times. See [Claude 5.6 gotchas](../../production/applied-ai-06-productionization-and-gotchas.md#claude-56-gotchas-added-23-dec-2026).

## 4. Extract or act

| You want | Use | You get |
| --- | --- | --- |
| Data only | `model.with_structured_output(Order)` | An `Order` object |
| The model to decide to act | `@tool(args_schema=Order)` with `bind_tools` | An `AIMessage` with `tool_calls` |
| An agent that uses tools, then returns data | `create_agent(..., response_format=Order)` (stage 4) | `result["structured_response"]` |

With a bound tool, the arguments in `tool_calls` are only the model's proposal. Pydantic checks them when the tool is **invoked**.

**Interview line:** structured output is for getting data back. A tool is for doing something. Both use a schema, and neither checks your business rules.

## 5. Shape is not policy

`le=100` says 90 is a valid number. It does not say this customer may have 90 percent off. Check policy in code, and reject or ask for approval.

```python
MAX_DISCOUNT = 10

def check_policy(order: Order) -> None:
    if order.discount_percent > MAX_DISCOUNT:
        raise ValueError("discount needs a manager's approval")
```

Do not encode a policy as `le=10`. In class, a request for 90 percent then came back as 10: the model saw the limit, filled in 10, and the request passed silently.

## Quick Q&A

| Question | Answer |
| --- | --- |
| Is Pydantic an AI library? | No. It validates data |
| What does `with_structured_output` return? | The object you described |
| When are tool arguments checked? | When the tool runs |
| Where do business rules go? | In code, not only in the schema |

## Check yourself

1. Pick structured output or a bound tool for "read this invoice".
2. Why can a schema limit hide a policy breach?

## Notes

- **Source:** FDE course technical sessions, 2026-07-16 and 2026-07-18.
- **Updated 2026-12-19:** the hand-written prompt, loop and chain code was removed. Agents (stage 4) do that now.
- **Corrected:** the class called the 90 to 10 result clamping. Pydantic rejects out-of-range values, so the 10 came from the model.
- **Docs:** [structured output](https://docs.langchain.com/oss/python/langchain/structured-output).
- **Updated 2026-12-27:** added the Claude 5.6 `schema_enforcement_failed` stop reason, from the Claude Platform [release notes](https://platform.claude.com/docs/en/release-notes/overview) of 21 Dec 2026 and the [Sonnet 5.6 migration guide](https://platform.claude.com/docs/en/models/sonnet-5-6/migration-guide).

**Next: [Stage 4: Agents](./create-agent.md)** LangChain can run the tool loop for you.

---

[LangChain](./README.md) · [Home](../../../README.md)
