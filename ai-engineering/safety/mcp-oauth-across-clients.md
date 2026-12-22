# MCP OAuth across clients: four ways a spec-compliant sign-in still breaks

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Learn these first:** [OAuth in depth](./oauth-in-depth.md). The full order is in the [prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note).

**Source:** [What MCP clients disagree about in OAuth](https://gtdbrain.com/blog/mcp-clients-oauth-differences), The GTD Brain team (Minosin AB), 15 December 2026. Found via The Daily Diff (tdd.cat), 2026-12-18.

**Read first:** [MCP: authorisation](../tools-and-mcp/model-context-protocol/notes.md#authorisation), [MCP: two transports](../tools-and-mcp/model-context-protocol/notes.md#two-transports), [MCP: what the session left open](../tools-and-mcp/model-context-protocol/enterprise-servers.md#5-what-the-session-left-open).

GTD Brain runs a remote MCP server over streamable HTTP with OAuth sign-in. They connected it to seven clients: Claude, ChatGPT, Gemini CLI, Codex, Cursor, VS Code and Docker's MCP gateway. Every client follows the MCP authorisation spec, but they read it differently, and four differences broke connections. Each fix was on the server side and none broke the other clients. The lesson: "works in Claude Desktop" does not mean it works everywhere.

## The four breakages

| # | Client | Symptom | Cause | Server fix |
| --- | --- | --- | --- | --- |
| 1 | Gemini CLI | "Missing issuer parameter in response." | Requires the `iss` parameter on the authorisation redirect (RFC 9207) | Advertise `authorization_response_iss_parameter_supported: true` and add `iss` to every redirect, error redirects included |
| 2 | Gemini CLI | "expected record, received array" | Infers `structuredContent` by parsing the first text block as JSON; arrays are not objects | Always send `structuredContent` as an object, wrapping lists as `{"items": [...]}`, and keep the text block |
| 3 | Docker MCP gateway | `invalid_grant` on token exchange | Go's `oauth2` library tries HTTP Basic client auth first, then retries with `client_id` in the form; the first failed try had already used up the single-use code | Accept both client auth styles (RFC 6749 section 2.3.1) and do not consume the code until the request is valid |
| 4 | Codex | Redirect URI mismatch | Uses client ID metadata documents (CIMD) and a random loopback port at login | Match loopback redirects ignoring the port (RFC 8252 section 7.3) |

### 1. The issuer on the redirect

RFC 9207 puts the authorisation server's issuer in the redirect back to the client. It protects against "mix-up" attacks, where a client that talks to several authorisation servers is tricked into sending a code to the wrong one. Gemini CLI reads `issuer` from `/.well-known/oauth-authorization-server` and rejects any callback without a matching `iss`. No other tested client required it, and clients that do not check it simply ignore the extra parameter, so adding it is free.

### 2. Structured content (not OAuth, but it bit them)

When a tool result has text but no `structuredContent`, Gemini CLI parses the first text block as JSON and uses that. The spec requires an object, so any tool returning a list failed. Sending an explicit object, with arrays wrapped, works for every client.

### 3. Don't burn the code on a failed attempt

The server only read `client_id` from the form body. Docker's first attempt used HTTP Basic and failed, but the server had already looked up and spent the authorisation code, so the correct retry got `invalid_grant`. It looks like a PKCE bug and is not. Two fixes: read the client ID from the Basic header if the form lacks one, and validate the whole request before consuming the code.

### 4. Client ID metadata documents and loopback ports

Codex does not use dynamic client registration. Its `client_id` is an HTTPS URL pointing to a JSON document with its name and redirect URIs; the server fetches that document as the registration. Two consequences:

- **The server now fetches a URL chosen by the caller,** which is an SSRF risk. The author's controls: require HTTPS and a real path, refuse hosts that are not publicly routable, do not follow redirects, use a short timeout, and cache results for between one minute and one hour.
- **Ports change.** The document may list `http://127.0.0.1/callback`, but Codex binds a random free port at login (the example was 53417). Following RFC 8252, match redirect URIs exactly except that for `http` on `localhost`, `127.0.0.1` or `[::1]` the port is ignored. Host, path and query are still compared.

```mermaid
sequenceDiagram
    participant C as MCP client
    participant S as Your MCP server (auth server)
    C->>S: GET /.well-known/oauth-authorization-server
    S-->>C: issuer, iss supported
    C->>S: /oauth/authorize (client_id may be a CIMD URL)
    S->>S: fetch CIMD safely, match redirect (loopback port ignored)
    S-->>C: redirect with code and iss
    C->>S: /oauth/token (Basic header or form body)
    S->>S: validate first, then consume the code
    S-->>C: tokens
```

### Sketch: loopback-aware redirect matching (added by me)

```python
from urllib.parse import urlsplit

LOOPBACK = {"localhost", "127.0.0.1", "::1"}

def redirect_matches(registered: str, requested: str) -> bool:
    r, q = urlsplit(registered), urlsplit(requested)
    if r.scheme == q.scheme == "http" and r.hostname in LOOPBACK:
        # RFC 8252 7.3: ignore the port for loopback, compare everything else
        return (r.hostname, r.path, r.query) == (q.hostname, q.path, q.query)
    return registered == requested  # exact match otherwise
```

## Recommendations from the article

- Test sign-in with at least one CLI client, one gateway and one CIMD client before calling the work done.
- Log how each `/oauth/token` request authenticated (Basic header or form), so retries like Docker's are visible.

**What the article does not cover:** scopes, token refresh, resource indicators and PKCE details, and anything about Claude, ChatGPT, Cursor or VS Code beyond the fact that they connected. It is one vendor's engineering write-up.

## What this means for an FDE

1. **Build a client matrix into the test plan** for any remote MCP server you ship to a client: at least their main chat client, one CLI, one gateway and one CIMD client.
2. **Be liberal in what the token endpoint accepts** (both client auth styles) and strict in what it consumes: validate fully before spending a single-use code.
3. **Treat CIMD fetching as an SSRF surface** and apply the same controls as any URL-fetching tool (see the SSRF note in this folder once merged).
4. **Return `structuredContent` as an object** from every tool, so clients that infer it do not break.
5. **Log authentication method per token request** so "works for some clients" bugs are quick to diagnose.

**Interview line:** "The MCP auth spec leaves room for interpretation, so I test sign-in across a client matrix: a chat client, a CLI, a gateway and a CIMD client. On the server I send the issuer on redirects, accept both client auth styles without burning the code, match loopback redirects ignoring the port, and fetch client metadata documents with SSRF controls."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Why did Gemini CLI fail? | It requires `iss` on the redirect (RFC 9207) to prevent mix-up attacks |
| Why did Docker's gateway get `invalid_grant`? | Its first try used HTTP Basic, the server rejected it but had already consumed the code |
| What is a CIMD? | A client ID that is an HTTPS URL to a JSON document listing the client's name and redirect URIs |
| Why must loopback redirects ignore the port? | CLI clients bind a random free port at login; RFC 8252 says match without the port |
| What new risk does CIMD bring? | The server fetches a caller-chosen URL: require HTTPS, block non-public hosts, no redirects, short timeout, cache |
| Minimum test set? | One CLI client, one gateway, one CIMD client |

## Sources and changes

- **From the article:** everything above unless marked.
- **Added by me:** the mermaid sequence diagram, the Python redirect-matching sketch, the "What this means for an FDE" section, the interview line and the Q&A wording.

---

[AI engineering](../README.md) · [Home](../../README.md)
