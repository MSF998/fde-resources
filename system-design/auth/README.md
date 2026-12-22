# Authentication and OAuth

How users and services prove who they are and what they may do: sessions and cookies, the crypto underneath, JWTs, OAuth 2.0 and 2.1, OpenID Connect and SSO, the attacks, and how it all lands in a system design and in AI systems (MCP servers, agents acting for users).

Start here after [Networking, HTTP and services](../02-networking-and-http.md), which ends with a simple access token flow. The first three notes are prerequisites written from zero.

## The flow

Read in this order. Each note has a **Read first** line, a "Why it matters to me" section, a worked example, an interview line and a Quick Q&A.

```mermaid
flowchart TD
    P1["1. Sessions, cookies and CSRF (prerequisite)"] --> P2["2. Hashes, signatures and TLS (prerequisite)"]
    P2 --> P3["3. JWTs and token validation (prerequisite)"]
    P3 --> R["4. OAuth: roles and tokens"]
    R --> G["5. Grant types"]
    G --> O["6. OpenID Connect, SSO and SAML"]
    G --> A["7. Attacks and mitigations"]
    O --> A
    A --> D["8. OAuth in system design and AI systems"]
    D --> M["OAuth in depth (MCP), ai-engineering/safety"]
```

| # | Note | What it covers |
| --- | --- | --- |
| 1 | [Sessions, cookies and CSRF](./01-sessions-cookies-and-csrf.md) *prerequisite* | Authn vs authz, sessions vs tokens, cookie attributes, CSRF, XSS, why sharing passwords failed |
| 2 | [Hashes, signatures and TLS](./02-hashes-signatures-and-tls.md) *prerequisite* | Encoding vs hashing vs signing, base64url, SHA-256, HMAC vs RS256, JWKS, TLS and mTLS, bearer vs sender-constrained |
| 3 | [JWTs and token validation](./03-jwts-and-token-validation.md) *prerequisite* | Claims, the validation checklist, algorithm attacks, JWT vs opaque, revocation, a PyJWT run |
| 4 | [OAuth: the problem, roles and tokens](./04-oauth-roles-and-tokens.md) | Delegation, the four roles, client types, front and back channel, code, access and refresh tokens, scopes, OAuth 2.0 vs 2.1 |
| 5 | [Grant types](./05-grant-types.md) | Authorisation code + PKCE on the wire, client credentials, device flow, refresh rotation, removed grants, extensions |
| 6 | [OpenID Connect, SSO and SAML](./06-openid-connect-and-sso.md) | Why OAuth isn't login, ID tokens, `nonce`, SSO with an enterprise IdP, OIDC vs SAML, SCIM |
| 7 | [Attacks and mitigations](./07-attacks-and-mitigations.md) | RFC 9700's attacks with fixes, DPoP and mTLS, where a browser app keeps tokens (BFF) |
| 8 | [OAuth in system design and AI systems](./08-oauth-in-system-design-and-ai.md) | Gateways, token exchange between services, a worked design question, MCP authorisation, agents acting for users, interview questions |

**Then:** [OAuth in depth](../../ai-engineering/safety/oauth-in-depth.md) (the MCP flow step by step) and [MCP OAuth across clients](../../ai-engineering/safety/mcp-oauth-across-clients.md) (four real breakages). For calling an OAuth-protected MCP server from Python, see the SDK 2.4 client in [the MCP notes](../../ai-engineering/tools-and-mcp/model-context-protocol/notes.md#authorisation).

## Jump to

- [Sessions vs self-contained tokens](./01-sessions-cookies-and-csrf.md#2-http-is-stateless-so-something-must-carry-state)
- [HS256 vs RS256](./02-hashes-signatures-and-tls.md#3-signatures-hmac-vs-public-key)
- [The token validation checklist](./03-jwts-and-token-validation.md#3-the-validation-checklist)
- [OAuth 2.0 vs 2.1](./04-oauth-roles-and-tokens.md#7-oauth-20-vs-oauth-21)
- [Which grant, at a glance](./05-grant-types.md#1-which-grant-at-a-glance)
- [ID token vs access token](./06-openid-connect-and-sso.md#3-id-token-vs-access-token)
- [Where a browser app keeps tokens](./07-attacks-and-mitigations.md#3-where-should-a-browser-app-keep-tokens)
- [Interview questions](./08-oauth-in-system-design-and-ai.md#interview-questions)

## Check yourself

Answer from memory, then open the note.

1. 401 vs 403, and session ID vs JWT: what does each carry and how is each revoked?
2. What does `SameSite=Lax` allow, and which OAuth parameter is a CSRF token?
3. Why can anyone read a JWT but nobody can change it? Why do authorisation servers sign with RS256 or ES256 rather than HS256?
4. List the checks an API runs on a JWT access token, in order.
5. Name the four OAuth roles and say which channel the code and the token travel on.
6. Draw authorisation code + PKCE and say what each of `state`, `code_challenge`, `code_verifier` and `resource` is for.
7. Which grant for a nightly job, a smart TV, a CLI on your laptop and a React app? Why were implicit and password grants removed?
8. Why isn't an access token proof of login? What does the ID token add, and how is it validated?
9. Name five OAuth attacks and the fix for each. What does DPoP add over a bearer token?
10. Design auth for a B2B SaaS with enterprise SSO and a public API. Where are tokens validated and how does identity reach a downstream service?
11. How does an MCP client find the authorisation server and get a token for one server only? Where should an agent keep a user's tokens?

## Related

- [Networking: services and access tokens](../02-networking-and-http.md#6-services-and-access-tokens): the simple version this branch expands.
- [Rate limiter case study](../case-studies/03-rate-limiter.md): limits keyed on the token's client or user.
- [Authorising agent actions](../../ai-engineering/safety/authorising-agent-actions.md): delegated identity, attenuation, policy engines.
- [State of MCP security](../../ai-engineering/safety/state-of-mcp-security.md): how often servers skip `aud` and `exp` checks.
- [Agent Core Identity](../../ai-engineering/cloud/amazon-bedrock/agent-core-identity.md): 2-legged and 3-legged OAuth, inbound and outbound auth on AWS.

---

[Up one level](../README.md) · [Home](../../README.md)
