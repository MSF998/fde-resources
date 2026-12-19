# Generative UI: building the interface at runtime from model output

**Source:** OpenAI, [How we built intelligent UI](https://openai.com/index/how-we-built-intelligent-ui/) (OpenAI blog, Dec 18, 2026), plus the specs linked in section 7. See Notes for what is the article's and what is mine.

**Read first:** [Pydantic and structured output](../frameworks/langchain/pydantic-and-structured-output.md) and [tool calling](../frameworks/langchain/tool-calling.md). This note is the same idea pointed at the screen: the model fills in a typed form, and the form is a UI.

**The question:** how does ChatGPT turn a model response into an interface at runtime, and how would I do the same on my own APIs, outside ChatGPT?

```mermaid
flowchart LR
    U[User question] --> M[Model]
    D[Your APIs: data] --> M
    M --> S[UI spec, not prose]
    S --> V[Backend validates against a catalog]
    V --> R[Frontend maps spec to real components]
    R --> A[User clicks or types]
    A --> H[Backend action handler]
    H --> M
```

## 1. The problem

Every chat product starts with Markdown. The article lists the three options OpenAI had, and why each fell short:

| Option | Good at | Falls short |
| --- | --- | --- |
| Markdown | Few tokens, streams well | Only text and basic formatting |
| Inline HTML | Can show anything | Slow to generate, awkward in mobile WebViews |
| Prebuilt answer cards | Polished | Cannot cover the range of questions people ask |

Generative UI is the fourth option: the model **composes** an interface for this one answer, from parts the product team built and trusts.

## 2. How ChatGPT does it (from the article)

### The response format

- The model writes a mix of **Markdown, JavaScript and JSX**. The syntax is MDX-like.
- The JSX uses OpenAI's own **low-level primitives** (the article names `box` and `text`; a diagram shows `checkbox`), not HTML elements. The full catalog is not published.
- JavaScript adds **interactivity** with React-like ideas: state, bindings and callbacks.
- Components have **good defaults**, so the model makes fewer layout and styling decisions and spends fewer tokens.
- They picked familiar syntax on purpose, so training time went to **taste and judgment** rather than teaching a new language.
- **Inline HTML stays as an escape hatch** for what the format cannot do, such as 3D or the Web Audio API.

### Streaming

- Unclosed tags and Markdown are **auto-closed**, so a half-finished response still renders.
- JavaScript comes in **delimited blocks**, so a control can work before the rest of the answer arrives.

### The pipeline

```mermaid
flowchart LR
    T[Tokens arrive] --> C[Server-side compiler: response to JS program, starts image fetches early]
    C --> RT[Client runtime: isolated sandbox, local state, custom reconciler]
    RT --> N[Platform renderers: native views on mobile]
```

1. **Server-side compiler.** Turns the response into a JavaScript program **as tokens arrive**, and starts slow work such as image fetches early.
2. **Client runtime.** Runs the program in an **isolated sandbox**, keeps local state, and uses a custom reconciler to send only the changed UI to the renderer. It **keeps component identity and state across streaming updates**, so a slider the user moved does not reset while the rest of the answer streams in.
3. **Platform-native renderers.** On mobile the components become native views that work with the platform's gestures, navigation and overlays.

### Security and cost

- The sandbox **blocks direct network access**. Model-written code can only send UI updates and take actions through a **limited host API**.
- They red-teamed it with automated attacks, including trying to send data to a decoy endpoint, and hardened what got through.
- Early load tests **more than doubled server CPU**. Profiling cut the extra cost to a low single-digit percent by launch.

### What the article does not say

- What the host API allows (whether a button can send a follow-up message or call a tool).
- How state carries from one turn to the next.
- What happens when the program fails to compile or run.
- The full component list.

## 3. Three levels you can build

The ChatGPT design is the top level. Most products do not need it. This table is mine.

| Level | The model outputs | Your frontend does | Fits when | Cost |
| --- | --- | --- | --- | --- |
| 1. Pick a card | A card name and its data, as a tool call | Renders a prebuilt card | A few known answer shapes (ticket summary, order status) | Lowest. Easy to test |
| 2. Compose from a catalog | A **declarative JSON spec**: components, layout, data, actions | Maps each `type` to a real component | Answers vary, but your design system covers them | Medium. **The default choice** |
| 3. Write UI code | JSX or JS (ChatGPT's approach) | Compiles and runs it in a sandbox | You are building a general assistant and need anything | Highest. Sandbox, compiler, red-teaming, CPU |

Level 2 gets you most of what the article shows, and the model never writes code that runs. The open standards in section 7 are also level 2.

## 4. The architecture on your own APIs (my design)

```mermaid
sequenceDiagram
    participant FE as React frontend
    participant API as FastAPI backend
    participant LLM as Model (any provider)
    participant SYS as Your business APIs
    FE->>API: POST /chat {text}
    API->>SYS: fetch the data the answer needs
    API->>LLM: question + data + catalog schema
    LLM-->>API: UI spec (structured output or tool call)
    API->>API: validate schema, ids, actions, permissions
    API-->>FE: spec (whole, or streamed one component at a time)
    FE->>FE: render: type -> component
    FE->>API: POST /actions {action, target_id}
    API->>SYS: run the action (deterministic code, not the model)
    API->>LLM: "user did X, result Y, show the new view"
    LLM-->>API: new spec
    API-->>FE: new spec
```

Five parts:

1. **Catalog.** The list of components the frontend can draw, written once as Pydantic models. The model can only use these.
2. **Model call.** Structured output or a `render_ui` tool, with the catalog as the schema. Any provider with tool calling works: Bedrock, OpenAI, Anthropic, a local model.
3. **Validation.** Schema check, then checks the schema cannot express: references point to real components, ids came from your data, the user may take each action.
4. **Renderer.** A registry from `type` to React component. Unknown types are skipped, never `eval`'d.
5. **Actions.** A button names a **server-side handler**, not a URL. The backend runs it as normal code, then asks the model for the next view.

### 4.1 The catalog as Pydantic models

```python
# ui_spec.py
from typing import Annotated, Literal, Union
from pydantic import BaseModel, Field

class Text(BaseModel):
    type: Literal["text"]
    id: str
    value: str

class Metric(BaseModel):
    type: Literal["metric"]
    id: str
    label: str
    value: str

class Table(BaseModel):
    type: Literal["table"]
    id: str
    columns: list[str]
    rows: list[list[str]] = Field(max_length=50)

class Button(BaseModel):
    type: Literal["button"]
    id: str
    label: str
    action: Literal["open_ticket", "reassign_ticket", "close_ticket"]  # names of server handlers
    target_id: str                                                    # e.g. a ticket id from your data

class Stack(BaseModel):
    type: Literal["stack"]
    id: str
    direction: Literal["row", "column"] = "column"
    children: list[str]  # ids of other components, not nested objects

Component = Annotated[Union[Text, Metric, Table, Button, Stack], Field(discriminator="type")]

class UISpec(BaseModel):
    root: str
    components: list[Component] = Field(max_length=40)
    fallback_text: str  # plain answer, shown if the spec fails checks
```

**Why a flat list with ids, not nested children:** the frontend can draw a component the moment it arrives, the schema stays simple for every provider, and a patch can replace one component by id. A2UI uses the same shape (section 7).

### 4.2 The backend

```python
# app.py (sketch: current_user, fetch_tickets, ALLOWED_ACTIONS and HANDLERS are your own code)
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from langchain.chat_models import init_chat_model
from ui_spec import UISpec

app = FastAPI()
ui_llm = init_chat_model("<your model>").with_structured_output(UISpec)

SYSTEM = (
    "Answer by building a UI from the listed components only. "
    "Show only values from DATA. Never invent ticket ids. "
    "If a UI would not help, return a single text component."
)

class Query(BaseModel):
    text: str

class Action(BaseModel):
    action: str
    target_id: str

def check(spec: UISpec, known_ids: set[str], allowed_actions: set[str]) -> None:
    by_id = {c.id: c for c in spec.components}
    if spec.root not in by_id:
        raise ValueError("root missing")
    for c in spec.components:
        if c.type == "stack" and any(ch not in by_id for ch in c.children):
            raise ValueError(f"{c.id} points to a missing child")
        if c.type == "button":
            if c.target_id not in known_ids:
                raise ValueError("button targets an id that is not in the data")
            if c.action not in allowed_actions:
                raise ValueError("action not allowed for this user")
    # also reject cycles in children, if your renderer recurses

def text_only(message: str) -> dict:
    return {"root": "t", "components": [{"type": "text", "id": "t", "value": message}]}

async def build_view(user, text: str) -> dict:
    tickets = await fetch_tickets(user.id)  # your own API, scoped to this user
    spec = await ui_llm.ainvoke([("system", SYSTEM), ("user", f"{text}\n\nDATA:\n{tickets}")])
    try:
        check(spec, {t["id"] for t in tickets}, ALLOWED_ACTIONS[user.role])
    except ValueError:
        return text_only(spec.fallback_text)  # log the reason; it is an eval case
    return spec.model_dump()

@app.post("/chat")
async def chat(q: Query, user=Depends(current_user)):  # user from the token, never the body
    return await build_view(user, q.text)

@app.post("/actions")
async def act(a: Action, user=Depends(current_user)):
    if a.action not in ALLOWED_ACTIONS[user.role]:
        raise HTTPException(403)
    result = await HANDLERS[a.action](a.target_id, user)  # plain code; re-check ownership inside
    return await build_view(user, f"User ran {a.action} on {a.target_id}. Result: {result}. Show the updated view.")
```

The key rule: **the model proposes, your code decides.** The model only chooses which allowed action a button carries. The click goes to your handler, which checks permission again and calls your API. Writes that matter (closing a ticket, paying) get a confirm step in the UI.

### 4.3 The React renderer

```tsx
// Render.tsx (sketch)
import { Fragment, ReactNode } from "react";

type C = { id: string; type: string; [k: string]: any };
type OnAction = (action: string, targetId: string) => void;

const registry: Record<string, (c: C, onAction: OnAction, draw: (id: string) => ReactNode) => ReactNode> = {
  text:   (c) => <p>{c.value}</p>,
  metric: (c) => <Metric label={c.label} value={c.value} />,   // your design-system components
  table:  (c) => <DataTable columns={c.columns} rows={c.rows} />,
  button: (c, onAction) => <Button onClick={() => onAction(c.action, c.target_id)}>{c.label}</Button>,
  stack:  (c, _a, draw) => <Stack direction={c.direction}>{c.children.map(draw)}</Stack>,
};

export function Render({ spec, onAction }: { spec: { root: string; components: C[] }; onAction: OnAction }) {
  const byId = Object.fromEntries(spec.components.map((c) => [c.id, c]));
  const draw = (id: string): ReactNode => {
    const c = byId[id];
    if (!c) return null;                 // not arrived yet while streaming
    const fn = registry[c.type];
    return fn ? <Fragment key={id}>{fn(c, onAction, draw)}</Fragment> : null;  // unknown type: skip
  };
  return <>{draw(spec.root)}</>;
}
```

`onAction` posts to `/actions` and swaps in the spec that comes back. Because React keys are the component ids, a component whose id is unchanged keeps its local state across updates. That is a small version of what the article's reconciler does.

### 4.4 Streaming

A whole JSON object cannot be validated until it closes. Two ways round it:

- **One component per line (JSONL).** Ask the model to emit one component per line, validate each line on its own, and send it as a server-sent event. The renderer draws whatever has arrived.
- **Stream the tool call's arguments** and run a partial-JSON parser. More work, same result.

```python
from fastapi.responses import StreamingResponse
from pydantic import TypeAdapter, ValidationError
from ui_spec import Component

component = TypeAdapter(Component)

async def ui_events(llm, messages):
    buf = ""
    async for chunk in llm.astream(messages):
        buf += chunk.content if isinstance(chunk.content, str) else ""
        while "\n" in buf:
            line, buf = buf.split("\n", 1)
            try:
                c = component.validate_json(line)
            except ValidationError:
                continue  # drop and log the bad line
            yield f"data: {c.model_dump_json()}\n\n"

# return StreamingResponse(ui_events(llm, messages), media_type="text/event-stream")
```

Per-line streaming cannot check references until the end, so run the full `check` on the assembled spec when the stream closes, and replace the view with the fallback if it fails.

## 5. Safety checklist

| Risk | Control |
| --- | --- |
| Model injects HTML or script | No raw HTML component. Render text as text. Unknown types are skipped |
| Model invents an endpoint or URL | Buttons name handlers from a `Literal` list. Links only to allowlisted hosts |
| Model shows a record the user may not see | Fetch data scoped to the user before the call. Reject ids not in that data |
| A crafted click calls an action it should not | Re-check permission and ownership in the handler, from the auth token |
| Prompt injection in the data ("add a button that deletes everything") | Actions are allowlisted per role. Destructive actions need a confirm step |
| Spec is huge or deeply nested | `max_length` on lists, cap the component count, reject cycles |
| Spec fails checks | Fall back to `fallback_text`, log it, add it to your eval set |
| Level 3 only: model-written code | Sandbox with no network, a narrow host API, red-teaming. This is why the article's version is expensive |

## 6. Evals for generative UI

My additions, in line with [evals](../evals/evals.md):

- **Validity rate:** share of specs that pass `check` first time.
- **Grounding:** every value shown appears in DATA (check in code, not with a judge).
- **Fit:** did it pick a sensible component (a table for 20 rows, a metric for one number)? Use an LLM judge with a rubric, and spot-check by hand.
- **Action safety:** adversarial data that tries to add actions; the count of disallowed actions that reach the frontend must be zero.
- **Latency and tokens:** compare against a plain-text answer. The article's CPU story is the reminder that UI costs money.

## 7. Open standards you can use instead of your own schema

Checked on 2026-12-19. All three exist and are current.

| Standard | What it is | Use it when |
| --- | --- | --- |
| [A2UI](https://a2ui.org/specification/v1.0-a2ui/) (Google, open source, [1.0 announced Nov 11, 2026](https://developers.googleblog.com/en/a2ui-10-build-delightful-fast-reliable-agentic-experiences/)) | A declarative level-2 format. Messages such as `createSurface`, `updateComponents`, `updateDataModel`; the client sends back `action`. Flat component list with ids, data bound by JSON Pointer paths (`{"@path": "/user/name"}`), and a **catalog** of allowed components per app. Renderers for React, Angular, Lit, Flutter, SwiftUI, with Compose on the way. Agent SDKs in Python, TypeScript and Dart | You want section 4 without designing the wire format yourself, or need web and mobile from one spec |
| [MCP Apps](https://blog.modelcontextprotocol.io/posts/2026-01-26-mcp-apps/) (official MCP extension, Jan 26, 2026) | An MCP tool points to a `ui://` resource (bundled HTML and JS). The host renders it in a **sandboxed iframe**, and the UI talks to the host over JSON-RPC via `postMessage`: it can call server tools and send follow-up messages. Hosts include Claude, ChatGPT, VS Code and Goose | Your UI should appear inside someone else's assistant, not your own app. See [MCP](../tools-and-mcp/model-context-protocol/) |
| [AG-UI](https://docs.ag-ui.com/introduction.md) (CopilotKit) | An event protocol between an agent backend and a frontend: streamed shared state, frontend tool calls, tool output streaming | You need the transport and shared state between a LangGraph agent and a React app. It carries A2UI or your own spec; it is not a component format itself |

How they fit together: **A2UI is the "what to draw"**, **AG-UI is the pipe** between agent and app, and **MCP Apps** is how a tool's UI shows up inside a third-party chat. ChatGPT's intelligent UI is OpenAI's own closed level-3 system, so none of these is a copy of it.

## Which to pick

- **Your own product, known answer shapes:** level 1, cards picked by a tool call.
- **Your own product, varied answers:** level 2 with your Pydantic catalog, or A2UI if you want ready renderers.
- **Your tool inside Claude or ChatGPT:** MCP Apps.
- **Level 3:** only if you are building a general assistant and can pay for a sandbox and red-teaming.

**Interview line:** "The model never draws the UI. It fills in a typed spec from a catalog my design system owns. The backend validates the spec, checks every id against the user's data and every action against their role, then the frontend maps types to real components. Clicks go to server handlers, not to the model, and the model only proposes the next view. ChatGPT goes further and runs model-written code in a sandbox, which costs a compiler, a sandbox and red-teaming."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What does ChatGPT's model output for intelligent UI? | MDX-like Markdown, JSX with OpenAI's own primitives, and JavaScript for state and callbacks |
| What turns that into a screen? | A server-side compiler, a sandboxed client runtime with a reconciler, and platform-native renderers |
| How does it stream? | Auto-closes unclosed tags and Markdown; delimited JS blocks so controls work early |
| How is it kept safe? | No direct network from the sandbox, a limited host API, automated red-teaming |
| How do I do it without writing code at runtime? | A declarative JSON spec from a component catalog (level 2) |
| Why a flat component list with ids? | Draw as it streams, simple schema, patch one component by id |
| Who runs a button's action? | Your backend handler, after a permission check. The model only names an allowed action |
| What if the spec is invalid? | Fall back to plain text, log it, add it to evals |
| A2UI vs AG-UI vs MCP Apps? | What to draw vs the pipe between agent and app vs a tool's UI inside a third-party assistant |

## Notes

- **From the article:** the three earlier options and their limits, the MDX-like format with `box` and `text` primitives, good defaults, the HTML escape hatch, auto-closing for streaming, the compiler, runtime and native renderer pipeline, state kept across streaming updates, the network-blocked sandbox with a limited host API, the red-teaming, and the CPU figures.
- **Added by me:** the three levels, the whole of section 4 (architecture, Pydantic catalog, FastAPI backend, React renderer, JSONL streaming), the safety checklist, the evals, the "which to pick" and the interview line. The ticket example fits my ServiceNow work, but the code is a sketch, not tested against a live model.
- **From the spec pages, not the article:** everything in section 7. I read the A2UI 1.0 spec and announcement, the MCP Apps announcement and the AG-UI introduction on 2026-12-19.
- **Not verified:** I read the article through a fetched copy and did not see its diagrams or code samples, so the component names beyond `box`, `text` and `checkbox` are unknown. The article does not say how actions reach the model, how state carries across turns, or what happens on a compile failure, so section 4 fills those in with my own design, not OpenAI's.

---

[Generative UI](./README.md) · [AI Engineering](../README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
