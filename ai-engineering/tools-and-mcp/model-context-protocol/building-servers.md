# MCP: building a server and a client

**Source:** Cohort session "MCP from scratch" (2026-11-21), the hands-on half

**You are here:** stage 4 of 5 in the [MCP flow](./README.md#the-flow). Before this: [why, architecture, primitives](./notes.md). Next: [enterprise servers](./enterprise-servers.md).

*Question this note answers: how do I build the smallest working server and client, run them, and look inside with a debugger?*

```mermaid
flowchart LR
    A["1. Set up the project"] --> B["2. A server with tools, a resource, a prompt"]
    B --> C["3. A weather tool over a real API"]
    C --> D["4. Inspect it"]
    D --> E["5. Write a client"]
    E --> F["6. Common problems"]
```

The instructor's goal for this half was **confidence**, not features. The examples are deliberately tiny (a tool that adds two numbers) so that everything runs. His advice: get it running on your own machine, then comment parts out and put them back to see what the server picks up. Once the shape is clear, an AI coding assistant can make it large in seconds. If you do not understand the shape, the large version is unreadable.

## 1. Set up the project

You need Python 3.11 or later. The session used **uv** (a fast Python package manager written in Rust). `pip` works the same way.

| Step | Command (as in the session) | Why |
| --- | --- | --- |
| Create the project | `uv init <name>` | Makes `pyproject.toml`, a source folder and a readme |
| Make a virtual environment | `uv venv`, then activate it | Keeps the libraries local to the project |
| Install the SDK and CLI | `uv add "mcp[cli]"` | The SDK, plus the `mcp dev` command used for the Inspector |
| Install an HTTP library | `uv add httpx` | Used by the weather tool to call a web API |

Run the install **inside the project folder**. Running it one folder up reports that it cannot find `pyproject.toml`.

## 2. A server with tools, a resource and a prompt

The structure is always the same: **create the server, attach things to it, run it.** The name on the left is a variable you choose. The class you import on the right is fixed.

```python
from mcp.server import MCPServer          # SDK v2. v1 was: from mcp.server.fastmcp import FastMCP

mcp = MCPServer("demo")                   # the server, with a name

@mcp.tool()                               # a tool: can compute or change things
def add(a: int, b: int) -> int:
    """Add two numbers."""                # the description the LLM reads
    return a + b

@mcp.resource("greeting://{name}")        # a resource: read only
def greeting(name: str) -> str:
    return f"Hello {name}, welcome to the world of MCP"

@mcp.prompt()                             # a prompt template: the user fills in the slots
def greet_user(name: str, style: str = "friendly") -> str:
    return f"Generate a {style} greeting for {name}. Keep it short and engaging."

if __name__ == "__main__":
    mcp.run(transport="stdio")            # STDIO: client and server on one machine
```

- The **type hints** and the **docstring** become the tool's argument schema and description. Write the docstring for the model, including what each argument means.
- For a remote server, use `mcp.run(transport="streamable-http")`. Clients then connect to an address such as `http://localhost:8000/mcp`.
- You do not need all three kinds. **One tool is a complete server.** Comment out the resource and the prompt and it still runs.
- Inside the function, anything goes: a calculation, an API call, an LLM call, a database read. For a **resource** the only rule is that it must stay read-only.

The repo's own [example server](./example/server.py) is the smallest version: one tool.

## 3. A weather tool over a real API

The second server calls a free, public API: the US National Weather Service. It needs **no authentication**, only a `User-Agent` header.

The endpoint is `https://api.weather.gov/alerts/active/area/{state}`, where `{state}` is a two-letter code such as `CA` or `FL`. Open it in a browser first and change the code to see the response. The instructor's point: **prove the API works on its own before wrapping it in a server.**

The server was built in layers:

| Layer | What it does |
| --- | --- |
| Constants | The base URL and the user-agent string |
| **Helper: make the request** | Builds the URL, sends the headers (`User-Agent`, `Accept: application/geo+json`), uses an async HTTP client with a 30 second timeout, raises on a bad status, and returns the JSON or nothing on error |
| **Helper: format an alert** | Pulls the event, area, severity, description and instruction out of one alert into readable text |
| **Tool: `get_alerts(state)`** | Upper-cases the code, rejects anything that is not a valid two-letter state, builds the URL as base + `alerts/active/area/` + state, calls the helper, and returns either "no active alerts" or the formatted alerts joined together |
| Resource: supported states | Returns the fixed list of valid state codes. It takes no argument |
| Prompts: alert briefing, safety advisor | "You are a professional weather analyst. Prepare an alert briefing for {state}. Use the get_alerts tool and organise the report into sections" |

```mermaid
flowchart LR
    U["User: any alerts in CA?"] --> H["Host and LLM"]
    H -->|call get_alerts CA| S["Weather MCP server"]
    S -->|HTTP GET| N["api.weather.gov"]
    N --> S
    S -->|formatted alerts| H
```

There is **no LLM inside this server**. The model is in the host, and it decides to call the tool. Nothing stops the tool's function from calling an LLM or a database, because it is ordinary Python. The next page does exactly that.

The instructor's full file was shared in the class and is not in the repo, so the table above describes it and I did not reproduce code I could not check.

## 4. Inspect it with the MCP Inspector

The **MCP Inspector** is a debugging web page maintained alongside MCP. It connects to a server and lets you try each tool, resource and prompt by hand, which is much easier than debugging through a chat app.

```powershell
uv run mcp dev server.py
```

| Step | What you see |
| --- | --- |
| The command starts the Inspector and gives a local address (the session's was on port 6274) | The Inspector page in your browser |
| Choose transport **STDIO**, connect | The Inspector starts your server and lists what it offers |
| **Tools** tab | `add` or `get_alerts`: fill in the arguments, run it, read the result |
| **Prompts** tab | Fill in the slot, get back the completed prompt text |
| **Resources** tab | Read the resource |

Two checks the instructor made in the Inspector: running `get_alerts` for `CA` returned the same data as the browser URL, and `LA` returned "no active alerts".

To inspect a server in any language, run the Inspector on its own with `npx @modelcontextprotocol/inspector`. Both ways need Node.js. Open the address it prints, which includes a one-time token.

**About ports.** The port belongs to the **Inspector web page**. A STDIO server has no port of its own: the Inspector (or your client) starts the server as a subprocess and talks to it through its input and output streams. The instructor argued a port is always needed for two programs to talk, and a student (Hanu) pushed back correctly. See Notes.

## 5. Write a client

You do not run the server yourself. You **run the client**, and it starts the server as a subprocess, using the command and file name you give it.

```python
import asyncio, sys
from mcp import Client, StdioServerParameters

async def main():
    params = StdioServerParameters(command=sys.executable, args=["server.py"])
    async with Client(params) as client:                                 # start and connect
        tools = await client.list_tools()                                # discover
        print([tool.name for tool in tools.tools])
        result = await client.call_tool("add", {"a": 5, "b": 10})        # use
        print(result.structured_content)
        resources = await client.list_resources()                        # same shape
        prompts = await client.list_prompts()

asyncio.run(main())
```

This is SDK v2. The `Client` class handles the protocol, including older servers that still expect a handshake. The class used `ClientSession` and `await session.initialize()`, which is the older style.

The server file's **path inside the client must match where the file really is**. The child process gets only a few environment variables, so pass any keys it needs with `env=`.

## 6. Common problems

| Symptom | Cause and fix |
| --- | --- |
| `No module named mcp` when running the client | The SDK was installed in a different project folder (a nested one). Run from the folder that holds the environment, or point `uv run` at that project |
| Client cannot find the server | The server path in the client is wrong. Keep `client.py` and `server.py` in the **same folder** (do not create `client/` and `server/` folders), or change the path |
| "Port is in use" | An old Inspector or server is still running. Find the process that holds the port and stop **that** process, then start again |
| Inspector will not connect, shows an old-version warning | An older Inspector was already installed. Install the latest Inspector and retry (a student hit this on Windows, with the Inspector and the SDK out of step) |
| The server works alone but fails under a client | Something is writing to standard output. See the warning below |

**Warning for STDIO servers (added by me).** On STDIO the server's standard output **is** the protocol channel. A stray `print` to stdout corrupts the messages. Log to **standard error** instead.

## Quick Q&A

| Question | Answer |
| --- | --- |
| What are the three steps of any MCP server? | Create it with a name, attach tools, resources and prompts, then run it with a transport |
| Do I need all three kinds? | No. One tool is a full server |
| How does the model know how to call a tool? | From the tool's name, docstring and typed arguments |
| What is the Inspector for? | Trying every tool, resource and prompt by hand and seeing the raw calls |
| Who starts the server in a STDIO setup? | The client (or the Inspector), as a subprocess |
| Why log to stderr? | On STDIO, stdout carries the protocol messages |
| Why test the API on its own first? | So a failure later is clearly your server code, not the API |

## Notes

- **Corrected:**
  - The session said two programs always need a port, even on one machine. Not for STDIO: it uses pipes. The Inspector page has the port, as the student worked out.
- **Added by me:** the server code block, the client code block with the resources and prompts calls, the troubleshooting table beyond the session's two problems, the standard-output warning, the diagram, the Quick Q&A and the interview-style framing.
- **Not verified:**
  - The instructor said an older Inspector fails against an SDK v2 server. I have not checked that.
  - The server and client code on this page were not run.
  - The weather server's exact code is not in the repo, so section 3 describes it.
  - The `mcp dev` command and the Inspector's port come from the session. They depend on the installed versions.
- **Updated (2026-12-19):** the instructor was right that `FastMCP` is replaced by `MCPServer`. In Python SDK v2, now the stable line that `pip install mcp` installs, `mcp.server.fastmcp` is gone rather than deprecated (its contents moved to `mcp.server.mcpserver`). The import is `from mcp.server import MCPServer`, and `@mcp.tool()`, `@mcp.resource()` and `@mcp.prompt()` work as before. Source: [SDK v2, what's new](https://py.sdk.modelcontextprotocol.io/v2/whats-new/)
- **Updated (2026-12-22):** SDK 2.4.0 (on PyPI Dec 18, 2026) changes three things a server can trip on. A tool annotated `-> typing.Dict[str, X]` is no longer wrapped in `{"result": ...}`, so clients read `structured_content` directly, as with `dict[str, X]`. `MCPServer(dependencies=...)` now raises `MCPDeprecationWarning`. A tool, prompt or resource template that takes `*args` or positional-only parameters, or a tool or prompt that takes `**kwargs`, raises the same warning. 2.4 also needs Python 3.11 or later, which matches section 1. The code on this page uses none of these, so it is unaffected. Source: [mcp 2.4.0 release](https://github.com/modelcontextprotocol/python-sdk/releases/tag/v2.4.0)
- **Left out:** the time spent on folder creation, the failed first run of the client and server demo and its fix, the breakout rooms, and the feedback poll.

**Next: [Stage 5: Enterprise servers](./enterprise-servers.md)** What a server looks like when it does real work.

---

[Model Context Protocol](./README.md) · [Home](../../../README.md)
