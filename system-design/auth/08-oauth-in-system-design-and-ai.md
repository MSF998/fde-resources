# OAuth in system design and AI systems: gateways, microservices, MCP and agents acting for users

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Read first:** notes [1](./01-sessions-cookies-and-csrf.md) to [7](./07-attacks-and-mitigations.md) of this branch, [Scaling servers and load balancing](../03-scaling-and-load-balancing.md), [Caching](../06-caching.md)
**Read next:** [OAuth in depth (MCP)](../../ai-engineering/safety/oauth-in-depth.md), [Authorising agent actions](../../ai-engineering/safety/authorising-agent-actions.md)

*Question this note answers: where does OAuth sit in a system design diagram, how do tokens move between microservices, and how does it change when the client is an AI agent or an MCP host?*

## Why it matters to me

In a system design round, auth usually gets one box labelled "Auth service" and a hand wave. An FDE is expected to go further: which IdP, where tokens are checked, how a user's identity reaches the fifth service in a chain, and how an agent gets access to a customer's Jira without becoming a super-user. This note turns notes 1 to 7 into design decisions, then applies them to MCP and agents.

## 1. Where auth sits in an architecture

```mermaid
flowchart LR
    B[Browser] -->|cookie| BFF[Web backend / BFF]
    M[Mobile app] -->|Bearer access token| GW
    P[Partner service] -->|client credentials token| GW
    BFF -->|Bearer access token| GW[API gateway: validate JWT, rate limit]
    GW --> S1[Tickets service: check scope and tenant]
    GW --> S2[Reports service]
    S1 -->|token exchange: new token, aud = search| S3[Search service]
    IDP[Authorisation server / IdP: Okta, Entra ID, Auth0, Keycloak] -. JWKS .-> GW
    IDP -. JWKS .-> S1
    BFF <-->|code + PKCE, refresh| IDP
```

| Decision | Usual answer | Why |
| --- | --- | --- |
| Build or buy the AS? | **Buy or run a proven one** (Okta, Entra ID, Auth0, Cognito, Keycloak) | Getting every rule in notes 5 to 7 right is a product in itself. In enterprise work the client already has an IdP |
| Where are tokens checked? | **At the gateway and again in each service** | The gateway rejects junk cheaply; services still check `aud`, scope and tenant, because internal traffic can bypass the gateway (zero trust) |
| JWT or opaque? | JWT checked locally, 5 to 15 minute lifetime | No call to the AS on the hot path. Opaque plus introspection where instant revocation matters, with a short cache |
| JWKS | Cache in memory; refetch on unknown `kid`, at most every few minutes | One AS outage shouldn't take down every API |
| Where is fine-grained authorisation? | In the service or a policy engine (OPA, Cedar), from token claims plus your own data | Tokens carry coarse scopes; "may this user close **this** ticket" needs data the token doesn't have |
| Multi-tenant SaaS | `tenant_id` claim, or one issuer per tenant; every query filtered by tenant | Cross-tenant data leaks are the worst SaaS bug |

**Capacity note:** local JWT validation is a signature check, so it scales with CPU. Introspection makes the AS part of every request's path: its availability becomes yours ([availability and resilience](../09-availability-and-resilience.md)).

## 2. Identity across microservices

The user calls the tickets service, which calls search, which calls a document store. How does search know who the user is?

| Option | How | Problem |
| --- | --- | --- |
| Forward the user's token | Every service gets the same token | Its `aud` is the gateway or tickets, so downstream must accept tokens not meant for it, and one breached service can replay it everywhere |
| Internal service account | Tickets calls search as itself (client credentials) | Search no longer knows the user, so user-level checks vanish (confused deputy) |
| **Token exchange** (RFC 8693) | Tickets swaps the user's token at the AS for a new one with `aud=search`, narrower scopes, and optionally `act: {sub: tickets}` | One extra AS call per hop (cache by user and audience) |
| Signed internal headers / mTLS mesh | The gateway authenticates and passes identity in headers over mTLS between services | Simple inside one trust boundary; every service must trust the gateway's headers |

**Delegation vs impersonation** (RFC 8693): with only a subject token the new token **is** the user (impersonation); with an actor token as well it carries an `act` claim naming who acts **for** the user (delegation), so audit logs show both.

## 3. A design question, worked

*"Design authentication and authorisation for a B2B ticketing SaaS: web app, mobile app, a public API for customers' scripts, and enterprise customers who want their own SSO."*

1. **Clarify:** how many tenants, how many requests per second, compliance (SOC 2, HIPAA), do customers' scripts act as a user or as an integration?
2. **AS:** a hosted IdP that supports per-tenant **federation**: each enterprise tenant connects its own Entra ID or Okta via OIDC or SAML; small tenants use email plus passkey.
3. **Web:** BFF, code + PKCE, `__Host-` session cookie, tokens server-side.
4. **Mobile:** code + PKCE, system browser, refresh tokens rotated or DPoP-bound.
5. **Public API:** customer scripts use **client credentials** with per-integration clients the tenant admin creates, scoped (`tickets:read`), with `private_key_jwt` for large customers; personal access tokens only as a fallback, with expiry.
6. **Gateway:** validate JWT (`iss`, `aud`, `exp`, allow-listed `alg`), per-client rate limits ([rate limiter case study](../case-studies/03-rate-limiter.md)).
7. **Services:** check scope and `tenant_id` on every query; RBAC from IdP groups mapped per tenant.
8. **Lifecycle:** SCIM for enterprise tenants; revocation via refresh-token revocation plus short access tokens; audit log of who (and which client) did what.
9. **Trade-offs to say out loud:** JWT vs introspection (latency vs revocation), BFF vs pure SPA (security vs an extra hop), per-tenant issuers vs one issuer with a tenant claim.

## 4. OAuth for MCP servers

MCP's 2026-07-28 spec makes a remote MCP server an **OAuth resource server** and the MCP client (in Claude, Cursor, Codex) an **OAuth client**. The chain, detailed step by step in [OAuth in depth](../../ai-engineering/safety/oauth-in-depth.md):

| Step | OAuth piece from this branch |
| --- | --- |
| Server answers `401` with `WWW-Authenticate: Bearer resource_metadata=...` | Bearer token usage (RFC 6750) |
| Client reads **protected resource metadata** (RFC 9728) to find the AS, then AS metadata (RFC 8414) or OIDC discovery | [Note 4](./04-oauth-roles-and-tokens.md), [note 6](./06-openid-connect-and-sso.md) |
| Client gets a `client_id`: a **client ID metadata document** URL (preferred), pre-registration, or dynamic registration (deprecated) | Client registration |
| Authorisation code + **PKCE** with the `resource` parameter set to the server's canonical URI, recording the expected issuer | [Note 5](./05-grant-types.md) |
| Client checks `iss` on the response (RFC 9207) before redeeming the code | Mix-up defence, [note 7](./07-attacks-and-mitigations.md) |
| Server validates the token and that **it** is the audience; never accepts or passes on other tokens | [Note 3](./03-jwts-and-token-validation.md); no token passthrough |
| `403 insufficient_scope` with the needed scopes, client re-authorises with the **union** of old and new scopes | Step-up authorisation |
| STDIO servers skip all this and read credentials from the environment | |

Stable MCP authorisation extensions add **client credentials** (an agent with no user) and **enterprise-managed authorisation**; DPoP and workload identity federation are experimental.

From Python, the MCP SDK 2.4 client in `mcp.client.oauth` does the client side for you: `BrowserAuth` for CLIs and desktop apps, `OAuthApp` for multi-user web apps, `ClientCredentialsAuth` for services, `FileOAuthStore` to keep tokens across restarts ([MCP notes, Authorisation](../../ai-engineering/tools-and-mcp/model-context-protocol/notes.md#authorisation)). The SDK can't choose your scopes or your token storage policy: those are still design decisions.

## 5. Agents acting for users

An agent is a client that acts for a long time, chooses its own next step, and can be steered by text it reads (prompt injection). That changes four things.

| Concern | Design rule |
| --- | --- |
| **Whose identity?** | Delegation, not a shared super-user account: the agent acts for the user with the **intersection** of the user's and the agent's permissions, and logs show both ([authorising agent actions](../../ai-engineering/safety/authorising-agent-actions.md#2-delegated-identity)) |
| **How much?** | Smallest scopes, one audience per token, short lifetimes; ask for more by step-up when a tool needs it; per-tool scopes on MCP servers |
| **Where do tokens live?** | **Never in the model's context.** A token vault (AgentCore Identity's outbound auth, a broker, the BFF) injects the token into the tool call outside the model, so a prompt injection can't print or exfiltrate it |
| **Who approves risky actions?** | OAuth consent covers "may access"; a send, delete or payment still needs a per-action check (human approval or a policy engine), because a valid token can't tell a good instruction from an injected one |

**Long-running and background agents** need refresh tokens (`offline_access`), which are the most valuable thing to steal: keep them server-side, rotated or sender-constrained, and revoke them when the task ends. An agent that acts with no user (a nightly triage bot) should use **its own** client-credentials identity, not a user's stored refresh token. Inbound vs outbound: in AgentCore Identity terms, **inbound** auth decides who may call the agent, **outbound** auth is the agent's tokens for downstream services; they are separate OAuth relationships.

*Added by me, not from a spec: "never in the model's context" and "consent is not per-action approval" are my design rules, built from the token-theft and confused-deputy material in notes 3 and 7 and the safety notes.*

## Interview questions

Answer from memory, then check against the notes.

1. **"Walk me through what happens when a user clicks 'Log in with Google' on your app."** Redirect to Google's authorise endpoint with `scope=openid email`, `state`, `nonce`, PKCE; user signs in and consents; redirect back with a code; back-channel token request with the verifier; validate the ID token (`iss`, `aud`, `exp`, `nonce`); key the account on `iss`+`sub`; start our own session cookie.
2. **"Your SPA stores the access token in localStorage. What's wrong and what would you do?"** Any XSS can read and exfiltrate it. Move to a BFF: tokens on the server, `HttpOnly` `SameSite` `__Host-` cookie in the browser.
3. **"How do you revoke access immediately if tokens are JWTs?"** Short access-token lifetimes, revoke the refresh token, and for emergencies a `jti` deny list or signing-key rotation; or use opaque tokens with introspection for the most sensitive APIs.
4. **"Service A must call service B for the user. Do you forward the user's token?"** No: its audience is A, and forwarding spreads it. Exchange it for a token with `aud=B` and narrower scope (RFC 8693), or use an mTLS mesh with gateway-asserted identity inside one trust boundary.
5. **"Which grant for a nightly batch job, a TV app, and a CLI?"** Client credentials with `private_key_jwt`; device grant; code + PKCE with a loopback redirect (or device grant if there's no local browser).
6. **"What does PKCE protect against, and isn't `state` enough?"** Stolen or injected authorisation codes: redeeming needs the verifier. `state` only stops CSRF and depends on the client checking it; PKCE is enforced by the AS.
7. **"How would you let an AI agent read a customer's Jira on behalf of each employee?"** Each employee connects Jira via code + PKCE; the agent's backend stores per-user refresh tokens in a vault; tools get short-lived access tokens injected at call time, scoped read-only; writes need human approval; tokens never enter the prompt; revoke on offboarding via SCIM or Jira's admin console.
8. **"What's the difference between OAuth and OIDC, and an ID token and an access token?"** OAuth delegates API access; OIDC adds login. ID token: for the client, about the user, never sent to APIs. Access token: for the API.
9. **"How does an MCP client know where to log in?"** `401` with `resource_metadata`, then protected resource metadata names the AS, then AS metadata gives the endpoints; it registers by client ID metadata document, runs code + PKCE with `resource`, and checks `iss`.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Where do you validate tokens? | Gateway and each service (zero trust) |
| Build your own authorisation server? | No. Use a proven IdP; in enterprise, federate with the client's |
| Why token exchange between services? | Each hop gets a token for its own audience and narrower scope |
| Delegation vs impersonation? | Delegation keeps both identities (`act` claim); impersonation makes the actor look like the user |
| What role is an MCP server in OAuth? | Resource server |
| Where should an agent's tokens be? | In a vault outside the model, injected into tool calls |
| Does OAuth consent approve every agent action? | No. Risky actions still need a per-action check |
| What does the MCP SDK 2.4 `ClientCredentialsAuth` do? | Gets tokens for a service with no user, using its own client ID and secret |

## Sources

- [MCP specification 2026-07-28: Authorization](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization), Model Context Protocol: roles, discovery, client registration order, `resource`, `iss` validation, audience, no token passthrough, step-up, refresh tokens, extensions.
- [MCP authorization extensions](https://github.com/modelcontextprotocol/ext-auth): stable and experimental extensions.
- [RFC 8693, OAuth 2.0 Token Exchange](https://www.rfc-editor.org/rfc/rfc8693.html), IETF, January 2020: `subject_token`, `actor_token`, `act`, delegation vs impersonation.
- [RFC 9728, Protected Resource Metadata](https://datatracker.ietf.org/doc/html/rfc9728), IETF.
- [RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html), IETF, January 2025.
- [Authorization in MCP 2026-07-28](https://aaif.io/blog/authorization-in-mcp-2026-07-28-clarifying-trust-relationships-for-agentic-systems), Yoshiyuki Tabata, Agentic AI Foundation blog, 2 September 2026: issuer validation, credential binding, scope preservation.
- [MCP Python SDK docs: OAuth](https://py.sdk.modelcontextprotocol.io/client/oauth/), Model Context Protocol: the `mcp.client.oauth` classes (summarised in [the MCP notes](../../ai-engineering/tools-and-mcp/model-context-protocol/notes.md#authorisation)).
- Added by me: the architecture diagram, the decision tables, the design walk-through and the interview answers.

---

**Next:** go deeper on the MCP flow in [OAuth in depth](../../ai-engineering/safety/oauth-in-depth.md), or back to the [system design path](../README.md#the-path).

[Up one level](./README.md) · [System design](../README.md)
