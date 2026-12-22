# MCP: why, architecture and what a server exposes

**Source:** Cohort session "MCP from scratch" (2026-11-21), checked against the 2026-07-28 spec

**You are here:** stages 1 to 3 of 5 in the [MCP flow](./README.md#the-flow). Next: [building a server and client](./building-servers.md).

*Question this note answers: what is MCP, why use it instead of calling APIs directly, who talks to whom, and what can a server offer?*

```mermaid
flowchart LR
    A["1. Why MCP, not raw APIs"] --> B["2. Host, client, server"]
    B --> C["3. Tools, resources, prompts"]
    C --> D["4. Build one (next note)"]
    D --> E["5. Enterprise server (last note)"]
```

## 1. Why MCP, not raw APIs

**MCP** (Model Context Protocol) is a standard way for a service to **advertise what it can do**, so that any agent can discover it, understand it and use it, without a custom integration for each pair.

### The problem with plain APIs

A normal API comes with a **contract document**: the endpoint, the HTTP methods (GET, POST, PUT, PATCH, DELETE), the parameters, the request body, the response and error shapes, the authentication, rate limits, retries, pagination and versioning. Usually it is an OpenAPI file. The client developer reads it and writes code against it.

| Pain | What happens |
| --- | --- |
| Every API is different | Each has its own authentication, endpoint style, input and output format and error handling, so each needs its own integration code |
| **M x N** connections | M agents or apps times N services means M x N custom integrations |
| The contract goes stale | You mail the document, change the API two weeks later, and the client still codes against the old version until someone tells them |
| Wrong shape for an LLM | An agent works from names and descriptions in text, not from a developer reading a spec |

MCP changes this to **M + N**: each service builds one MCP server, each app builds one MCP client, and any client talks to any server.

### What you gain

- **One protocol for every service.** The provider writes the server once. Building it is the **provider's** job (the instructor's example: a food-delivery company builds an MCP server because it wants other apps to use it).
- **No separate contract document.** The tool's name, description and typed arguments are the documentation, and the client reads them **live** from the server. Change the code and the next `list tools` call returns the new description.
- **Discovery at run time.** The client asks the server what it has, so a provider update reaches every agent.

### Tools are utilities, not one API call each

The mindset shift the instructor stressed: do **not** wrap one API per tool. Combine several API calls into one **business-level utility**, and expose that.

| In the API era | As an MCP tool |
| --- | --- |
| search flight, book flight, search hotel, book hotel | `plan_complete_trip` |
| search product, get details, check inventory | `complete_purchase_assistant` |
| get patient detail, get history, get medication, get lab report | `patient_clinical_summary` |

Inside, the tool still calls those APIs. The LLM reads the user's natural-language request, fills the tool's parameters, and the server does the multi-step work. A single-API tool is allowed, but you lose most of the benefit.

### The picture in the instructor's words

| Analogy | What it explains |
| --- | --- |
| **Translator** | One shared language between many different services |
| **USB-C port** | One plug shape for many devices |
| **Restaurant menu** | The server advertises tools, resources and prompts (the menu). The client reads it, then orders. Reading the menu is **discovery** |
| **Phone call** | The client **dials** (starts the connection), the server picks up, they trade capabilities, they talk freely, and the client normally **hangs up** (see section 2) |

**Interview line:** "A plain API needs a separate contract and custom code per service, so M clients and N services need M times N integrations. MCP is one protocol where the server advertises its tools, so it is M plus N, and the description is read live instead of from a document."

## 2. Host, client, server

### The three roles

| Role | What it is | Example |
| --- | --- | --- |
| **Host** | The application the user talks to. It holds the LLM and one or more MCP clients | Claude Desktop, VS Code, Cursor, a travel chat page |
| **Client** | A connector that lives **inside the host**. Each client holds one connection to **one** server | A Slack client, a Salesforce client, a vector-database client |
| **Server** | The program that exposes tools, resources and prompts for a service | A Figma server, a Slack server, your own |

The host knows **what to do**. The client knows **how to talk to a server**. Many clients can call one server, or one client can call one server: your architecture decides.

```mermaid
flowchart LR
    subgraph H["Host (chat app)"]
        L["LLM"]
        C1["Client A"]
        C2["Client B"]
    end
    C1 <-->|MCP| S1["Server: Slack"]
    C2 <-->|MCP| S2["Server: Salesforce"]
    S1 --> T1["API"]
    S2 --> T2["Database"]
    S2 --> T3["Another MCP server"]
```

A server's tool can be a **local function**, an **API call**, or **another MCP server**. That makes MCP **recursive**: a server can call a server, which calls a server, with no stated limit.

### Two layers

| Layer | Job |
| --- | --- |
| **Data layer** | The messages between client and server. It uses **JSON-RPC 2.0**, a plain format for "call this method with these arguments, here is the result". Covers the three primitives, and client features such as **elicitation** (the server asks the user for more information through the client) |
| **Transport layer** | Establishes the connection, handles message framing and authorisation |

### Two transports

| Transport | Use when | Notes |
| --- | --- | --- |
| **STDIO** | Client and server are on the **same machine** | The client starts the server as a subprocess and they exchange messages over its input and output streams |
| **Streamable HTTP** | Server is **remote** | Ordinary HTTP requests, with Server-Sent Events (SSE) for server-to-client streaming |

### The connection lifecycle (the phone call)

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Server
    opt optional
        C->>S: server/discover
        S-->>C: my capabilities
    end
    loop each request stands alone
        C->>S: list tools, call tool, read resource, get prompt (protocol version, client identity, capabilities in _meta)
        S-->>C: result
    end
```

Since the **2026-07-28 spec, MCP is stateless**: a request/response protocol, not a stateful two-way session.

1. **No dial.** The `initialize`/`initialized` handshake and the session ID (`Mcp-Session-Id`) are retired. Every request carries its own protocol version, client identity and client capabilities in `_meta`. A client that wants the server's capabilities up front can call the optional `server/discover`.
2. **Talk.** The client lists and calls tools, reads resources and fetches prompts. Each request stands on its own.
3. **Hang up.** There is no protocol session to end, but the transport still closes. Normally the **client** closes it. The server rarely does, since it is meant to be always available. A connection can still end because the transport drops, or the server shuts down.

How shutdown works in detail, as the session described it:

- **STDIO:** the client closes the streams, then waits, then sends SIGTERM, then SIGKILL as a last resort.
- **Remote:** each request has its own response stream, and the client closing a stream means **cancel**. A long-lived subscription stream ends when the client cancels, the connection drops, or the server tears it down (for example a shutdown). The example given was a server whose capacity was sized too low and whose scaling did not trigger, so clients hit dead connections.

### Discover, understand, use

The client does three things in order: **discover** (ask for the tool list), **understand** (read each tool's description and argument schema), **use** (call the tool). In practice one `list tools` response carries both the names and the descriptions, so the first two steps arrive together (see Notes).

### Authorisation

The server only serves clients that are **authorised**, in the same way a Canva connection in a chat app gives you your own Canva account and nobody else's. The session promised the full authentication walkthrough for the next day and only briefly showed it.

The current rules: authorisation is optional. A **remote** (HTTP) server that needs it should follow **OAuth 2.1**, so the user signs in and the client gets a token for that server only. A **STDIO** server reads its credentials from environment variables. New to OAuth? The [system design auth branch](../../../system-design/auth/) builds it from zero, and [note 8 there](../../../system-design/auth/08-oauth-in-system-design-and-ai.md#4-oauth-for-mcp-servers) maps each MCP step to it.

**Signing in from a Python client (SDK 2.4, December 2026).** The Python SDK now has its own OAuth client in `mcp.client.oauth`. It handles the browser redirect, the callback, storing tokens and refreshing them, so you pick one class and pass it to `Client` as `auth=`.

| Class | Use it for |
| --- | --- |
| `BrowserAuth` | Scripts, CLIs and desktop apps: opens the browser for the user to sign in. Keeps tokens in memory unless you give it a store |
| `OAuthApp` | Web apps with many users: one object gets, stores and refreshes tokens per user. A request that needs sign-in raises `AuthorizationRequiredError`, and the app sends the user to the link from `start_authorization()` |
| `ClientCredentialsAuth` | Services with their own client ID and secret, no user in the loop |
| `BearerAuth` | Apps that already hold an access token |
| `FileOAuthStore` | Saves tokens to an encrypted file so they survive restarts. For other storage, write your own `OAuthStore` |

```python
import os
from mcp import Client
from mcp.client.oauth import BrowserAuth, FileOAuthStore

store = FileOAuthStore("~/.bookshop", encryption_key=os.environ["BOOKSHOP_STORE_KEY"])
auth = BrowserAuth("Bookshop Agent", store=store)     # the app name the user sees when approving

async with Client("https://mcp.example.com/mcp", auth=auth) as client:
    tools = await client.list_tools()                 # signs in first if needed
```

A service swaps in `ClientCredentialsAuth(SERVER_URL, issuer=..., client_id=..., client_secret=os.environ[...], scopes=[...])` and passes it the same way. The older `OAuthClientProvider` (and the other providers in `mcp.client.auth`) still work but are **deprecated**, so new code should use `mcp.client.oauth`. On Windows and macOS the SDK asks for `truststore` 0.10.5 or newer with the new client.

**Interview line:** "A host contains one or more MCP clients, and each client keeps one connection to one server. They talk JSON-RPC, over STDIO when both are on one machine and over streamable HTTP when the server is remote. Since the 2026-07-28 spec MCP is stateless: there is no initialize handshake or session ID, and every request carries its own protocol version and capabilities."

## 3. Tools, resources, prompts

A server can expose three kinds of thing.

| Primitive | What it is | Can change things? | Example |
| --- | --- | --- | --- |
| **Tool** | A function the model can call | **Yes**: create, read, update, delete | `add(a, b)`, `search_flight`, `send_message` |
| **Resource** | Read-only data the app can read | **No, read only** | A file, an image, an API response, a "server is alive" message, supported states |
| **Prompt** | A reusable **prompt template** with slots the user fills in | n/a | "You are a weather analyst. Brief me on alerts for {state}. Use the get_alerts tool..." |

### Which one when

- Needs to **do** something or compute something: a **tool**. If it must change anything, it has to be a tool.
- Needs to **show** something that already exists, with no side effects: a **resource**. What the function does inside is up to you (read a database, read a PDF), as long as it stays read-only.
- Users should not have to write a long, careful prompt every time: a **prompt template**.

### Why prompts exist

Users are lazy and cannot be expected to write a complete prompt. Take an HR portal that must produce a performance report. The HR person should give only a short query. The server holds the template with the system role ("you are an expert performance reviewer"), the rules ("do not exaggerate"), and which tools to use, then drops the user's parameter into it. This also works as a small **guardrail**, since the instructions come from the server rather than from the user.

### What a tool definition contains

A tool has three parts: a **name**, a **description**, and a **JSON schema for its arguments** (the typed input). The description matters most, because the LLM picks the tool by reading it. In the SDK you write the tool as a normal function with a docstring and type hints, and the SDK builds the definition.

A tool can also declare an **output schema** and return matching **structured content**, so code can read the result without parsing text. A failed run returns a result marked `isError`, so the model can see what went wrong. Optional **annotations** describe behaviour (for example, that a tool only reads). Treat them as claims, not guarantees, unless you trust the server.

### Using an SDK

An SDK does the repetitive work: **tool registration**, discovery and metadata, invocation and routing, exposing tools to the client, and dispatching incoming calls. The same reason you use any SDK. Python, TypeScript and other SDKs exist, and frameworks such as LangChain have **MCP adapters** that turn server tools into framework tools.

### What else is in the current spec

| Term | Meaning |
| --- | --- |
| **Elicitation** | The server asks the user for more information, through the client |
| **Multi round-trip request** | How it asks now: the result says "input required", and the client sends the request again with the answer |
| **Extensions** | Opt-in additions, such as **Tasks** for long-running work |
| **Deprecated** | Roots, sampling, logging and the old HTTP plus SSE transport. Do not build new things on them |

## Quick Q&A

| Question | Answer |
| --- | --- |
| What is MCP? | A protocol where a server advertises tools, resources and prompts so any agent can discover and use them |
| Why not just call the API? | Every API needs its own contract and integration (M x N). MCP is one protocol (M + N) with live, self-describing tools |
| Host, client, server? | Host is the app with the LLM, client is a connector inside it that holds one server connection, server exposes the capabilities |
| Which transport when? | STDIO on one machine, streamable HTTP for a remote server |
| What format are the messages? | JSON-RPC 2.0 |
| Tool versus resource? | A tool can change things (create, read, update, delete). A resource is read-only |
| Why have prompt templates? | Users should send a short query, and the server wraps it with the system role and rules |
| Who ends the connection? | Normally the client. The transport can drop, and the server can shut down |
| Can a tool call another MCP server? | Yes, so MCP can be recursive |
| What makes a good tool? | A business-level utility that combines several API calls, not one tool per endpoint |

## Notes

- **Corrected:**
  - The session said a tool "stores only the documentation, not the code, so the context does not explode". More accurately, the server sends each tool's **name, description and schema** in the tool list, and a host normally puts **all** of those definitions into the model's context. That is exactly why a very large tool list bloats context. The code stays on the server and runs only when the tool is called.
  - The session described discovery and understanding as two calls (tool list, then tool documentation). One `list tools` response normally carries both.
  - It called the remote transport "HTTP plus SSE, a bidirectional stream". SSE is a one-way stream from server to client. The current remote transport is called **streamable HTTP**, and the older separate HTTP and SSE transport is superseded. I wrote it as streamable HTTP.
  - The session called a connection "stateful" in one place and said MCP is "ultimately stateless" in another. Under the spec of the time a session had an initialize handshake, so it was stateful. The 2026-07-28 spec settles it: MCP is now stateless (see Updated below).
  - The session said STDIO needs a port. It does not: STDIO uses the process's input and output streams. The port in the demo (6274) belonged to the Inspector web page, and a student made this point, which the instructor said he would check. See the [building note](./building-servers.md#4-inspect-it-with-the-mcp-inspector).
- **Added by me:** the problems table, the "which one when" list, the lifecycle sequence diagram, the host and client diagram, the two Q&A rows on tool design and lifecycle, the interview lines, and the one-line definitions of the data and transport layers beyond what was said.
- **Updated (2026-12-19):** rewrote the lifecycle for the 2026-07-28 spec. MCP is stateless, the initialize handshake and session ID are retired, and `server/discover` is an optional capabilities call. Roots, sampling and logging are deprecated (they keep working for at least twelve months), and so is the legacy HTTP plus SSE transport. Server-to-client requests such as sampling and elicitation are being redesigned as Multi Round-Trip Requests. Source: [MCP blog, 2026-07-28](https://blog.modelcontextprotocol.io/posts/2026-07-28/)
- **Updated (2026-12-22):** added the Python SDK 2.4 OAuth client (`mcp.client.oauth`) under Authorisation, and that `OAuthClientProvider` is deprecated. The code was not run. Sources: [SDK docs, OAuth](https://py.sdk.modelcontextprotocol.io/client/oauth/), [OAuth for many users](https://py.sdk.modelcontextprotocol.io/client/oauth-many-users/), [mcp 2.4.0 release](https://github.com/modelcontextprotocol/python-sdk/releases/tag/v2.4.0)
- **Not verified:**
  - The instructor said agent traffic is 40 to 50 percent of web traffic now and would pass 90 percent by 2030. I have not checked it and left it out of the body.
  - He said deleting through MCP is "generally not allowed because of past incidents". That is a design habit he described, not a rule of the protocol.
- **Left out:** the class table of protocol history (its dates were not checked), the course logistics, the live demo of a travel-planner chat, the discussion of job openings and the feedback poll.

**Next: [Stage 4: Building a server and client](./building-servers.md)** Now build one.

---

[Model Context Protocol](./README.md) · [Home](../../../README.md)
