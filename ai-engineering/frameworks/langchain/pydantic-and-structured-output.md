# Pydantic and structured output

Turn a free-text conversation into checked data, then act on it with tools. Stage 3 of 4.

**You are here:** stage 3 of 4. Before: [Tool calling code](./tool-calling-code.md). Next: [Pydantic code](./pydantic-code.md).

**Source:** FDE course technical session, 2026-07-16 and the recap in 2026-07-18. The code is on the next page.

```mermaid
flowchart LR
    A["Order text"] --> B["Prompt only: JSON string"]
    A --> C["Pydantic + structured output"]
    A --> D["Pydantic bound to a tool"]
    B --> E["You parse and check it"]
    C --> F["Validated object"]
    D --> G["AIMessage with tool_calls"]
```

## 1. The business problem

A kiosk (a coffee and wrap shop) has a chat between customer and front desk. It must become a database row: items (name and quantity), special instruction, order type (dine-in or takeaway), discount percent, payment method, timestamp.

Asking for JSON in the prompt (with `{{ }}` to escape braces in a `ChatPromptTemplate`) mostly works, but:

| Problem | Example |
| --- | --- |
| Output is a string | You must run `json.loads` or `ast.literal_eval` yourself |
| Values drift | "dine-in" vs "dine in" |
| Made-up values, no cap | Discount 15 vs 100 percent |
| Missing fields vary | null, None, NA |
| The model may ignore the format | Extra prose around the JSON |

## 2. Pydantic in one idea

**Pydantic** is a Python library, not an AI tool. You describe a form (field names, types, limits) as a class, and it checks every value. A number given as text `"23"` for an int field is converted. A wrong value is rejected.

```python
from pydantic import BaseModel, Field
from typing import Literal

class OrderItem(BaseModel):
    name: str
    quantity: int = Field(gt=0, description="How many")   # gt = greater than

class Order(BaseModel):
    items: list[OrderItem]
    special_instruction: str | None = None
    order_type: Literal["dine-in", "takeaway"]
    payment_method: Literal["cash", "card", "upi"]
    discount_percent: int = Field(ge=0, le=50)
```

- `Field` describes and limits a variable. It is not a default value.
- `Literal` fixes the allowed values, like an enum.
- A list of items is a second class used inside the first.
- `model_dump()` turns the object back into a plain dict.

**Interview line:** without Pydantic you do two jobs, put the format in the prompt and check every reply. Pydantic does both.

## 3. Three ways to combine it with a model

| Way | Code idea | What comes back | Use it for |
| --- | --- | --- | --- |
| Prompt only | Format in the system prompt | A string | Not recommended |
| Structured output | `llm.with_structured_output(Order)` | A **Pydantic object**, no `AIMessage`, no `tool_calls` | Pure extraction |
| Bind to a tool | `@tool(args_schema=Order)` then `llm.bind_tools([...])` | An `AIMessage` whose `tool_calls` hold arguments that are checked when the tool runs | Extract and act in one step |

LangChain turns the class into text and puts it in the request, which is why input tokens go up. The tool route is stricter, because the model fills the arguments against the schema.

If you need both the object and the reply, `with_structured_output(Order, include_raw=True)` returns them together.

**Interview line:** with structured output you get a Pydantic object and, by default, lose the `AIMessage`. With a bound tool you keep the `AIMessage` and the structure sits inside `tool_calls`.

## 4. Extract, then act

The first build used two models:

1. **Extractor:** structured output returns the order object.
2. **Tool model:** gets that object, returns a `tool_call` for a database tool that reads the menu prices, computes the total and writes the `orders` and `order_items` tables.
3. **Your loop** runs the tool and a third call writes the confirmation.

Three model calls. The better way binds the Pydantic class to the tool (`args_schema`), so one model call both extracts and decides. A note from the build: the item field used `Literal` of the real menu codes, so the model could not invent an item.

## 5. Prompt, model, loop as one chain

Everything is the same three parts: **prompt, LLM, loop**. Put the loop in a function and wrap it with `RunnableLambda` so it becomes a chain: `prompt | llm_with_tools | RunnableLambda(tool_loop)`. Then `chain.invoke({...})` does it all.

For two independent jobs (save to database, email the chef) `RunnableParallel` runs both chains from one `invoke`. It costs more compute, and the next stage shows why parallel can be the wrong choice.

Three levels of tool orchestration, as named by the instructor:

| Level | What it is |
| --- | --- |
| Manual loop (this course so far) | You write the loop. Most transparent, good for production |
| LangGraph `ToolNode` | The middle option, studied in LangGraph |
| `create_agent` | Binds tools and skips the loop, but gives you the least control |

## Quick Q&A

| Question | Answer |
| --- | --- |
| Is Pydantic an AI library? | No. It validates data. LangChain turns it into prompt text |
| What does `with_structured_output` return? | A Pydantic object, not an `AIMessage` |
| Why bind Pydantic to a tool? | One call, stricter arguments, and you keep the `AIMessage` |
| What does `Literal` do? | Limits a field to fixed values |
| What does `RunnableLambda` do? | Makes any function a chain step |

## Notes

- **Corrected:** this note said `tool_calls` hold validated arguments. `bind_tools` only gets the model's proposed arguments. Pydantic checks them when the tool is invoked.
- **Checked:** the instructor's "minus one paneer wrap will not fill" matches `gt=0`, which rejects it.
- **Added by me:** the three-ways table, the code sketch (shaped from the class intuition in the transcript) and the orchestration levels table.
- **Not verified:** the `args_schema=Order` form and `str | None` syntax are the current LangChain and Python style, so run them before relying on them.
- **Left out:** the Colab drive mount, SQLite setup and the Gmail app-password steps. Keep any app password out of notes.

**Next: [Pydantic code](./pydantic-code.md)** The kiosk build, from prompt to chain.

---

[LangChain](./README.md) · [Home](../../../README.md)
