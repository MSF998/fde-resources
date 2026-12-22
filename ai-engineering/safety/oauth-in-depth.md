# OAuth in depth: how a client gets a token for one MCP server, and how that server checks it

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Needed for:** [PR #40](./state-of-mcp-security.md) (state of MCP security), [PR #42](./mcp-oauth-across-clients.md) (MCP OAuth across clients), [PR #44](./layered-agent-security.md) (layered agent security), [PR #52](../cloud/self-hosted-managed-agents.md) (self-hosted Managed Agents)
**Read first:** [System design: authentication and OAuth](../../system-design/auth/) (notes 1 to 8, the general version of this note), [MCP: authorisation](../tools-and-mcp/model-context-protocol/notes.md#authorisation), [Agent Core Identity](../cloud/amazon-bedrock/agent-core-identity.md), [System design: services and access tokens](../../system-design/02-networking-and-http.md#6-services-and-access-tokens), [Network basics for security](./network-basics-for-security.md)

*Question this note answers: what actually happens between "Connect" in an MCP client and a tool call that the server trusts, and which checks do servers forget?*

## 1. Authentication vs authorisation

**Authentication** answers "who are you?" (a password, a passkey, single sign-on). **Authorisation** answers "what may you do?" (read files, call this tool). OAuth is an authorisation framework: the user authenticates to an **authorisation server** once, and a client receives a **token** that grants limited access, so the client never sees the user's password.

**OAuth 2.1** is an IETF draft (still not an RFC in December 2026) that folds OAuth 2.0 and a decade of security advice into one document: PKCE is required, the implicit and password grants are gone, and redirect URIs must match exactly. The MCP spec builds on it.

## 2. The four roles, in MCP terms

| OAuth role | MCP example | Job |
| --- | --- | --- |
| Resource owner | The user | Owns the data, gives consent |
| Client | Claude, Cursor, Codex, Gemini CLI | Asks for a token and calls the server with it |
| Authorisation server (AS) | Okta, Entra ID, Auth0, or built into the MCP server (GTD Brain in [PR #42](./mcp-oauth-across-clients.md)) | Signs the user in, issues tokens |
| Resource server (RS) | The MCP server | Accepts a token and decides what it allows |

## 3. Discovery and registration

Clients learn everything from **well-known** URLs (fixed paths under `/.well-known/`):

1. The client calls the MCP server with no token and gets `401` with `WWW-Authenticate: Bearer resource_metadata="https://mcp.example.com/.well-known/oauth-protected-resource"`.
2. **Protected resource metadata** (RFC 9728) names the authorisation server(s) and `scopes_supported`.
3. **Authorisation server metadata** (`/.well-known/oauth-authorization-server`, RFC 8414, or OpenID `/.well-known/openid-configuration`) gives `issuer`, the authorise and token endpoints, `jwks_uri`, and flags such as `authorization_response_iss_parameter_supported` and `client_id_metadata_document_supported`.
4. **Client registration** gives the client a `client_id`. In the 2026-07-28 MCP spec the order is: pre-registered credentials if the client has them, then a **client ID metadata document** (CIMD: the `client_id` is an HTTPS URL of a JSON file listing the client's name and redirect URIs, fetched by the AS), then **dynamic client registration** (DCR, `POST /register`, now deprecated in MCP).

## 4. The authorisation-code flow with PKCE, step by step

**PKCE** (Proof Key for Code Exchange, RFC 7636) stops a stolen authorisation code from being redeemed. The client makes a random secret, the **code verifier**, and sends only its hash, the **code challenge**, in step 5.

| Step | Who | What |
| --- | --- | --- |
| 5 | Client | Creates `code_verifier` (43 to 128 random characters), `code_challenge = BASE64URL(SHA256(verifier))`, a random `state`, and records the expected `issuer`. Opens the browser at the authorise endpoint with `response_type=code`, `client_id`, `redirect_uri`, `scope`, `state`, `code_challenge`, `code_challenge_method=S256`, `resource` (the MCP server's URL, RFC 8707) |
| 6 | User and AS | User signs in and consents. AS redirects to `redirect_uri?code=...&state=...&iss=...` |
| 7 | Client | Checks `state` equals what it sent and `iss` equals the recorded issuer, then POSTs to the token endpoint: `code`, `code_verifier`, `redirect_uri`, `resource`, plus client authentication if it has a secret |
| 8 | AS | Validates everything, hashes the verifier and compares with the stored challenge, marks the code used, returns an **access token** and maybe a **refresh token** |
| 9 | Client | Calls the MCP server with `Authorization: Bearer <access token>` on every request, never in the URL |

An **access token** is short-lived (minutes to an hour) and goes to the resource server. A **refresh token** lives longer, goes only to the AS, and gets new access tokens without bothering the user. **Scopes** are named permissions such as `files:read`. If a token lacks one, the server answers `403` with `error="insufficient_scope"`, and the client runs a **step-up** flow asking for the union of old and new scopes.

## 5. JWTs and how a server validates them

Many access tokens are **JWTs** (JSON Web Tokens): three base64url parts, `header.payload.signature`. The header names the signing algorithm and key ID (`kid`); the payload holds **claims**. The server must check, in this order:

| Check | Why | [PR #40](./state-of-mcp-security.md) finding |
| --- | --- | --- |
| Signature, using the public key from the AS's `jwks_uri` (JSON Web Key Set) matching `kid`; allow only expected algorithms | Anyone can write a payload; only the AS can sign it | |
| `iss` equals the expected issuer | Rejects tokens from other authorisation servers | |
| `aud` contains this server's canonical URI | Stops a token issued for another service being replayed here | 44.4% of authenticated remote servers skipped it |
| `exp` present and in the future (allow a little clock skew) | A leaked token must die | 36.5% skipped it |
| Scope covers the tool being called | Per-tool authorisation | Only 7.9% mapped tools to scopes |

**Opaque tokens** (random strings) are checked by asking the AS through token introspection instead. MCP also forbids **token passthrough**: the server must not forward the client's token to an upstream API. It gets its own token for that hop ([note 18](./authorising-agent-actions.md)).

## 6. Hardening, and where each [PR #42](./mcp-oauth-across-clients.md) break came from

| Defence | Attack it stops |
| --- | --- |
| `state` | Cross-site request forgery: an attacker's code injected into your callback |
| PKCE | A malicious app or log capturing the code and redeeming it |
| `iss` on the redirect (RFC 9207) | **Mix-up**: a client using several authorisation servers is tricked into sending a code to the wrong one. Gemini CLI insisted on it |
| Exact redirect URI match, ignoring only the port for `http` on `localhost`, `127.0.0.1`, `[::1]` (RFC 8252 section 7.3) | Codes sent to attacker URLs. Native CLI clients bind a random free port, which is why Codex broke |
| Validate the whole token request before consuming the single-use code | Not a security attack, but burning the code on a failed first try caused Docker's `invalid_grant` |
| Fetch CIMD URLs with SSRF controls | The AS fetching a caller-chosen URL ([note 17](./ssrf-and-confused-deputy.md)) |

## 7. OIDC, SSO and RBAC on top

**OpenID Connect (OIDC)** is a thin identity layer on OAuth: besides the access token, the client gets an **ID token**, a JWT about the user whose `aud` is the client itself. Use ID tokens to log the user into the client; never send them to APIs. **Single sign-on (SSO)** means one sign-in at a company identity provider (IdP) opens many apps, usually through OIDC or SAML; [PR #52](../cloud/self-hosted-managed-agents.md)'s console uses it. **RBAC** (role-based access control) sits on top: the token says who the user is, and your app maps the user to roles (`developer`, `user`) and roles to allowed tools. In AgentCore Identity terms, **3-legged** OAuth is this user flow, **2-legged** is the client credentials grant with no user, **inbound** auth guards the agent and **outbound** auth is the agent's own tokens for downstream services.

## Worked example

Codex connects to `https://mcp.example.com`. The PKCE example from RFC 7636: verifier `dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk` (43 characters) hashes to challenge `E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM`. The browser returns to `http://127.0.0.1:53417/callback`; the CIMD lists `http://127.0.0.1/callback`, and the AS accepts because only the port differs. The token's payload:

```json
{"iss": "https://auth.example.com", "sub": "user-8812", "aud": "https://mcp.example.com",
 "scope": "notes:read", "iat": 1797760000, "exp": 1797763600}
```

The server verifies the signature with key `kid` from the JWKS, checks `iss`, checks `aud` equals its own URL, and checks `exp` (3,600 seconds after `iat`) is still ahead. A call to `notes.read` passes. A call to `notes.delete` gets `403 insufficient_scope, scope="notes:write"`, and Codex asks the user to approve `notes:read notes:write`. The same token presented to `https://calendar.example.com` fails its `aud` check.

**Interview line:** "For a remote MCP server I implement OAuth 2.1 with PKCE and resource indicators, publish protected resource metadata, and on every request verify signature, issuer, audience, expiry and a per-tool scope. I also send `iss` on the redirect, match loopback redirects without the port, and never pass the client's token upstream."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What does PKCE protect? | A stolen authorisation code: only the holder of the verifier can redeem it |
| Why check `aud`? | So a token minted for another service cannot be replayed at this one |
| What is a CIMD? | A `client_id` that is an HTTPS URL of a JSON document with the client's name and redirect URIs |
| What is a mix-up attack? | A client is tricked into sending a code to the wrong authorisation server; `iss` on the redirect stops it |
| ID token vs access token? | ID token tells the client who logged in; access token is what an API accepts |
| 401 vs 403? | 401: missing or invalid token. 403: valid token, not enough scope |

## Sources

- [The OAuth 2.1 Authorization Framework (Internet-Draft)](https://datatracker.ietf.org/doc/draft-ietf-oauth-v2-1/), IETF OAuth Working Group
- [RFC 7636: Proof Key for Code Exchange by OAuth Public Clients](https://www.rfc-editor.org/rfc/rfc7636), Sakimura, Bradley, Agarwal, IETF
- [RFC 9207: OAuth 2.0 Authorization Server Issuer Identification](https://www.rfc-editor.org/rfc/rfc9207), Meyer zu Selhausen, Fett, IETF
- [MCP specification 2026-07-28: Authorization](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization), Model Context Protocol

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
